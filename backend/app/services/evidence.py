"""扫描证据模块服务：证据页、签署页等扫描材料的稳定归属查询。

证据行通过 ``_contract_id`` / ``_risk_id`` / ``_scan_id`` 与合同、风险、扫描报告
建立稳定关联；名称字段只用于展示，不参与跨合同证据消费。
"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.services.attribution import as_int
from app.store import store


class ScanEvidenceService(BaseModuleService):
    MODULE = "scan_evidence"
    ENTITY = "扫描证据"
    LIST_FIELDS = [
        "证据编号", "证据类型", "来源扫描编号", "关联风险", "所属合同",
        "合同编号", "页码", "原文摘录", "登记编号", "负责人", "生效版本", "备注说明",
    ]
    REQUIRED_FIELDS = ["证据编号", "证据类型", "原文摘录"]
    STATUS_ORDER = ["待核验", "已核验", "已排除"]
    ACTION_RULES = {"核验证据": "已核验", "排除证据": "已排除", "提交确认": "待核验"}
    NEGATIVE_ACTIONS = ["排除证据"]

    def list_for_risk(self, risk_id: int) -> list[dict[str, Any]]:
        return [
            row for row in store.rows(self.MODULE)
            if as_int(row.get("_risk_id")) == as_int(risk_id)
        ]

    def list_for_contract(self, contract_id: int) -> list[dict[str, Any]]:
        cid = as_int(contract_id)
        return [
            row for row in store.rows(self.MODULE)
            if as_int(row.get("_contract_id")) == cid
        ]
