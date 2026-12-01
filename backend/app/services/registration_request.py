"""登记请求模块服务：记录旧风险恢复/登记请求及其核认结果。

两位法务从不同合同清单并发恢复同一旧风险时，每次请求都留一条记录，
便于在修正建议页面核对「哪笔请求真的取得建议及原文」。
"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.services.attribution import as_int, now_text
from app.store import store


class RegistrationRequestService(BaseModuleService):
    MODULE = "registration_request"
    ENTITY = "登记请求"
    LIST_FIELDS = [
        "请求编号", "关联风险", "请求合同", "申请人", "请求状态",
        "登记编号", "负责人", "生效版本", "备注说明",
    ]
    REQUIRED_FIELDS = ["请求编号", "关联风险", "请求状态"]
    STATUS_ORDER = ["待确认", "已取得建议", "已拦截", "待核"]
    ACTION_RULES = {
        "确认请求": "已取得建议",
        "拦截请求": "已拦截",
        "提交确认": "待确认",
    }
    NEGATIVE_ACTIONS = ["拦截请求"]

    def record_attempt(
        self,
        *,
        risk: dict[str, Any],
        context_contract_id: int | None,
        actor: str,
        request_no: str,
        phase: str,
        message: str,
        suggestion_code: str = "",
        receipt_no: str = "",
    ) -> dict[str, Any]:
        """为一次恢复登记尝试追加留痕（独立写事务，并发安全）。"""
        with store.edit(self.MODULE):
            rows = store.rows(self.MODULE)
            max_id = max((int(r.get("id", 0)) for r in rows), default=0) + 1
            contract = None
            if context_contract_id is not None:
                contract = store.find("contract", context_contract_id)
            status_map = {
                "won": "已取得建议",
                "idempotent": "已取得建议",
                "rejected_conflict": "已拦截",
                "pending_verification": "待核",
            }
            request_row = {
                "id": max_id,
                "请求编号": request_no,
                "关联风险": risk.get("登记编号", f"RISK-{risk.get('id')}"),
                "请求合同": (
                    f"{contract.get('合同名称', '')}（{contract.get('登记编号', '')}）"
                    if contract else "未指定合同上下文"
                ),
                "申请人": actor,
                "请求状态": status_map.get(phase, "待确认"),
                "登记编号": f"REG-{max_id:04d}",
                "负责人": actor,
                "生效版本": risk.get("生效版本", ""),
                "备注说明": message[:500],
                "status": status_map.get(phase, "待确认"),
                "pending": phase not in ("won", "idempotent"),
                "abnormal": phase == "rejected_conflict",
                "_risk_id": risk.get("id"),
                "_context_contract_id": context_contract_id,
                "_phase": phase,
                "_suggestion_code": suggestion_code,
                "_receipt_no": receipt_no,
                "_recorded_at": now_text(),
            }
            rows.append(request_row)
            return request_row

    def list_for_risk(self, risk_id: int) -> list[dict[str, Any]]:
        return [
            row for row in store.rows(self.MODULE)
            if as_int(row.get("_risk_id")) == as_int(risk_id)
        ]
