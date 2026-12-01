"""修正建议领域服务：采纳建议后触发审批流程，审批通过后触发签章。

建议在风险登记核认时已继承合同归属与扫描证据（稳定 id）；采纳移交审批时
只搬运这些锁定的关联，不再按合同名称重新选择证据，避免串案后错配原文。
"""
from __future__ import annotations

from typing import Any

from app.services.attribution import as_int
from app.services.base import BaseModuleService
from app.store import store


class ReplacementService(BaseModuleService):
    MODULE = "replacement"
    ENTITY = "建议条目"
    OPERATION_TERM = "采纳建议"
    LIST_FIELDS = [
        "原文摘录", "风险说明", "修正方案", "增补条款", "归属合同", "合同编号",
        "来源证据", "登记编号", "负责人", "生效版本", "备注说明",
    ]
    REQUIRED_FIELDS = ["原文摘录", "风险说明", "修正方案"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"采纳建议": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]

    def run_action(
        self,
        entry_id: int,
        action: str,
        context: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any] | None, str]:
        """采纳建议后自动创建审批节点。"""
        with store.edit(self.MODULE):
            entry, msg = super()._run_action(entry_id, action)
        # 在 edit 上下文外创建跨模块记录
        if entry and action == "采纳建议":
            self._create_approval_node(entry)
        return entry, msg

    def _create_approval_node(self, replacement: dict[str, Any]) -> None:
        """为采纳的修正建议创建审批节点到审批流程模块。

        归属合同、风险、证据均沿建议上的稳定链接承接，不做任何按名称的证据重选。
        """
        with store.edit("approval"):
            approval_rows = store.rows("approval")
            max_id = max((int(row.get("id", 0)) for row in approval_rows), default=0) + 1

            approval_record = {
                "id": max_id,
                "审批人": replacement.get("负责人", ""),
                "审批意见": "",
                "审批时间": "",
                "流转状态": "待审批",
                "登记编号": f"APPR-{max_id:04d}",
                "负责人": replacement.get("负责人", ""),
                "生效版本": replacement.get("生效版本", ""),
                "备注说明": f"修正建议「{replacement.get('登记编号', '')}」已采纳，待审批\n"
                           f"修正方案：{replacement.get('修正方案', '')}\n"
                           f"承接归属：{replacement.get('_contract_code') or replacement.get('合同编号', '')}"
                           f" / 证据 {replacement.get('_evidence_code') or replacement.get('来源证据', '')}",
                "status": "草稿",
                "pending": True,
                "abnormal": False,
                "_replacement_id": replacement.get("id"),
                "_replacement_code": replacement.get("登记编号", ""),
                # 锁定的归属与证据链，供审批/签章/核对环节原来源可查
                "_risk_id": replacement.get("_risk_id"),
                "_contract_id": replacement.get("_contract_id"),
                "_contract_code": replacement.get("_contract_code") or replacement.get("合同编号", ""),
                "_evidence_ids": replacement.get("_evidence_ids") or [],
                "_evidence_code": replacement.get("_evidence_code") or replacement.get("来源证据", ""),
                "_attribution_receipt_no": replacement.get("_attribution_receipt_no", ""),
            }
            approval_rows.append(approval_record)

    def get_suggestions_for_contract(self, contract_name: str) -> list[dict[str, Any]]:
        """按合同名称获取建议（兼容入口）。

        更名同名时不再做包含匹配：先精确解析合同，再按稳定 ``_contract_id`` 过滤；
        无法唯一解析时返回空列表，由合同作用域接口按 id 查询。
        """
        from app.services.attribution import find_contracts_by_exact_name

        contracts = find_contracts_by_exact_name(contract_name)
        cids = {as_int(c.get("id")) for c in contracts}
        cids.discard(None)
        if len(cids) != 1:
            return []
        cid = next(iter(cids))
        return self.get_suggestions_for_contract_id(cid)

    def get_suggestions_for_contract_id(self, contract_id: int) -> list[dict[str, Any]]:
        """按稳定合同 id 获取该合同确认归属承接的全部修正建议。"""
        cid = as_int(contract_id)
        return [
            row for row in store.rows(self.MODULE)
            if as_int(row.get("_contract_id")) == cid
        ]

    def evidence_detail(self, replacement_id: int) -> dict[str, Any] | None:
        """返回建议锁定的归属证据原文，供修正建议页面核对。"""
        replacement = store.find(self.MODULE, replacement_id)
        if replacement is None:
            return None
        evidence_ids = [as_int(eid) for eid in (replacement.get("_evidence_ids") or [])]
        evidence = [
            row for row in store.rows("scan_evidence")
            if as_int(row.get("id")) in evidence_ids
        ]
        risk = None
        if replacement.get("_risk_id") is not None:
            risk = store.find("risk_entry", replacement["_risk_id"])
        contract = None
        cid = as_int(replacement.get("_contract_id"))
        if cid is not None:
            contract = store.find("contract", cid)
        return {
            "replacement": replacement,
            "evidence": evidence,
            "risk": risk,
            "contract": contract,
        }
