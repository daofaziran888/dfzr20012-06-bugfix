"""海星串案回归测试：合同证据归属、并发恢复风险 27、跨合同拦截与建议承接。

场景（与任务描述一致）：
- 同一客户两份合同更名后同名（id=4 海星一期 HX-CONT-0001 / id=5 海星二期 HX-CONT-0002）；
- 旧风险 27 只写旧名称「海星一期合同」，补交签署页 EV-HX-002 唯一指认一期；
- 两位法务从各自合同清单并发恢复风险 27 的登记请求，归属回执最初未签发；
- 期望：仅一期请求取得归属回执与唯一一条修正建议（原文为一期扫描证据），
  二期请求被拦截并说明不能认领的事实；同名无法唯一归属的风险 28 保留待核；
- 已有建议/审批的旧链保持原来源；采纳新建议时证据链稳定承接。
"""
from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor

import pytest

os.environ.setdefault("WORKBENCH_DB", "runtime/test_workbench.sqlite3")

pytestmark = pytest.mark.usefixtures("clean_db")


def _services():
    from app.services.risk_entry import RiskEntryService
    from app.services.replacement import ReplacementService
    from app.services.approval import ApprovalService
    from app.store import store
    return RiskEntryService(), ReplacementService(), ApprovalService(), store


def test_starfish_seed_anchors():
    """种子数据必须包含场景锚点：同名两合同、风险27、唯一签署页、未签发回执。"""
    from app.store import store

    contracts = store.rows("contract")
    yq = store.find("contract", 4)
    eq = store.find("contract", 5)
    assert yq is not None and eq is not None
    assert yq["合同名称"] == eq["合同名称"] == "海星合同"
    assert yq["登记编号"] == "HX-CONT-0001"
    assert eq["登记编号"] == "HX-CONT-0002"
    assert "海星一期合同" in yq["曾用名"]
    assert "海星二期合同" in eq["曾用名"]

    risk27 = store.find("risk_entry", 27)
    assert risk27 is not None
    assert risk27["status"] == "待核"
    assert risk27.get("_attribution") is None
    assert risk27["所属合同"] == "海星一期合同"

    sign = next(e for e in store.rows("scan_evidence") if e["证据编号"] == "EV-HX-002")
    assert sign["unique_source"] is True
    assert sign["_contract_id"] == 4
    assert sign["_risk_id"] == 27

    # 场景开始时风险27没有已签发回执
    receipts = [r for r in store.rows("attribution_receipt") if r.get("_risk_id") == 27]
    assert receipts == []
    # 恢复队列里有一笔尚未确认的登记请求
    req = store.find("registration_request", 1)
    assert req is not None and req.get("_risk_id") == 27
    assert "待确认" in req["status"] or "待确认" in str(req.get("请求状态"))


def test_contract_scoped_lists_do_not_cross_contracts():
    """从实际打开的合同进入的风险清单按稳定 id 圈定，同名不串案。"""
    risk_svc, _, _, store = _services()

    yq_items, yq_total = risk_svc.list_for_contract(4)
    eq_items, eq_total = risk_svc.list_for_contract(5)
    yq_ids = {r["id"] for r in yq_items}
    eq_ids = {r["id"] for r in eq_items}

    # 风险27作为「待核候选」只出现在一期清单（旧名称精确对应一期曾用名）
    assert 27 in yq_ids
    assert 27 not in eq_ids
    r27_yq = next(r for r in yq_items if r["id"] == 27)
    assert r27_yq["_scope_role"] == "待核候选"

    # 稳定归属的新风险各归各合同，互不串
    assert {6, 7, 8, 9, 10, 25} <= yq_ids
    assert {11, 12, 13, 14, 15, 20} <= eq_ids
    assert not ({6, 7, 8, 9, 10} & eq_ids)
    assert not ({11, 12, 13, 14, 15} & yq_ids)

    # 通用列表接口的 contract_id 作用域同样精确
    scoped_yq, total_yq = risk_svc.list_entries(scope={"contract_id": 4}, size=200)
    assert all(r.get("_contract_id") in (4, None) or (r.get("_attribution") or {}).get("contract_id") == 4
               for r in scoped_yq)
    assert any(r["id"] == 6 for r in scoped_yq)
    assert not any(r["id"] == 11 for r in scoped_yq)


