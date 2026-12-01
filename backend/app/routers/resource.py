"""统一资源接口：查询、导出、登记和动作按模块 key 分派到领域服务。

合同风险归属相关的专用只读/恢复接口也在本路由薄层暴露，业务判断全部位于
app/services 下的领域服务。
"""
from __future__ import annotations

import csv
import io
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from app.schemas import ActionPayload, ActionResult, EntryPayload, PageResult, RecoverPayload
from app.services import service_for
from app.services.replacement import ReplacementService
from app.services.risk_entry import RiskEntryService

router = APIRouter(prefix="/api", tags=["业务资源"])


def require_service(module: str):
    service = service_for(module)
    if service is None:
        raise HTTPException(status_code=404, detail=f"未知业务模块：{module}")
    return service


def _scope_from_query(request: Request) -> dict[str, Any]:
    """提取稳定作用域参数（contract_id / risk_id），不做任何名称匹配。"""
    scope: dict[str, Any] = {}
    for key in ("contract_id", "risk_id"):
        raw = request.query_params.get(key)
        if raw is None or not raw.strip():
            continue
        try:
            scope[key] = int(raw.strip())
        except ValueError:
            scope[key] = raw.strip()
    return scope


def _filters_from_query(service: Any, request: Request) -> dict[str, str]:
    return {
        key: value.strip()
        for key, value in request.query_params.items()
        if key in service.LIST_FIELDS and value.strip()
    }


@router.get("/{module}", response_model=PageResult[dict])
def list_entries(
    module: str,
    request: Request,
    keyword: str | None = Query(default=None),
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=200),
) -> PageResult[dict]:
    service = require_service(module)
    filters = _filters_from_query(service, request)
    scope = _scope_from_query(request)
    items, total = service.list_entries(
        filters=filters, keyword=keyword, status=status, page=page, size=size, scope=scope
    )
    return PageResult(items=items, total=total, page=page, size=size)


@router.get("/{module}/export")
def export_entries(
    module: str,
    request: Request,
    keyword: str | None = Query(default=None),
    status: str | None = Query(default=None),
) -> StreamingResponse:
    service = require_service(module)
    filters = _filters_from_query(service, request)
    scope = _scope_from_query(request)
    items, _ = service.list_entries(
        filters=filters, keyword=keyword, status=status, page=1, size=1_000_000, scope=scope
    )
    output = io.StringIO()
    output.write("﻿")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["id", *service.LIST_FIELDS, "status"])
    for item in items:
        values = [item.get("id"), *(item.get(field, "") for field in service.LIST_FIELDS),
                  item.get("status", "")]
        writer.writerow([
            "'" + str(value) if str(value or "").startswith(("=", "+", "-", "@")) else value
            for value in values
        ])
    return StreamingResponse(
        iter([output.getvalue()]), media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{module}.csv"'},
    )


# ------------------------------------------------------------------
# 海星串案修复：合同作用域风险清单、归属核验、并发恢复与建议证据核对
# ------------------------------------------------------------------
@router.get("/contract/{contract_id}/risks")
def contract_risk_list(
    contract_id: int,
    keyword: str | None = Query(default=None),
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=200, ge=1, le=500),
) -> dict[str, Any]:
    """从实际打开的合同进入的合同风险清单（稳定合同 id 作用域）。"""
    contract = service_for("contract").get_entry(contract_id)
    if contract is None:
        raise HTTPException(status_code=404, detail=f"合同 {contract_id} 不存在")
    items, total = RiskEntryService().list_for_contract(
        contract_id, keyword=keyword, status=status, page=page, size=size
    )
    return {"contract": contract, "items": items, "total": total, "page": page, "size": size}


@router.get("/risk_entry/{risk_id}/attribution")
def risk_attribution(risk_id: int) -> dict[str, Any]:
    """风险的归属裁决、证据原文、回执与并发请求留痕。"""
    detail = RiskEntryService().attribution_detail(risk_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"风险条目 {risk_id} 不存在")
    return detail


@router.post("/risk_entry/{risk_id}/recover", response_model=ActionResult)
def recover_risk_registration(risk_id: int, payload: RecoverPayload) -> ActionResult:
    """两位法务从各自合同清单并发恢复旧风险登记请求的专用入口。"""
    context: dict[str, Any] = {}
    if payload.contract_id is not None:
        context["contract_id"] = payload.contract_id
    if payload.actor:
        context["actor"] = payload.actor
    if payload.request_no:
        context["request_no"] = payload.request_no
    if payload.context:
        context.update(payload.context)
    entry, message = RiskEntryService().run_action(risk_id, "恢复登记", context=context or None)
    return ActionResult(ok=entry is not None, message=message, entry=entry)


@router.get("/replacement/{replacement_id}/evidence")
def replacement_evidence(replacement_id: int) -> dict[str, Any]:
    """修正建议锁定的归属合同与扫描证据原文（采纳前核对用）。"""
    detail = ReplacementService().evidence_detail(replacement_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"建议条目 {replacement_id} 不存在")
    return detail


@router.get("/{module}/{entry_id}", response_model=dict)
def get_entry(module: str, entry_id: int) -> dict[str, Any]:
    service = require_service(module)
    entry = service.get_entry(entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"{service.ENTITY} {entry_id} 不存在或已归档")
    return entry


@router.post("/{module}", response_model=ActionResult)
def create_entry(module: str, payload: EntryPayload) -> ActionResult:
    service = require_service(module)
    entry, missing = service.create_entry(payload.values)
    if missing:
        return ActionResult(ok=False, message=f"缺少必填字段：{'、'.join(missing)}")
    return ActionResult(ok=True, message=f"{service.ENTITY}已登记", entry=entry)


@router.post("/{module}/{entry_id}/actions", response_model=ActionResult)
def run_action(module: str, entry_id: int, payload: ActionPayload) -> ActionResult:
    service = require_service(module)
    context: dict[str, Any] = {}
    if payload.contract_id is not None:
        context["contract_id"] = payload.contract_id
    if payload.actor:
        context["actor"] = payload.actor
    if payload.context:
        context.update(payload.context)
    entry, message = service.run_action(
        entry_id, payload.action.strip(), context=context or None
    )
    return ActionResult(ok=entry is not None, message=message, entry=entry)
