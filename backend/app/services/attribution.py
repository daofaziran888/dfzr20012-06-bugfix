"""合同证据归属领域核心。

串案修复的统一规则：

1. 风险的读取与登记必须针对实际打开的合同与版本（稳定 ``contract_id`` /
   登记编号 / 扫描编号），合同标题相同或互相包含都不能成为消费另一份证据的依据；
2. 名称只允许做【精确】的当前名/曾用名线索匹配，绝不做子串或互相包含匹配；
3. 唯一来源证据（如刚补交、载明合同编号与用印的签署页）可以把旧风险唯一
   归属到具体合同，并签发归属回执；
4. 同一旧风险只允许归属一次：核认在 ``BEGIN IMMEDIATE`` 写事务内完成闸门判断，
   已签发回执后任何来自另一合同上下文的登记一律拦截；
5. 无法唯一归属的旧风险保留「待核」，不得因更名自动转给同名合同。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.services.base import BaseModuleService
from app.store import store

ATTRIBUTION_PENDING = "待核"
ATTRIBUTION_ISSUED = "已签发"

PROOF_UNIQUE_EVIDENCE = "unique_source_evidence"
PROOF_EVIDENCE_ID = "evidence_stable_id"
PROOF_RISK_SCAN_ID = "risk_scan_id"
PROOF_HISTORICAL = "historical_chain"
PROOF_NAME_ONLY = "name_only"


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def as_int(value: Any) -> int | None:
    """把 query/JSON 里的 id 宽松转成 int；无法转换返回 None。"""
    if value in (None, "", 0, "0"):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def contract_by_id(contract_id: Any) -> dict[str, Any] | None:
    cid = as_int(contract_id)
    if cid is None:
        return None
    return store.find("contract", cid)


def contract_name_keys(contract: dict[str, Any]) -> list[str]:
    """合同全部可精确匹配的名称：当前名 + 登记的曾用名。"""
    names = [str(contract.get("合同名称") or "")]
    former = contract.get("曾用名") or []
    if isinstance(former, list):
        names.extend(str(name) for name in former)
    return [name.strip() for name in names if str(name).strip()]


def find_contracts_by_exact_name(name: str) -> list[dict[str, Any]]:
    """按当前名/曾用名精确匹配合同。

    更名后两份合同可能当前名相同，因此这里可能返回多份；调用方必须用稳定 id
    或唯一证据继续裁决，不能把同名结果当作同一份合同。
    """
    target = str(name or "").strip()
    if not target:
        return []
    return [
        contract
        for contract in store.rows("contract")
        if target in contract_name_keys(contract)
    ]


def evidence_for_risk(risk: dict[str, Any]) -> list[dict[str, Any]]:
    """收集风险关联的全部扫描证据（显式证据 id、风险反链、扫描反链）。"""
    evidence_rows = store.rows("scan_evidence")
    wanted_ids = {as_int(eid) for eid in (risk.get("_evidence_ids") or [])}
    risk_id = as_int(risk.get("id"))
    scan_id = as_int(risk.get("_scan_id"))

    collected: list[dict[str, Any]] = []
    seen: set[Any] = set()

    def _add(ev: dict[str, Any]) -> None:
        ev_id = ev.get("id")
        if ev_id in seen:
            return
        seen.add(ev_id)
        collected.append(ev)

    for ev in evidence_rows:
        if as_int(ev.get("_risk_id")) == risk_id or as_int(ev.get("id")) in wanted_ids:
            _add(ev)
    if scan_id is not None:
        for ev in evidence_rows:
            # 扫描反链只收扫描级证据（未单独挂到其他风险），避免把同一次扫描里
            # 别的风险的证据页当作本风险证据消费。
            if as_int(ev.get("_scan_id")) == scan_id and as_int(ev.get("_risk_id")) is None:
                _add(ev)
    return collected


@dataclass
class AttributionDecision:
    """一次归属裁决的结果。

    outcome:
      - settled: 风险已有已签发回执，归属不可再变；
      - unique: 证据/稳定编号唯一指向一份合同；
      - ambiguous: 存在同名合同或证据冲突，无法唯一归属；
      - none: 没有任何可用归属线索。
    """
    outcome: str
    contract_id: int | None = None
    contract: dict[str, Any] | None = None
    evidence: list[dict[str, Any]] = field(default_factory=list)
    proof: str = ""
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "outcome": self.outcome,
            "contract_id": self.contract_id,
            "contract": self.contract,
            "proof": self.proof,
            "reasons": self.reasons,
            "evidence": self.evidence,
        }


def adjudicate(risk: dict[str, Any], context_contract_id: Any = None) -> AttributionDecision:
    """依据稳定编号与来源证据裁决旧风险归属。

    调用方必须在持有 risk_entry 写事务快照时调用，以保证并发核认串行。
    """
    attr = risk.get("_attribution") or {}
    evidence = evidence_for_risk(risk)
    if isinstance(attr, dict) and attr.get("status") == ATTRIBUTION_ISSUED:
        cid = as_int(attr.get("contract_id"))
        contract = contract_by_id(cid) if cid else None
        return AttributionDecision(
            outcome="settled",
            contract_id=cid,
            contract=contract,
            evidence=evidence,
            proof=PROOF_HISTORICAL,
            reasons=[f"归属回执 {attr.get('receipt_no', '')} 已签发，同一旧风险只允许归属一次"],
        )

    # 1) 唯一来源证据（如补交签署页）且带稳定合同 id —— 最高优先级、决定性。
    strong = [
        ev for ev in evidence
        if ev.get("unique_source") and as_int(ev.get("_contract_id")) is not None
    ]
    strong_cids = {as_int(ev.get("_contract_id")) for ev in strong}
    strong_cids.discard(None)
    if len(strong_cids) == 1:
        cid = next(iter(strong_cids))
        contract = contract_by_id(cid)
        reasons = [
            str(ev.get("指认说明") or ev.get("备注说明") or f"证据 {ev.get('证据编号')} 唯一指认")
            for ev in strong
        ]
        return AttributionDecision(
            outcome="unique", contract_id=cid, contract=contract,
            evidence=evidence, proof=PROOF_UNIQUE_EVIDENCE, reasons=reasons,
        )
    if len(strong_cids) > 1:
        return AttributionDecision(
            outcome="ambiguous", evidence=evidence,
            reasons=["多份唯一来源证据指向不同合同，归属冲突，需人工核认"],
        )

    # 2) 扫描证据自带稳定合同 id（带扫描编号的新证据链）。
    stable_ev = [ev for ev in evidence if as_int(ev.get("_contract_id")) is not None]
    stable_cids = {as_int(ev.get("_contract_id")) for ev in stable_ev}
    stable_cids.discard(None)
    if len(stable_cids) == 1:
        cid = next(iter(stable_cids))
        return AttributionDecision(
            outcome="unique", contract_id=cid, contract=contract_by_id(cid),
            evidence=evidence, proof=PROOF_EVIDENCE_ID,
            reasons=[f"扫描证据 {[e.get('证据编号') for e in stable_ev]} 带稳定合同编号"],
        )
    if len(stable_cids) > 1:
        return AttributionDecision(
            outcome="ambiguous", evidence=evidence,
            reasons=["扫描证据分属不同合同，不能按名称合并消费"],
        )

    # 3) 风险记录自身携带稳定合同/扫描链接（扫描自动建档的新风险）。
    risk_cid = as_int(risk.get("_contract_id"))
    if risk_cid is not None:
        return AttributionDecision(
            outcome="unique", contract_id=risk_cid, contract=contract_by_id(risk_cid),
            evidence=evidence, proof=PROOF_RISK_SCAN_ID,
            reasons=[f"风险带扫描编号 {risk.get('扫描编号') or risk.get('_scan_id')}，稳定归属合同 id={risk_cid}"],
        )

    # 4) 仅有名称文本：精确匹配当前名/曾用名。同名多合同 → 无法唯一归属。
    name_texts: list[str] = []
    for key in ("所属合同", "_contract_name"):
        if risk.get(key):
            name_texts.append(str(risk.get(key)))
    for ev in evidence:
        if ev.get("所属合同"):
            name_texts.append(str(ev.get("所属合同")))
    candidate_cids: set[int] = set()
    candidate_names: dict[int, str] = {}
    for text in name_texts:
        for contract in find_contracts_by_exact_name(text):
            cid = as_int(contract.get("id"))
            if cid is not None:
                candidate_cids.add(cid)
                candidate_names[cid] = contract.get("合同名称", "")
    if len(candidate_cids) == 1:
        cid = next(iter(candidate_cids))
        # 名称线索唯一但缺少稳定证据：仍只作为候选，登记动作需合同上下文确认；
        # 无上下文时保持待核，避免名称更换自动转合同。
        return AttributionDecision(
            outcome="ambiguous", contract_id=cid, contract=contract_by_id(cid),
            evidence=evidence, proof=PROOF_NAME_ONLY,
            reasons=[
                f"名称文本精确对应合同 id={cid}（{candidate_names.get(cid)}），"
                "但旧条目无扫描编号/稳定编号或唯一签署证据，需在该合同清单中确认归属"
            ],
        )
    if len(candidate_cids) > 1:
        return AttributionDecision(
            outcome="ambiguous", evidence=evidence, proof=PROOF_NAME_ONLY,
            reasons=[f"名称「{name_texts[0] if name_texts else ''}」同时匹配 {sorted(candidate_cids)} 两份更名后同名合同，无法唯一归属"],
        )

    return AttributionDecision(
        outcome="none", evidence=evidence,
        reasons=["风险与证据均无可用合同来源线索，保留待核"],
    )


def _contract_label(contract: dict[str, Any] | None, cid: int | None) -> str:
    if contract:
        former = [n for n in contract_name_keys(contract) if n != str(contract.get("合同名称") or "")]
        former_text = f"；曾用名：{'、'.join(former)}" if former else ""
        return (
            f"「{contract.get('合同名称', '')}」（编号 {contract.get('登记编号', '')}，"
            f"id={contract.get('id')}{former_text}）"
        )
    return f"合同 id={cid}"


def conflict_message(risk: dict[str, Any], decision: AttributionDecision, context_cid: int | None) -> str:
    """跨合同登记被拦截时，向发起方说明不能认领的事实（两种并发次序一致）。"""
    risk_code = risk.get("登记编号", f"RISK-{risk.get('id')}")
    target = decision.contract or contract_by_id(decision.contract_id)
    target_label = _contract_label(target, decision.contract_id)
    ctx_contract = contract_by_id(context_cid) if context_cid is not None else None
    ctx_label = _contract_label(ctx_contract, context_cid)
    ctx_code = str(
        (ctx_contract or {}).get("登记编号")
        or (f"id={context_cid}" if context_cid is not None else "未提供")
    )
    attr = risk.get("_attribution") or {}

    # 归属事实：裁决理由（含唯一签署页的指认说明）；已签发回执时补取回执留存的核认说明与证据。
    facts: list[str] = list(decision.reasons)
    if decision.outcome == "settled":
        if attr.get("note"):
            facts.append(str(attr["note"]))
        codes = attr.get("evidence_codes") or []
        if codes:
            facts.append(f"回执 {attr.get('receipt_no', '')} 依据证据：{'、'.join(str(c) for c in codes)}")
    facts_text = "；".join(dict.fromkeys(f for f in facts if f)) or "来源证据无法支持该合同认领"

    if decision.outcome == "settled":
        receipt_clause = (
            f"归属回执 {attr.get('receipt_no', '')} 已签发至{target_label}，同一旧风险只允许归属一次；"
        )
    else:
        receipt_clause = f"来源证据已唯一指认{target_label}，归属核认将按该唯一结论签发回执；"

    return (
        f"归属冲突，已拦截跨合同登记：{risk_code}（id={risk.get('id')}）"
        f"不能由{ctx_label}（登记编号 {ctx_code}）认领。"
        f"归属事实：{facts_text}。"
        f"{receipt_clause}"
        f"本次来自 {ctx_code} 的登记请求不予登记、不生成修正建议，也不消费另一合同的扫描证据；"
        f"该合同（{ctx_code}）对旧风险 {risk_code} 不能认领。"
    )


def pending_message(risk: dict[str, Any], decision: AttributionDecision, context_cid: int | None) -> str:
    risk_code = risk.get("登记编号", f"RISK-{risk.get('id')}")
    ctx = contract_by_id(context_cid) if context_cid is not None else None
    scope = f"（当前办理合同：{_contract_label(ctx, context_cid)}）" if ctx else "（未携带合同上下文）"
    facts = "；".join(decision.reasons) if decision.reasons else "缺少可唯一说明原来源的证据"
    return (
        f"旧风险 {risk_code}（id={risk.get('id')}）归属无法唯一确认{scope}，已保留「待核」，"
        f"不予登记、不生成修正建议：{facts}。请补交能唯一说明原来源的材料（如载明合同编号与用印的签署页）"
        f"后再在实际合同清单中核认；名称相同或互相包含不能作为归属依据，系统不会因更名自动转给任一合同。"
    )


def success_message(risk: dict[str, Any], decision: AttributionDecision, receipt_no: str, *, idempotent: bool = False) -> str:
    target = decision.contract or contract_by_id(decision.contract_id)
    label = _contract_label(target, decision.contract_id)
    codes = [ev.get("证据编号") for ev in decision.evidence if ev.get("证据编号")]
    evidence_text = f"，依据证据 {('、'.join(str(c) for c in codes))}" if codes else ""
    if idempotent:
        return (
            f"旧风险 {risk.get('登记编号', '')} 已完成归属核认（回执 {receipt_no or (risk.get('_attribution') or {}).get('receipt_no')}）"
            f"至{label}{evidence_text}；同一风险只归属一次，本次为幂等承接，未重复生成建议。"
        )
    return (
        f"旧风险 {risk.get('登记编号', '')}（id={risk.get('id')}）已按确认归属承接登记："
        f"归属{label}，签发归属回执 {receipt_no}{evidence_text}；"
        f"修正建议将直接承接该归属与证据原文，移交采纳时不再按合同名重新选择证据。"
    )


class AttributionReceiptService(BaseModuleService):
    """归属回执模块：同一风险只保留一张已签发回执。"""

    MODULE = "attribution_receipt"
    ENTITY = "归属回执"
    LIST_FIELDS = ["回执编号", "风险编号", "归属合同", "合同编号", "核认结论", "依据证据", "签发人", "登记编号", "负责人", "生效版本", "备注说明"]
    REQUIRED_FIELDS = ["回执编号", "风险编号", "归属合同"]
    STATUS_ORDER = ["待签发", "已签发", "已撤销"]
    ACTION_RULES = {"签发回执": "已签发", "撤销回执": "已撤销"}
    NEGATIVE_ACTIONS = ["撤销回执"]

    def record_receipt(self, *, risk: dict[str, Any], decision: AttributionDecision,
                       receipt_no: str, actor: str, request_no: str) -> dict[str, Any]:
        """在独立写事务中幂等写入回执；并发下由风险侧闸门保证只有一次。"""
        with store.edit(self.MODULE):
            rows = store.rows(self.MODULE)
            existing = next(
                (r for r in rows if as_int(r.get("_risk_id")) == as_int(risk.get("id"))
                 and r.get("status") == ATTRIBUTION_ISSUED),
                None,
            )
            if existing is not None:
                return existing
            target = decision.contract or contract_by_id(decision.contract_id) or {}
            evidence_codes = [str(ev.get("证据编号", "")) for ev in decision.evidence if ev.get("证据编号")]
            max_id = max((int(r.get("id", 0)) for r in rows), default=0) + 1
            receipt = {
                "id": max_id,
                "回执编号": receipt_no,
                "风险编号": risk.get("登记编号", f"RISK-{risk.get('id')}"),
                "归属合同": target.get("合同名称", risk.get("_contract_name", "")),
                "合同编号": target.get("登记编号", risk.get("_contract_code", "")),
                "核认结论": f"唯一归属{target.get('合同名称', '')}（id={decision.contract_id}）",
                "依据证据": "、".join(evidence_codes),
                "签发人": actor,
                "登记编号": f"ATTR-{max_id:04d}",
                "负责人": actor,
                "生效版本": risk.get("生效版本", ""),
                "备注说明": f"恢复请求 {request_no} 核认签发；{('；'.join(decision.reasons))[:200]}",
                "status": ATTRIBUTION_ISSUED,
                "pending": False,
                "abnormal": False,
                "_risk_id": risk.get("id"),
                "_risk_code": risk.get("登记编号", ""),
                "_contract_id": decision.contract_id,
                "_contract_code": target.get("登记编号", ""),
                "_evidence_ids": [ev.get("id") for ev in decision.evidence],
                "_request_no": request_no,
                "_decided_at": now_text(),
            }
            rows.append(receipt)
            return receipt

    def list_for_risk(self, risk_id: int) -> list[dict[str, Any]]:
        return [r for r in store.rows(self.MODULE) if as_int(r.get("_risk_id")) == as_int(risk_id)]