def test_concurrent_recovery_of_risk27_only_one_contract_wins():
    """两位法务并发恢复风险27：一期凭签署页唯一归属成功，二期被拦截；建议唯一。"""
    risk_svc, _, _, store = _services()

    barrier = __import__("threading").Barrier(2)

    def recover(contract_id: int, actor: str):
        barrier.wait(timeout=10)
        return risk_svc.run_action(
            27, "登记风险", {"contract_id": contract_id, "actor": actor}
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_yq = pool.submit(recover, 4, "法务甲（一期清单）")
        fut_eq = pool.submit(recover, 5, "法务乙（二期清单）")
        entry_yq, msg_yq = fut_yq.result(timeout=30)
        entry_eq, msg_eq = fut_eq.result(timeout=30)

    # 一期请求取得归属与登记
    assert entry_yq is not None, f"一期登记应成功: {msg_yq}"
    assert entry_yq["_attribution"]["contract_id"] == 4
    receipt_no = entry_yq["_attribution"]["receipt_no"]
    assert receipt_no.startswith("ATTR-R0027")
    assert entry_yq["status"] == "已确认"

    # 二期请求必须被拦截，且说明不能认领的事实
    assert entry_eq is None, f"二期登记必须被拦截: {msg_eq}"
    for keyword in ("二期", "不能认领", "HX-CONT-0001", "签署页"):
        assert keyword in msg_eq, f"二期拦截说明缺少事实「{keyword}」: {msg_eq}"
    assert "HX-CONT-0002" in msg_eq  # 明确指出二期自身编号

    # 同一旧风险只生成一条修正建议，且原文来自一期扫描证据
    repls = [r for r in store.rows("replacement") if r.get("_risk_id") == 27]
    assert len(repls) == 1, f"风险27只能有一条建议，实际 {len(repls)}"
    repl = repls[0]
    assert repl["_contract_id"] == 4
    assert repl["_contract_code"] == "HX-CONT-0001"
    assert repl["_attribution_receipt_no"] == receipt_no
    assert "千分之五" in repl["原文摘录"] and "海星一期系统" in repl["原文摘录"]
    assert "2000元" not in repl["原文摘录"]  # 那是二期 EV-HX-003 的原文
    assert repl["_evidence_code"] == "EV-HX-001"
    assert set(repl["_evidence_ids"]) == {1, 2}  # 旧扫描页 + 唯一签署页

    # 回执只签发一张且归属一期
    receipts = [r for r in store.rows("attribution_receipt") if r.get("_risk_id") == 27]
    assert len(receipts) == 1
    assert receipts[0]["_contract_id"] == 4
    assert receipts[0]["status"] == "已签发"

    # 两笔请求都留痕：一期「已取得建议」并关联建议号；二期「已拦截」
    requests = [r for r in store.rows("registration_request") if r.get("_risk_id") == 27]
    attempts = [r for r in requests if r.get("_phase") in ("won", "rejected_conflict", "idempotent")]
    phases = {r["_phase"]: r for r in attempts}
    assert "won" in phases
    assert phases["won"]["_context_contract_id"] == 4
    assert phases["won"]["_suggestion_code"] == repl["登记编号"]
    assert "rejected_conflict" in phases
    assert phases["rejected_conflict"]["_context_contract_id"] == 5

    # 风险最终状态落库
    assert store.find("risk_entry", 27)["_contract_id"] == 4


def test_repeat_recovery_is_idempotent_no_duplicate_suggestion():
    """同一一期清单重复恢复：幂等承接，不重复回执/建议。"""
    risk_svc, _, _, store = _services()
    entry1, msg1 = risk_svc.run_action(27, "恢复登记", {"contract_id": 4, "actor": "法务甲"})
    assert entry1 is not None
    entry2, msg2 = risk_svc.run_action(27, "登记风险", {"contract_id": 4, "actor": "法务甲"})
    assert entry2 is not None
    assert "幂等" in msg2

    assert len([r for r in store.rows("replacement") if r.get("_risk_id") == 27]) == 1
    assert len([r for r in store.rows("attribution_receipt") if r.get("_risk_id") == 27]) == 1

    # 已归属一期后，二期再登记仍然被拦截
    entry_eq, msg_eq = risk_svc.run_action(27, "登记风险", {"contract_id": 5, "actor": "法务乙"})
    assert entry_eq is None
    assert "只允许归属一次" in msg_eq


def test_ambiguous_same_name_old_risk_stays_pending():
    """只写同名「海星合同」、无唯一证据的旧风险28：保留待核，两边都不能登记。"""
    risk_svc, _, _, store = _services()

    for cid in (4, 5):
        entry, msg = risk_svc.run_action(28, "登记风险", {"contract_id": cid, "actor": "法务"})
        assert entry is None, f"风险28在合同{cid}上下文应拦截"
        assert "待核" in msg
    risk28 = store.find("risk_entry", 28)
    assert risk28["status"] == "待核"
    assert risk28.get("_attribution") is None
    assert [r for r in store.rows("replacement") if r.get("_risk_id") == 28] == []
    assert [r for r in store.rows("attribution_receipt") if r.get("_risk_id") == 28] == []


def test_existing_approval_chain_source_preserved_and_adoption_carries_evidence():
    """已有建议/审批的旧记录原来源不变；新建议采纳时稳定证据链承接进审批。"""
    risk_svc, repl_svc, approval_svc, store = _services()

    # 历史链原样可查
    repl4 = store.find("replacement", 4)
    repl5 = store.find("replacement", 5)
    assert repl4["_risk_id"] == 25 and repl4["_contract_id"] == 4
    assert repl4["_evidence_ids"] == [9]
    assert repl5["_risk_id"] == 20 and repl5["_contract_id"] == 5
    assert repl5["_evidence_ids"] == [3]
    appr2 = store.find("approval", 2)
    appr3 = store.find("approval", 3)
    assert appr2["_replacement_id"] == 4 and appr2["_contract_id"] == 4
    assert appr3["_replacement_id"] == 5 and appr3["_contract_id"] == 5

    # 完成风险27归属并取得建议
    entry, _ = risk_svc.run_action(27, "登记风险", {"contract_id": 4, "actor": "法务甲"})
    assert entry is not None
    repl27 = next(r for r in store.rows("replacement") if r.get("_risk_id") == 27)

    # 采纳 → 审批节点必须携带锁定的合同/风险/证据，而不是按合同名重选
    adopted, msg = repl_svc.run_action(repl27["id"], "采纳建议")
    assert adopted is not None, msg
    approvals = [a for a in store.rows("approval") if a.get("_replacement_id") == repl27["id"]]
    assert len(approvals) == 1
    appr = approvals[0]
    assert appr["_risk_id"] == 27
    assert appr["_contract_id"] == 4
    assert appr["_contract_code"] == "HX-CONT-0001"
    assert set(appr["_evidence_ids"]) == {1, 2}
    assert appr["_attribution_receipt_no"] == repl27["_attribution_receipt_no"]

    # 审批通过 → 签章链正常
    approved, amsg = approval_svc.run_action(appr["id"], "审批通过")
    assert approved is not None, amsg
    stamps = [s for s in store.rows("stamp") if s.get("_approval_id") == appr["id"]]
    assert len(stamps) == 1
    assert stamps[0]["签章类型"] == "合同专用章"


def test_concurrent_storm_single_attribution():
    """6 个并发恢复请求（3 个一期上下文、3 个二期上下文）：归属唯一、建议唯一。"""
    risk_svc, _, _, store = _services()
    barrier = __import__("threading").Barrier(6)

    def call(cid: int, idx: int):
        barrier.wait(timeout=10)
        return risk_svc.run_action(27, "登记风险", {"contract_id": cid, "actor": f"法务{idx}"})

    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(call, 4 if i % 2 == 0 else 5, i) for i in range(6)]
        results = [f.result(timeout=30) for f in futs]

    # 所有一期上下文调用最终都成功（首个 won，其余幂等）；二期全部拦截
    ctx_of = [4 if i % 2 == 0 else 5 for i in range(6)]
    for cid, (entry, msg) in zip(ctx_of, results):
        if cid == 4:
            assert entry is not None, f"一期上下文应成功: {msg}"
            assert entry["_attribution"]["contract_id"] == 4
        else:
            assert entry is None, f"二期上下文必须拦截: {msg}"

    assert len([r for r in store.rows("replacement") if r.get("_risk_id") == 27]) == 1
    assert len([r for r in store.rows("attribution_receipt") if r.get("_risk_id") == 27]) == 1
    won_requests = [
        r for r in store.rows("registration_request")
        if r.get("_risk_id") == 27 and r.get("_phase") == "won"
    ]
    assert len(won_requests) == 1, f"只能有一笔 won 请求，实际 {len(won_requests)}"


