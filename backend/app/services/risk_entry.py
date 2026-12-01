"""风险记录领域服务：合同范围读取、证据归属核认、登记触发修正建议。

修复海星串案后的归属规则：

- 列表按「实际打开的合同」稳定 id 圈定（``contract_id`` 作用域），
  名称检索只在本合同字段内进行，同名/互相包含不会串到另一份合同；
- 登记/恢复携带合同上下文，证据裁决以稳定编号和唯一来源证据为准，
  归属冲突时拦截跨合同登记；
- 同一旧风险只签发一次回执、只生成一条建议（写事务闸门 + 幂等承接）；
- 修正建议继承确认归属命中的合同与证据原文，采纳环节不再按合同名重选证据。
"""
from __future__ import annotations

import uuid
from typing import Any

from app.services.attribution import (
    ATTRIBUTION_ISSUED,
    AttributionDecision,
    AttributionReceiptService,
    adjudicate,
    as_int,
    conflict_message,
    contract_name_keys,
    evidence_for_risk,
    now_text,
    pending_message,
    success_message,
)
from app.services.base import BaseModuleService
from app.services.registration_request import RegistrationRequestService
from app.store import store


class RiskEntryService(BaseModuleService):
    MODULE = "risk_entry"
    ENTITY = "风险条目"
    OPERATION_TERM = "登记风险"
    LIST_FIELDS = [
        "风险类型", "涉及条款", "严重程度", "处置状态", "所属合同",
        "合同编号", "扫描编号", "登记编号", "负责人", "生效版本", "备注说明",
    ]
    REQUIRED_FIELDS = ["风险类型", "涉及条款", "严重程度"]
    STATUS_ORDER = ["草稿", "待核", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {
        "登记风险": "已确认",
        "恢复登记": "已确认",
        "确认归属": "已确认",
        "提交确认": "待确认",
        "撤回记录": "已撤回",
    }
    NEGATIVE_ACTIONS = ["撤回记录"]
    REGISTER_ACTIONS = {"登记风险", "恢复登记", "确认归属"}

    # ------------------------------------------------------------------
    # 读取：合同作用域优先，名称查询仅作兼容入口
    # ------------------------------------------------------------------
    def list_entries(
        self,
        *,
        filters: dict[str, str] | None = None,
        keyword: str | None = None,
        status: str | None = None,
        page: int = 1,
        size: int = 20,
        scope: dict[str, Any] | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        scope = scope or {}
        contract_id = as_int(scope.get("contract_id"))
        if contract_id is not None:
            return self.list_for_contract(
                contract_id,
                filters=filters,
                keyword=keyword,
                status=status,
                page=page,
                size=size,
            )
        return super().list_entries(
            filters=filters, keyword=keyword, status=status, page=page, size=size
        )

    def list_for_contract(
        self,
        contract_id: int,
        *,
        filters: dict[str, str] | None = None,
        keyword: str | None = None,
        status: str | None = None,
        page: int = 1,
        size: int = 20,
    ) -> tuple[list[dict[str, Any]], int]:
        """合同风险清单：只返回实际打开合同的风险。

        命中条件（任一）：
        1. 风险带稳定 ``_contract_id`` 或已签发回执归属到该合同；
        2. 旧条目名称快照与该合同当前名/曾用名【精确】一致且尚无稳定归属
           —— 以「待核候选」进入清单，可发起确认归属，但不能直接消费证据。

        已稳定归属到其他合同的风险，即使名称相同或互相包含也绝不进入。
        """
        contract = store.find("contract", contract_id)
        if contract is None:
            return [], 0
        name_keys = set(contract_name_keys(contract))

        scoped: list[dict[str, Any]] = []
        for row in store.rows(self.MODULE):
            link_cid = as_int(row.get("_contract_id"))
            attr_cid = as_int((row.get("_attribution") or {}).get("contract_id"))
            if link_cid == contract_id or attr_cid == contract_id:
                scoped.append({**row, "_scope_role": "已归属"})
                continue
            if link_cid is not None or attr_cid is not None:
                # 已稳定归属别的合同：同名也不串案
                continue
            snapshot = str(row.get("所属合同") or row.get("_contract_name") or "").strip()
            if not snapshot:
                clause = str(row.get("涉及条款") or "").strip()
                # 兼容旧扫描把合同名直接写进「涉及条款」的历史数据（仅整段等于合同名时）
                if clause and clause in name_keys:
                    snapshot = clause
            if snapshot and snapshot in name_keys:
                scoped.append({**row, "_scope_role": "待核候选"})

        for field, expected in (filters or {}).items():
            if field in self.LIST_FIELDS:
                scoped = [
                    row for row in scoped
                    if expected.casefold() in str(row.get(field, "")).casefold()
                ]
        if keyword and self.LIST_FIELDS:
            field = self.LIST_FIELDS[0]
            scoped = [
                row for row in scoped
                if keyword.casefold() in str(row.get(field, "")).casefold()
            ]
        if status:
            scoped = [row for row in scoped if row.get("status") == status]

        total = len(scoped)
        start = (page - 1) * size
        return scoped[start:start + size], total

    def query_by_contract(self, contract_name: str) -> list[dict[str, Any]]:
        """兼容既有调用的按合同名查询。

        更名同名时可能解析出多份合同：此时只返回带稳定 id 链接且指向这些合同的
        风险，以及名称快照与入参完全一致的无链接旧风险；子串包含不再作为依据。
        """
        from app.services.attribution import find_contracts_by_exact_name

        contracts = find_contracts_by_exact_name(contract_name)
        cids = {as_int(c.get("id")) for c in contracts}
        cids.discard(None)
        result: list[dict[str, Any]] = []
        for row in store.rows(self.MODULE):
            if as_int(row.get("_contract_id")) in cids:
                result.append(row)
                continue
            if row.get("_contract_id") is None:
                snapshot = str(row.get("所属合同") or "").strip()
                clause = str(row.get("涉及条款") or "").strip()
                if snapshot == contract_name or clause == contract_name:
                    result.append(row)
        return result

    def query_by_risk_level(self, risk_level: str) -> list[dict[str, Any]]:
        """按风险等级查询风险记录。"""
        rows = store.rows(self.MODULE)
        return [row for row in rows if row.get("严重程度") == risk_level]

    def get_risk_statistics(self) -> dict[str, Any]:
        """返回风险统计汇总：按等级和处置状态分组。"""
        rows = store.rows(self.MODULE)
        by_level = {"高风险": 0, "中风险": 0, "低风险": 0}
        by_disposal: dict[str, int] = {}
        for row in rows:
            level = row.get("严重程度", "")
            if level in by_level:
                by_level[level] += 1
            disposal = row.get("处置状态", "未处置")
            by_disposal[disposal] = by_disposal.get(disposal, 0) + 1

        return {
            "total": len(rows),
            "by_level": by_level,
            "by_disposal": by_disposal,
            "pending": sum(1 for row in rows if row.get("pending")),
            "abnormal": sum(1 for row in rows if row.get("abnormal")),
        }

    # ------------------------------------------------------------------
    # 登记 / 恢复：合同上下文 + 归属裁决 + 一次性回执 + 建议承接
    # ------------------------------------------------------------------
    def run_action(
        self,
        entry_id: int,
        action: str,
        context: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any] | None, str]:
        """重写动作入口：登记类动作走归属核认流程，其余走基类状态流转。"""
        context = context or {}
        if action in self.REGISTER_ACTIONS:
            return self.register_with_attribution(entry_id, context)
        with store.edit(self.MODULE):
            entry, msg = self._run_action(entry_id, action)
        return entry, msg

    def _run_action(self, entry_id: int, action: str) -> tuple[dict[str, Any] | None, str]:
        return super()._run_action(entry_id, action)

    def register_with_attribution(
        self,
        risk_id: int,
        context: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any] | None, str]:
        """从实际打开的合同清单登记/恢复一条风险。

        并发安全：整个归属闸门在 ``store.edit`` 的 ``BEGIN IMMEDIATE`` 写事务内
        完成；两个法务线程/请求串行进入，后到者一定能看到先到者签发的回执。
        """
        context = context or {}
        actor = str(context.get("actor") or "法务人员").strip() or "法务人员"
        context_cid = as_int(context.get("contract_id"))
        request_no = str(
            context.get("request_no")
            or f"REG-R{risk_id:04d}-{now_text().replace('-', '').replace(' ', '').replace(':', '')}-{uuid.uuid4().hex[:6]}"
        )

        phase = ""
        final_msg = ""
        result_entry: dict[str, Any] | None = None
        decision: AttributionDecision | None = None
        receipt_no = ""
        won = False
        risk_snapshot: dict[str, Any] | None = None

        with store.edit(self.MODULE):
            risk = store.find(self.MODULE, risk_id)
            if risk is None:
                return None, f"{self.ENTITY} {risk_id} 不存在或已归档"
            risk_snapshot = risk
            decision = adjudicate(risk, context_cid)

            # 闸门 1：已有签发回执 → 同一旧风险只允许归属一次
            if decision.outcome == "settled":
                attr = risk.get("_attribution") or {}
                settled_cid = as_int(attr.get("contract_id"))
                if context_cid is not None and context_cid != settled_cid:
                    phase = "rejected_conflict"
                    final_msg = conflict_message(risk, decision, context_cid)
                    result_entry = None
                else:
                    risk["status"] = "已确认"
                    risk["pending"] = False
                    risk["abnormal"] = False
                    risk["处置状态"] = "已登记"
                    phase = "idempotent"
                    receipt_no = str(attr.get("receipt_no") or "")
                    won = True
                    final_msg = success_message(risk, decision, receipt_no, idempotent=True)
                    result_entry = risk
            elif decision.outcome == "unique":
                target_cid = decision.contract_id
                # 闸门 2：证据唯一指向的合同与发起登记的合同上下文不一致 → 拦截跨合同登记
                if context_cid is not None and context_cid != target_cid:
                    phase = "rejected_conflict"
                    final_msg = conflict_message(risk, decision, context_cid)
                    result_entry = None
                else:
                    receipt_no = f"ATTR-R{risk_id:04d}-C{target_cid:04d}"
                    target = decision.contract or {}
                    risk["_contract_id"] = target_cid
                    risk["_contract_code"] = target.get("登记编号", "")
                    risk["_contract_name"] = target.get("合同名称", "")
                    risk["所属合同"] = target.get("合同名称", risk.get("所属合同", ""))
                    risk["合同编号"] = target.get("登记编号", "")
                    risk["_attribution"] = {
                        "status": ATTRIBUTION_ISSUED,
                        "receipt_no": receipt_no,
                        "contract_id": target_cid,
                        "contract_name": target.get("合同名称", ""),
                        "contract_code": target.get("登记编号", ""),
                        "proof": decision.proof,
                        "evidence_ids": [ev.get("id") for ev in decision.evidence],
                        "evidence_codes": [ev.get("证据编号", "") for ev in decision.evidence],
                        "decided_by": actor,
                        "decided_at": now_text(),
                        "request_no": request_no,
                        "note": "；".join(decision.reasons),
                    }
                    risk["status"] = "已确认"
                    risk["pending"] = False
                    risk["abnormal"] = False
                    risk["处置状态"] = "已登记"
                    phase = "won"
                    won = True
                    result_entry = risk
                    final_msg = success_message(risk, decision, receipt_no)
            else:
                # 无法唯一归属：保留待核，拦截登记，不生成建议
                risk["status"] = "待核"
                risk["pending"] = True
                risk["处置状态"] = "归属待核"
                risk["_attribution_status"] = "待核"
                phase = "pending_verification"
                final_msg = pending_message(risk, decision, context_cid)
                result_entry = None

        # ---- 事务外留痕与承接（各自幂等，失败不改变归属结论）----
        assert risk_snapshot is not None and decision is not None
        try:
            req_row = RegistrationRequestService().record_attempt(
                risk=risk_snapshot,
                context_contract_id=context_cid,
                actor=actor,
                request_no=request_no,
                phase=phase,
                message=final_msg,
                receipt_no=receipt_no,
            )
        except Exception:  # noqa: BLE001 - 留痕失败不应回滚已完成的归属
            req_row = None

        suggestion_code = ""
        if won:
            try:
                AttributionReceiptService().record_receipt(
                    risk=risk_snapshot,
                    decision=decision,
                    receipt_no=receipt_no,
                    actor=actor,
                    request_no=request_no,
                )
                repl, created = self._create_replacement_suggestion(
                    risk_snapshot,
                    decision=decision,
                    receipt_no=receipt_no,
                    request_no=request_no,
                )
                suggestion_code = str(repl.get("登记编号", ""))
                if req_row is not None and suggestion_code:
                    with store.edit("registration_request"):
                        for row in store.rows("registration_request"):
                            if row.get("id") == req_row.get("id"):
                                row["_suggestion_code"] = suggestion_code
                                row["备注说明"] = (
                                    f"{row.get('备注说明', '')}\n承接建议：{suggestion_code}"
                                )
                if created:
                    final_msg = (
                        f"{final_msg} 已承接生成修正建议 {suggestion_code}，"
                        f"原文与扫描证据随归属一并锁定。"
                    )
                else:
                    final_msg = (
                        f"{final_msg} 修正建议 {suggestion_code} 已存在，按确认归属承接，未重复生成。"
                    )
            except Exception as exc:  # noqa: BLE001
                final_msg = f"{final_msg} （回执已签发，但建议承接出现异常：{exc}）"

        return result_entry, final_msg

    def _create_replacement_suggestion(
        self,
        risk_entry: dict[str, Any],
        *,
        decision: AttributionDecision | None = None,
        receipt_no: str = "",
        request_no: str = "",
    ) -> tuple[dict[str, Any], bool]:
        """根据已确认归属的风险生成（或幂等取回）修正建议。

        建议直接承接裁决命中的证据原文与稳定 id；任何下游采纳都不再按合同名
        重新选择证据。
        """
        with store.edit("replacement"):
            repl_rows = store.rows("replacement")
            existing = next(
                (r for r in repl_rows if r.get("_risk_id") == risk_entry.get("id")),
                None,
            )
            if existing is not None:
                return existing, False

            evidence = decision.evidence if decision is not None else evidence_for_risk(risk_entry)
            # 建议「原文摘录」取风险条款对应的扫描页原文；签署页只作归属证据，
            # 不顶替条款原文。优先普通扫描页，其次任一非唯一证据，最后才回退条款字段。
            clause_evidence = next(
                (ev for ev in evidence if "签署" not in str(ev.get("证据类型", ""))),
                None,
            )
            primary = clause_evidence or next((ev for ev in evidence if ev.get("unique_source")), None)
            if primary is None and evidence:
                primary = evidence[0]
            source_excerpt = str(
                (primary or {}).get("原文摘录")
                or risk_entry.get("涉及条款", "")
                or ""
            )
            evidence_ids = [ev.get("id") for ev in evidence] or list(risk_entry.get("_evidence_ids") or [])
            evidence_code = str((primary or {}).get("证据编号", ""))
            attr = risk_entry.get("_attribution") or {}
            cid = as_int(risk_entry.get("_contract_id") or attr.get("contract_id"))
            contract = store.find("contract", cid) if cid is not None else None

            max_id = max((int(row.get("id", 0)) for row in repl_rows), default=0) + 1
            repl_record = {
                "id": max_id,
                "原文摘录": source_excerpt,
                "风险说明": (
                    f"风险类型：{risk_entry.get('风险类型', '')}，"
                    f"严重程度：{risk_entry.get('严重程度', '')}；"
                    f"确认归属：{risk_entry.get('_contract_name') or risk_entry.get('所属合同', '')}"
                    f"（{risk_entry.get('_contract_code') or risk_entry.get('合同编号', '')}）"
                ),
                "修正方案": risk_entry.get("_resolution", "") or "请根据风险提示调整相关条款",
                "增补条款": "",
                "归属合同": risk_entry.get("_contract_name") or risk_entry.get("所属合同", ""),
                "合同编号": risk_entry.get("_contract_code") or risk_entry.get("合同编号", ""),
                "来源证据": evidence_code,
                "登记编号": f"REPL-{max_id:04d}",
                "负责人": risk_entry.get("负责人", "系统自动"),
                "生效版本": risk_entry.get("生效版本", ""),
                "备注说明": (
                    f"按合同风险清单确认归属承接风险记录 {risk_entry.get('登记编号', '')}\n"
                    f"归属回执：{receipt_no or attr.get('receipt_no', '')}\n"
                    f"来源证据：{('、'.join(str(e.get('证据编号')) for e in evidence if e.get('证据编号'))) or evidence_code}\n"
                    f"恢复请求：{request_no}\n"
                    f"{risk_entry.get('备注说明', '')}"
                ),
                "status": "草稿",
                "pending": True,
                "abnormal": risk_entry.get("严重程度") == "高风险",
                "_risk_id": risk_entry.get("id"),
                "_linked_risk": risk_entry.get("登记编号", ""),
                "_contract_id": cid,
                "_contract_code": risk_entry.get("_contract_code") or risk_entry.get("合同编号", ""),
                "_evidence_ids": evidence_ids,
                "_evidence_code": evidence_code,
                "_source_excerpt": source_excerpt,
                "_attribution_receipt_no": receipt_no or attr.get("receipt_no", ""),
                "_request_no": request_no,
                "_contract_name": risk_entry.get("_contract_name") or risk_entry.get("所属合同", ""),
            }
            repl_rows.append(repl_record)
            return repl_record, True

    # ------------------------------------------------------------------
    # 核验视图
    # ------------------------------------------------------------------
    def attribution_detail(self, risk_id: int) -> dict[str, Any] | None:
        """返回风险的裁决、证据、回执、请求与承接建议，供修正建议页核对。"""
        risk = store.find(self.MODULE, risk_id)
        if risk is None:
            return None
        decision = adjudicate(risk)
        cid = as_int(
            (risk.get("_attribution") or {}).get("contract_id")
            or risk.get("_contract_id")
        )
        contract = store.find("contract", cid) if cid is not None else None
        return {
            "risk": risk,
            "contract": contract,
            "decision": decision.to_dict(),
            "evidence": decision.evidence,
            "receipts": [
                r for r in store.rows("attribution_receipt")
                if as_int(r.get("_risk_id")) == as_int(risk_id)
            ],
            "requests": [
                r for r in store.rows("registration_request")
                if as_int(r.get("_risk_id")) == as_int(risk_id)
            ],
            "suggestions": [
                r for r in store.rows("replacement")
                if r.get("_risk_id") == risk_id
            ],
        }