def test_attribution_detail_and_evidence_api_data():
    """核验视图数据完整：裁决、证据原文、回执、建议都能按风险取出。"""
    risk_svc, repl_svc, _, store = _services()
    risk_svc.run_action(27, "登记风险", {"contract_id": 4, "actor": "法务甲"})

    detail = risk_svc.attribution_detail(27)
    assert detail is not None
    assert detail["decision"]["outcome"] == "settled"  # 已签发后再查为 settled
    assert detail["contract"]["登记编号"] == "HX-CONT-0001"
    codes = {e["证据编号"] for e in detail["evidence"]}
    assert {"EV-HX-001", "EV-HX-002"} <= codes
    assert len(detail["receipts"]) == 1
    assert len(detail["suggestions"]) == 1

    repl = detail["suggestions"][0]
    ev_detail = repl_svc.evidence_detail(repl["id"])
    assert ev_detail["contract"]["登记编号"] == "HX-CONT-0001"
    ev_codes = {e["证据编号"] for e in ev_detail["evidence"]}
    assert "EV-HX-001" in ev_codes and "EV-HX-002" in ev_codes
    assert "千分之五" in ev_detail["evidence"][0]["原文摘录"] or any(
        "千分之五" in e["原文摘录"] for e in ev_detail["evidence"]
    )
