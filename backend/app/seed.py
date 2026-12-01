"""种子数据：包含真实合同条款样例、审查规则和跨模块关联记录。"""
from __future__ import annotations

from typing import Any

SEED_ROWS: dict[str, list[dict[str, Any]]] = {
    "contract": [
        {
            "id": 1, "status": "草稿", "pending": True, "abnormal": False,
            "合同名称": "2026年度软件开发服务合同",
            "签约主体": "北京智远科技有限公司",
            "合同金额": 850000.0, "签署日期": "2026-09-01",
            "登记编号": "CONT-0001", "负责人": "张法务",
            "生效版本": "v1.0", "备注说明": "首次签订，待扫描条款风险",
        },
        {
            "id": 2, "status": "待确认", "pending": True, "abnormal": True,
            "合同名称": "数据中心运维服务协议",
            "签约主体": "深圳数据通信息技术有限公司",
            "合同金额": 1200000.0, "签署日期": "2026-09-15",
            "登记编号": "CONT-0002", "负责人": "李法务",
            "生效版本": "v1.0", "备注说明": "含高风险条款，已标记异常",
        },
        {
            "id": 3, "status": "已确认", "pending": False, "abnormal": False,
            "合同名称": "采购框架协议",
            "签约主体": "上海贸易有限公司",
            "合同金额": 560000.0, "签署日期": "2026-08-20",
            "登记编号": "CONT-0003", "负责人": "王法务",
            "生效版本": "v2.0", "备注说明": "已确认并完成审批",
        },
    ],
    "clause_scanner": [
        {
            "id": 1, "status": "待确认", "pending": True, "abnormal": True,
            "被扫合同": "2026年度软件开发服务合同",
            "扫描范围": "全部条款",
            "扫描结果": "共发现5项风险", "风险等级": "高风险",
            "登记编号": "CLAU-0001", "负责人": "张法务",
            "生效版本": "scan-v1", "备注说明": "高风险3项、中风险2项、低风险0项",
        },
        {
            "id": 2, "status": "草稿", "pending": True, "abnormal": False,
            "被扫合同": "数据中心运维服务协议",
            "扫描范围": "违约责任条款",
            "扫描结果": "共发现2项风险", "风险等级": "中风险",
            "登记编号": "CLAU-0002", "负责人": "李法务",
            "生效版本": "scan-v1", "备注说明": "中风险2项、低风险0项",
        },
    ],
    "risk_entry": [
        {
            "id": 1, "status": "草稿", "pending": True, "abnormal": True,
            "风险类型": "违约金过高", "涉及条款": "第1条 违约责任",
            "严重程度": "高风险", "处置状态": "待处置",
            "登记编号": "RISK-0001", "负责人": "张法务",
            "生效版本": "scan-1", "备注说明": "违约金为合同总额50%，超出合理范围",
        },
        {
            "id": 2, "status": "草稿", "pending": True, "abnormal": True,
            "风险类型": "知识产权归属不明", "涉及条款": "第2条 知识产权",
            "严重程度": "高风险", "处置状态": "待处置",
            "登记编号": "RISK-0002", "负责人": "张法务",
            "生效版本": "scan-1", "备注说明": "知识产权归属未明确约定",
        },
        {
            "id": 3, "status": "草稿", "pending": True, "abnormal": True,
            "风险类型": "损害赔偿范围不清", "涉及条款": "第1条 违约责任",
            "严重程度": "高风险", "处置状态": "待处置",
            "登记编号": "RISK-0003", "负责人": "张法务",
            "生效版本": "scan-1", "备注说明": "赔偿范围包含间接损失，未设上限",
        },
        {
            "id": 4, "status": "草稿", "pending": True, "abnormal": False,
            "风险类型": "保密条款范围过宽", "涉及条款": "第3条 保密义务",
            "严重程度": "中风险", "处置状态": "待处置",
            "登记编号": "RISK-0004", "负责人": "张法务",
            "生效版本": "scan-1", "备注说明": "保密范围不限且无期限",
        },
        {
            "id": 5, "status": "草稿", "pending": True, "abnormal": False,
            "风险类型": "单方解约权不平衡", "涉及条款": "第6条 合同解除",
            "严重程度": "高风险", "处置状态": "待处置",
            "登记编号": "RISK-0005", "负责人": "李法务",
            "生效版本": "scan-2", "备注说明": "甲方享有任意单方解除权",
        },
    ],
    "replacement": [
        {
            "id": 1, "status": "草稿", "pending": True, "abnormal": True,
            "原文摘录": "第1条 违约责任",
            "风险说明": "违约金为合同总额50%，涵盖直接损失、间接损失和预期利益",
            "修正方案": "调整违约金上限至合同总额20%，排除间接损失",
            "增补条款": "违约金上限不超实际损失1.3倍",
            "登记编号": "REPL-0001", "负责人": "张法务",
            "生效版本": "v1", "备注说明": "基于风险记录RISK-0001自动生成",
        },
        {
            "id": 2, "status": "草稿", "pending": True, "abnormal": True,
            "原文摘录": "第2条 知识产权",
            "风险说明": "知识产权归属未明确约定",
            "修正方案": "明确知识产权归属，区分背景IP和项目成果IP",
            "增补条款": "项目成果知识产权归委托方所有",
            "登记编号": "REPL-0002", "负责人": "张法务",
            "生效版本": "v1", "备注说明": "基于风险记录RISK-0002自动生成",
        },
        {
            "id": 3, "status": "草稿", "pending": True, "abnormal": False,
            "原文摘录": "第6条 合同解除",
            "风险说明": "甲方可随时单方解除合同，无违约责任",
            "修正方案": "改为双方协商解除，设定解约通知期和不合格处理",
            "增补条款": "提前30日书面通知，重大违约方可解除",
            "登记编号": "REPL-0003", "负责人": "李法务",
            "生效版本": "v1", "备注说明": "基于风险记录RISK-0005自动生成",
        },
    ],
    "rule_set": [
        {
            "id": 1, "status": "已确认", "pending": False, "abnormal": False,
            "规则名称": "违约金过高", "适用情形": "责任条款",
            "触发条件": "违约金、罚则、赔偿金，超过合理比例",
            "建议方案": "违约金上限为实际损失1.3倍或合同总额20%",
            "登记编号": "RULE-0001", "负责人": "系统导入",
            "生效版本": "vR001", "备注说明": "风险等级：高风险",
        },
        {
            "id": 2, "status": "已确认", "pending": False, "abnormal": False,
            "规则名称": "知识产权归属不明", "适用情形": "知识产权",
            "触发条件": "知识产权、技术成果归属未定或模糊",
            "建议方案": "明确区分背景IP和项目成果IP的归属和使用范围",
            "登记编号": "RULE-0002", "负责人": "系统导入",
            "生效版本": "vR003", "备注说明": "风险等级：高风险",
        },
        {
            "id": 3, "status": "已确认", "pending": False, "abnormal": False,
            "规则名称": "保密条款范围过宽", "适用情形": "保密条款",
            "触发条件": "保密义务不限范围或无限期",
            "建议方案": "限定保密信息范围和保密期限",
            "登记编号": "RULE-0003", "负责人": "系统导入",
            "生效版本": "vR004", "备注说明": "风险等级：中风险",
        },
        {
            "id": 4, "status": "已确认", "pending": False, "abnormal": False,
            "规则名称": "责任限制缺失", "适用情形": "责任条款",
            "触发条件": "责任限制、赔偿上限未约定",
            "建议方案": "增加责任限制条款，设定赔偿上限",
            "登记编号": "RULE-0004", "负责人": "系统导入",
            "生效版本": "vR002", "备注说明": "风险等级：高风险",
        },
        {
            "id": 5, "status": "已确认", "pending": False, "abnormal": False,
            "规则名称": "单方解约权不平衡", "适用情形": "终止条款",
            "触发条件": "一方有权任意单方解除合同",
            "建议方案": "平衡双方解除权，明确解除条件",
            "登记编号": "RULE-0005", "负责人": "系统导入",
            "生效版本": "vR008", "备注说明": "风险等级：高风险",
        },
        {
            "id": 6, "status": "草稿", "pending": True, "abnormal": False,
            "规则名称": "损害赔偿范围不清", "适用情形": "责任条款",
            "触发条件": "赔偿范围、损失计算未明确",
            "建议方案": "明确赔偿范围和计算方式",
            "登记编号": "RULE-0006", "负责人": "系统导入",
            "生效版本": "vR014", "备注说明": "风险等级：高风险，待启用",
        },
    ],
    "template": [
        {
            "id": 1, "status": "已确认", "pending": False, "abnormal": False,
            "模板名称": "软件开发服务标准合同模板",
            "合同类型": "技术服务",
            "版本号": "v2.1", "更新日期": "2026-08-01",
            "登记编号": "TEMP-0001", "负责人": "张法务",
            "生效版本": "v2.1", "备注说明": "已审核通过的标准模板",
        },
        {
            "id": 2, "status": "已确认", "pending": False, "abnormal": False,
            "模板名称": "采购框架协议模板",
            "合同类型": "采购",
            "版本号": "v1.0", "更新日期": "2026-06-15",
            "登记编号": "TEMP-0002", "负责人": "李法务",
            "生效版本": "v1.0", "备注说明": "采购合同通用模板",
        },
        {
            "id": 3, "status": "草稿", "pending": True, "abnormal": False,
            "模板名称": "保密协议模板",
            "合同类型": "保密协议",
            "版本号": "v0.5", "更新日期": "2026-09-10",
            "登记编号": "TEMP-0003", "负责人": "王法务",
            "生效版本": "v0.5", "备注说明": "草案阶段，尚未确认",
        },
    ],
    "compare": [
        {
            "id": 1, "status": "待确认", "pending": True, "abnormal": False,
            "基准版本": "合同#1: 2026年度软件开发服务合同",
            "对比版本": "合同#3: 采购框架协议",
            "差异数量": 5, "比对时间": "2026-09-20",
            "登记编号": "COMP-0001", "负责人": "张法务",
            "生效版本": "v1", "备注说明": "跨合同类型版本比对",
        },
    ],
    "approval": [
        {
            "id": 1, "status": "草稿", "pending": True, "abnormal": False,
            "审批人": "张法务", "审批意见": "",
            "审批时间": "", "流转状态": "待审批",
            "登记编号": "APPR-0001", "负责人": "张法务",
            "生效版本": "v1", "备注说明": "修正建议REPL-0001已采纳，待审批",
        },
    ],
    "stamp": [
        {
            "id": 1, "status": "草稿", "pending": True, "abnormal": False,
            "签章类型": "合同专用章", "用章时间": "",
            "用章人员": "张法务", "审批单号": "APPR-0001",
            "登记编号": "STAM-0001", "负责人": "张法务",
            "生效版本": "v1", "备注说明": "审批通过后自动生成签章申请",
        },
    ],
    "party_info": [
        {
            "id": 1, "status": "已确认", "pending": False, "abnormal": False,
            "主体名称": "北京智远科技有限公司",
            "统一代码": "91110108XXXXXXXXXX",
            "法定代表人": "张三", "经营状态": "正常经营",
            "登记编号": "PART-0001", "负责人": "张法务",
            "生效版本": "v1", "备注说明": "企业信用良好",
        },
        {
            "id": 2, "status": "已确认", "pending": False, "abnormal": False,
            "主体名称": "深圳数据通信息技术有限公司",
            "统一代码": "91440300XXXXXXXXXX",
            "法定代表人": "李四", "经营状态": "正常经营",
            "登记编号": "PART-0002", "负责人": "李法务",
            "生效版本": "v1", "备注说明": "IT运维服务商",
        },
    ],
    "archive": [{
        "id": 1, "status": "已确认", "pending": False, "abnormal": False,
        "归档分类": "采购类合同", "保存位置": "/contracts/2026/purchase/",
        "保管期限": "2026-09-01", "归档日期": "2026-09-01",
        "登记编号": "ARCH-0001", "负责人": "王法务",
        "生效版本": "v1", "备注说明": "合同已归档",
    }],
    "expiry": [{
        "id": 1, "status": "待确认", "pending": True, "abnormal": False,
        "关联合同": "采购框架协议", "到期性质": "合同自然到期",
        "提醒日期": "2027-08-20", "处置方式": "提前90天提醒续约",
        "登记编号": "EXPI-0001", "负责人": "王法务",
        "生效版本": "v1", "备注说明": "到期前需评估是否续约",
    }],
    "conflict": [{
        "id": 1, "status": "草稿", "pending": True, "abnormal": True,
        "冲突条款": "违约责任 vs 责任限制",
        "冲突根源": "违约赔偿范围包括间接损失，但缺少责任限制条款",
        "协商方案": "增加责任上限，排除间接损失",
        "最终结果": "待协商",
        "登记编号": "CONF-0001", "负责人": "张法务",
        "生效版本": "v1", "备注说明": "条款间存在潜在冲突",
    }],
    "amendment": [{
        "id": 1, "status": "草稿", "pending": True, "abnormal": False,
        "原始合同": "2026年度软件开发服务合同",
        "补充内容": "增加知识产权归属条款和验收标准补充协议",
        "签署日期": "2026-10-01", "生效条件": "双方签署后生效",
        "登记编号": "AMEN-0001", "负责人": "张法务",
        "生效版本": "v1", "备注说明": "补充IP归属和验收条款",
    }],
    "dispute": [{
        "id": 1, "status": "草稿", "pending": True, "abnormal": False,
        "案由": "合同履行争议",
        "涉案合同": "2026年度软件开发服务合同",
        "标的金额": 850000.0, "处理进展": "协商阶段",
        "登记编号": "DISP-0001", "负责人": "张法务",
        "生效版本": "v1", "备注说明": "双方就验收标准有分歧",
    }],
    "statistics": [{
        "id": 1, "status": "草稿", "pending": True, "abnormal": False,
        "统计周期": "2026年三季度",
        "合同总数": "15", "风险合同数": "8",
        "高频风险": "违约金过高(5次)、知识产权归属不明(3次)",
        "登记编号": "STAT-0001", "负责人": "张法务",
        "生效版本": "v1", "备注说明": "三季度风险统计汇总",
    }],
    "external_opinion": [{
        "id": 1, "status": "草稿", "pending": True, "abnormal": False,
        "律所名称": "北京正和法律事务所",
        "出具日期": "2026-09-05", "法律意见": "建议补充知识产权归属条款和赔偿责任限制",
        "引用条款": "第2条、第1条",
        "登记编号": "EXTE-0001", "负责人": "张法务",
        "生效版本": "v1", "备注说明": "外部律所审查意见",
    }],
    "knowledge": [{
        "id": 1, "status": "已确认", "pending": False, "abnormal": False,
        "案例名称": "某科技公司软件开发合同纠纷案",
        "案由分类": "合同纠纷",
        "裁判结果": "因知识产权归属不明，驳回主要诉求",
        "收录日期": "2026-08-15",
        "登记编号": "KNOW-0001", "负责人": "张法务",
        "生效版本": "v1", "备注说明": "典型：IP归属不清导致维权失败",
    }],
}


# ============================================================
# 海星串案场景
# 同一客户（海星海洋科技有限公司）的两份合同更名后同名：
#   id=4 海星一期：登记编号 HX-CONT-0001，现名「海星合同」，曾用名「海星一期合同」
#   id=5 海星二期：登记编号 HX-CONT-0002，2026-11 由「海星二期合同」更名为「海星合同」
# 旧风险 27 只写旧名称「海星一期合同」，刚补交的签署页 EV-HX-002 唯一指认一期；
# 归属回执在场景开始时尚未签发；两位法务将从各自合同清单并发恢复风险 27 的登记。
# ============================================================
def _add_starfish_scenario() -> None:
    SEED_ROWS["contract"].extend([
        {
            "id": 4, "status": "已确认", "pending": False, "abnormal": False,
            "合同名称": "海星合同",
            "签约主体": "海星海洋科技有限公司",
            "合同金额": 1280000.0, "签署日期": "2024-03-18",
            "登记编号": "HX-CONT-0001", "负责人": "陈法务",
            "生效版本": "v1.2", "备注说明": "海星一期项目主合同；2026年更名后与二期合同同名。",
            "曾用名": ["海星一期合同", "海星一期建设合同"],
            "客户编号": "KH-HX-001",
        },
        {
            "id": 5, "status": "已确认", "pending": False, "abnormal": False,
            "合同名称": "海星合同",
            "签约主体": "海星海洋科技有限公司",
            "合同金额": 2360000.0, "签署日期": "2025-06-02",
            "登记编号": "HX-CONT-0002", "负责人": "周法务",
            "生效版本": "v1.0",
            "备注说明": "海星二期园区项目合同；2026年11月由「海星二期合同」更名为「海星合同」，与一期同名。",
            "曾用名": ["海星二期合同", "海星二期建设合同"],
            "客户编号": "KH-HX-001",
        },
    ])

    SEED_ROWS["clause_scanner"].extend([
        {
            "id": 3, "status": "已确认", "pending": False, "abnormal": True,
            "被扫合同": "海星一期合同",
            "扫描范围": "全部条款（2024旧版扫描）",
            "扫描结果": "共发现4项风险", "风险等级": "高风险",
            "登记编号": "CLAU-0003", "负责人": "陈法务",
            "生效版本": "scan-hx-yq-old-2024",
            "备注说明": "一期旧扫描：记录只写旧合同名称，未留存稳定合同编号。",
            "_contract_id": 4, "_scan_code": "SCAN-HX-YQ-OLD-2024",
        },
        {
            "id": 4, "status": "已确认", "pending": False, "abnormal": True,
            "被扫合同": "海星二期合同",
            "扫描范围": "全部条款（2025旧版扫描）",
            "扫描结果": "共发现4项风险", "风险等级": "高风险",
            "登记编号": "CLAU-0004", "负责人": "周法务",
            "生效版本": "scan-hx-eq-old-2025",
            "备注说明": "二期旧扫描：记录只写旧合同名称。",
            "_contract_id": 5, "_scan_code": "SCAN-HX-EQ-OLD-2025",
        },
        {
            "id": 5, "status": "已确认", "pending": False, "abnormal": False,
            "被扫合同": "海星合同",
            "扫描范围": "全部条款（带扫描编号）",
            "扫描结果": "共发现5项风险", "风险等级": "高风险",
            "登记编号": "CLAU-0005", "负责人": "陈法务",
            "生效版本": "SCAN-HX-YQ-20260918",
            "备注说明": "一期更名后新扫描，扫描编号 SCAN-HX-YQ-20260918，风险均带扫描编号并稳定归属 HX-CONT-0001。",
            "_contract_id": 4, "_scan_code": "SCAN-HX-YQ-20260918",
        },
        {
            "id": 6, "status": "已确认", "pending": False, "abnormal": False,
            "被扫合同": "海星合同",
            "扫描范围": "全部条款（带扫描编号）",
            "扫描结果": "共发现5项风险", "风险等级": "高风险",
            "登记编号": "CLAU-0006", "负责人": "周法务",
            "生效版本": "SCAN-HX-EQ-20260925",
            "备注说明": "二期更名后新扫描，扫描编号 SCAN-HX-EQ-20260925，风险均带扫描编号并稳定归属 HX-CONT-0002。",
            "_contract_id": 5, "_scan_code": "SCAN-HX-EQ-20260925",
        },
    ])

    SEED_ROWS["scan_evidence"] = [
        {
            "id": 1, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-001", "证据类型": "旧扫描页",
            "来源扫描编号": "SCAN-HX-YQ-OLD-2024", "关联风险": "RISK-0027",
            "所属合同": "海星一期合同", "合同编号": "", "页码": "第4页",
            "原文摘录": "第4条 逾期交付责任：乙方逾期交付海星一期系统的，每逾期一日按合同总价的千分之五支付违约金；逾期超过三十日的，甲方有权解除合同并要求乙方支付合同总价30%的违约金。",
            "登记编号": "EVID-0001", "负责人": "陈法务", "生效版本": "scan-hx-yq-old-2024",
            "备注说明": "风险27的一期旧扫描证据页；只写旧名称，未写合同编号，不能单独作为唯一归属依据。",
            "_contract_id": None, "_risk_id": 27, "_scan_id": 3, "unique_source": False,
        },
        {
            "id": 2, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-002", "证据类型": "签署页（补交）",
            "来源扫描编号": "合同登记补交材料", "关联风险": "RISK-0027",
            "所属合同": "海星一期合同", "合同编号": "HX-CONT-0001", "页码": "签署页",
            "原文摘录": "《海星一期合同》合同编号：HX-CONT-0001。甲方：海星海洋科技有限公司（合同专用章）；乙方：海汐数字技术有限公司（公章）；签署日期：2024年3月18日；页脚标注「海星一期项目档案」。",
            "登记编号": "EVID-0002", "负责人": "陈法务", "生效版本": "v1.2",
            "备注说明": "合同登记员刚在旧风险27上补交的签署页，能唯一说明原来源。",
            "_contract_id": 4, "_risk_id": 27, "_scan_id": None, "unique_source": True,
            "指认说明": "签署页载明合同登记编号 HX-CONT-0001、项目名称「海星一期」并加盖海星海洋科技有限公司一期合同专用章，唯一指向合同 id=4（海星一期）；二期合同编号为 HX-CONT-0002，签署页无任何二期标识。",
        },
        {
            "id": 3, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-003", "证据类型": "旧扫描页",
            "来源扫描编号": "SCAN-HX-EQ-OLD-2025", "关联风险": "RISK-0020",
            "所属合同": "海星二期合同", "合同编号": "HX-CONT-0002", "页码": "第5页",
            "原文摘录": "第5条 园区运维：乙方为海星二期智慧园区提供7×24小时运维服务，故障响应超过15分钟的，每小时支付违约金2000元。",
            "登记编号": "EVID-0003", "负责人": "周法务", "生效版本": "scan-hx-eq-old-2025",
            "备注说明": "风险20历史建议与审批的原始证据，归属二期，来源保持可查。",
            "_contract_id": 5, "_risk_id": 20, "_scan_id": 4, "unique_source": False,
        },
        {
            "id": 4, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-004", "证据类型": "新扫描页",
            "来源扫描编号": "SCAN-HX-YQ-20260918", "关联风险": "RISK-0006",
            "所属合同": "海星合同", "合同编号": "HX-CONT-0001", "页码": "第1页",
            "原文摘录": "第1条 违约责任：违约金为合同总额50%，赔偿范围包括直接损失、间接损失和预期利益损失。（扫描编号 SCAN-HX-YQ-20260918）",
            "登记编号": "EVID-0004", "负责人": "陈法务", "生效版本": "SCAN-HX-YQ-20260918",
            "备注说明": "一期新扫描风险6的证据，稳定归属 HX-CONT-0001。",
            "_contract_id": 4, "_risk_id": 6, "_scan_id": 5, "unique_source": False,
        },
        {
            "id": 5, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-005", "证据类型": "新扫描页",
            "来源扫描编号": "SCAN-HX-YQ-20260918", "关联风险": "RISK-0007",
            "所属合同": "海星合同", "合同编号": "HX-CONT-0001", "页码": "第2页",
            "原文摘录": "第2条 知识产权：合同履行过程中产生的技术成果知识产权归属尚未明确约定。（扫描编号 SCAN-HX-YQ-20260918）",
            "登记编号": "EVID-0005", "负责人": "陈法务", "生效版本": "SCAN-HX-YQ-20260918",
            "备注说明": "一期新扫描风险7的证据。",
            "_contract_id": 4, "_risk_id": 7, "_scan_id": 5, "unique_source": False,
        },
        {
            "id": 6, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-006", "证据类型": "新扫描页",
            "来源扫描编号": "SCAN-HX-EQ-20260925", "关联风险": "RISK-0011",
            "所属合同": "海星合同", "合同编号": "HX-CONT-0002", "页码": "第1页",
            "原文摘录": "第1条 违约责任：海星二期智慧园区平台合同违约金为合同总额40%。（扫描编号 SCAN-HX-EQ-20260925）",
            "登记编号": "EVID-0006", "负责人": "周法务", "生效版本": "SCAN-HX-EQ-20260925",
            "备注说明": "二期新扫描风险11的证据，稳定归属 HX-CONT-0002；与一期证据原文不同。",
            "_contract_id": 5, "_risk_id": 11, "_scan_id": 6, "unique_source": False,
        },
        {
            "id": 7, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-007", "证据类型": "新扫描页",
            "来源扫描编号": "SCAN-HX-EQ-20260925", "关联风险": "RISK-0012",
            "所属合同": "海星合同", "合同编号": "HX-CONT-0002", "页码": "第3页",
            "原文摘录": "第3条 责任限制：乙方赔偿责任无上限，且赔偿范围包括一切间接损失。（扫描编号 SCAN-HX-EQ-20260925）",
            "登记编号": "EVID-0007", "负责人": "周法务", "生效版本": "SCAN-HX-EQ-20260925",
            "备注说明": "二期新扫描风险12的证据。",
            "_contract_id": 5, "_risk_id": 12, "_scan_id": 6, "unique_source": False,
        },
        {
            "id": 8, "status": "待核", "pending": True, "abnormal": False,
            "证据编号": "EV-HX-008", "证据类型": "旧扫描页",
            "来源扫描编号": "SCAN-HX-EQ-OLD-2025", "关联风险": "RISK-0023",
            "所属合同": "海星二期合同", "合同编号": "", "页码": "第2页",
            "原文摘录": "第2条 保密义务：保密期限不限，保密范围包括双方一切信息。",
            "登记编号": "EVID-0008", "负责人": "周法务", "生效版本": "scan-hx-eq-old-2025",
            "备注说明": "仅有旧名称文本、无合同编号或签署页佐证，归属保留待核。",
            "_contract_id": None, "_risk_id": 23, "_scan_id": 4, "unique_source": False,
        },
        {
            "id": 9, "status": "已确认", "pending": False, "abnormal": False,
            "证据编号": "EV-HX-009", "证据类型": "旧扫描页",
            "来源扫描编号": "SCAN-HX-YQ-OLD-2024", "关联风险": "RISK-0025",
            "所属合同": "海星一期合同", "合同编号": "HX-CONT-0001", "页码": "第2页",
            "原文摘录": "第2条 知识产权：项目实施过程中形成的软件代码与技术文档知识产权归属尚未明确约定。（2024年一期旧扫描）",
            "登记编号": "EVID-0009", "负责人": "陈法务", "生效版本": "scan-hx-yq-old-2024",
            "备注说明": "风险25已生成建议 REPL-0004 并完成审批 APPR-0002，原始来源保持可查。",
            "_contract_id": 4, "_risk_id": 25, "_scan_id": 3, "unique_source": False,
        },
    ]

    def _risk(
        rid: int, rtype: str, clause: str, level: str, owner: str, version: str,
        note: str, *, contract_name: str = "", contract_code: str = "", scan_code: str = "",
        contract_id: int | None = None, scan_id: int | None = None,
        evidence_ids: list[int] | None = None, status: str = "草稿", pending: bool = True,
        abnormal: bool = False, disposal: str = "待处置", resolution: str = "",
        attribution: dict | None = None, legacy_only: bool = False,
    ) -> dict[str, Any]:
        row = {
            "id": rid, "status": status, "pending": pending, "abnormal": abnormal,
            "风险类型": rtype, "涉及条款": clause, "严重程度": level,
            "处置状态": disposal, "登记编号": f"RISK-{rid:04d}",
            "负责人": owner, "生效版本": version, "备注说明": note,
            "所属合同": contract_name, "合同编号": contract_code, "扫描编号": scan_code,
            "_resolution": resolution,
        }
        if contract_id is not None:
            row["_contract_id"] = contract_id
        if scan_id is not None:
            row["_scan_id"] = scan_id
        if evidence_ids:
            row["_evidence_ids"] = evidence_ids
        if attribution is not None:
            row["_attribution"] = attribution
        if legacy_only:
            row["_legacy_name_only"] = True
        return row

    starfish_risks: list[dict[str, Any]] = []
    # 一期更名后新扫描：带扫描编号、稳定合同归属（id 6-10）
    starfish_risks += [
        _risk(6, "违约金过高", "第1条 违约责任：违约金为合同总额50%，赔偿含直接、间接及预期利益损失。", "高风险",
              "陈法务", "SCAN-HX-YQ-20260918", "一期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0001", scan_code="SCAN-HX-YQ-20260918",
              contract_id=4, scan_id=5, evidence_ids=[4], abnormal=True,
              resolution="调整违约金上限至合同总额20%，排除间接损失"),
        _risk(7, "知识产权归属不明", "第2条 知识产权：项目成果知识产权归属尚未明确约定。", "高风险",
              "陈法务", "SCAN-HX-YQ-20260918", "一期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0001", scan_code="SCAN-HX-YQ-20260918",
              contract_id=4, scan_id=5, evidence_ids=[5], abnormal=True,
              resolution="明确背景IP与项目成果IP归属"),
        _risk(8, "保密条款范围过宽", "第3条 保密义务：无限期保密，范围包括一切信息。", "中风险",
              "陈法务", "SCAN-HX-YQ-20260918", "一期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0001", scan_code="SCAN-HX-YQ-20260918",
              contract_id=4, scan_id=5, resolution="限定保密范围和期限"),
        _risk(9, "单方解约权不平衡", "第4条 合同解除：甲方可随时单方解除且不承担违约责任。", "高风险",
              "陈法务", "SCAN-HX-YQ-20260918", "一期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0001", scan_code="SCAN-HX-YQ-20260918",
              contract_id=4, scan_id=5, abnormal=True, resolution="平衡双方解除权并设通知期"),
        _risk(10, "验收标准缺失", "第5条 验收：验收标准、流程与不合格处理未明确。", "中风险",
              "陈法务", "SCAN-HX-YQ-20260918", "一期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0001", scan_code="SCAN-HX-YQ-20260918",
              contract_id=4, scan_id=5, resolution="补充验收标准与流程"),
    ]
    # 二期更名后新扫描：带扫描编号、稳定合同归属（id 11-15）
    starfish_risks += [
        _risk(11, "违约金过高", "第1条 违约责任：海星二期园区平台合同违约金为合同总额40%。", "高风险",
              "周法务", "SCAN-HX-EQ-20260925", "二期新扫描风险，带扫描编号；原文与一期不同。",
              contract_name="海星合同", contract_code="HX-CONT-0002", scan_code="SCAN-HX-EQ-20260925",
              contract_id=5, scan_id=6, evidence_ids=[6], abnormal=True,
              resolution="调整违约金上限至合同总额20%"),
        _risk(12, "责任限制缺失", "第3条 责任限制：乙方赔偿责任无上限并包含间接损失。", "高风险",
              "周法务", "SCAN-HX-EQ-20260925", "二期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0002", scan_code="SCAN-HX-EQ-20260925",
              contract_id=5, scan_id=6, evidence_ids=[7], abnormal=True,
              resolution="增加责任限制条款并设定赔偿上限"),
        _risk(13, "保密条款范围过宽", "第2条 保密义务：保密期限约定为永久。", "中风险",
              "周法务", "SCAN-HX-EQ-20260925", "二期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0002", scan_code="SCAN-HX-EQ-20260925",
              contract_id=5, scan_id=6, resolution="限定保密期限"),
        _risk(14, "管辖条款不利", "第6条 争议解决：争议一律由甲方住所地法院管辖。", "中风险",
              "周法务", "SCAN-HX-EQ-20260925", "二期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0002", scan_code="SCAN-HX-EQ-20260925",
              contract_id=5, scan_id=6, resolution="选择中立管辖法院或仲裁机构"),
        _risk(15, "付款条件不明确", "第4条 付款：付款条件、节点与结算方式未约定。", "中风险",
              "周法务", "SCAN-HX-EQ-20260925", "二期新扫描风险，带扫描编号。",
              contract_name="海星合同", contract_code="HX-CONT-0002", scan_code="SCAN-HX-EQ-20260925",
              contract_id=5, scan_id=6, resolution="明确付款节点与验收挂钩"),
    ]
    # 二期旧条目：只写旧名称（id 16-23）
    starfish_risks += [
        _risk(16, "保密条款范围过宽", "第2条 保密义务：保密信息包括一切资料且无期限。", "中风险",
              "周法务", "scan-hx-eq-old-2025", "二期旧条目，只写旧名称「海星二期合同」。",
              contract_name="海星二期合同", scan_id=4, legacy_only=True),
        _risk(17, "付款条件不明确", "第4条 价款支付：支付条件与时间未约定。", "中风险",
              "周法务", "scan-hx-eq-old-2025", "二期旧条目，只写旧名称。",
              contract_name="海星二期合同", scan_id=4, legacy_only=True),
        _risk(18, "验收标准缺失", "第3条 交付验收：验收标准未明确。", "中风险",
              "周法务", "scan-hx-eq-old-2025", "二期旧条目，只写旧名称。",
              contract_name="海星二期合同", scan_id=4, legacy_only=True),
        _risk(19, "管辖条款不利", "第6条 争议解决：由甲方所在地法院管辖。", "中风险",
              "周法务", "scan-hx-eq-old-2025", "二期旧条目，只写旧名称。",
              contract_name="海星二期合同", scan_id=4, legacy_only=True),
        _risk(20, "违约金过高", "第5条 园区运维：故障响应超过15分钟的，每小时支付违约金2000元。", "高风险",
              "周法务", "scan-hx-eq-old-2025",
              "二期旧风险，已生成建议 REPL-0005 并审批 APPR-0003，历史归属 HX-CONT-0002，原来源可查。",
              contract_name="海星合同", contract_code="HX-CONT-0002", scan_id=4, evidence_ids=[3],
              status="已确认", pending=False, abnormal=True, disposal="已登记",
              resolution="将运维违约金调整为按日封顶并设合理响应期",
              attribution={"status": "已签发", "receipt_no": "ATTR-R0020-C0005", "contract_id": 5,
                            "contract_name": "海星合同", "contract_code": "HX-CONT-0002",
                            "proof": "historical_chain", "evidence_ids": [3],
                            "decided_by": "周法务", "decided_at": "2026-02-03 09:10:00"}),
        _risk(21, "单方解约权不平衡", "第7条 合同解除：甲方可随时解除园区服务合同。", "高风险",
              "周法务", "scan-hx-eq-old-2025", "二期旧条目，只写旧名称。",
              contract_name="海星二期合同", scan_id=4, legacy_only=True, abnormal=True),
        _risk(22, "损害赔偿范围不清", "第8条 赔偿范围：损失范围与计算方式未明确。", "高风险",
              "周法务", "scan-hx-eq-old-2025", "二期旧条目，只写旧名称。",
              contract_name="海星二期合同", scan_id=4, legacy_only=True, abnormal=True),
        _risk(23, "保密条款范围过宽", "第2条 保密义务：保密期限不限，范围包括双方一切信息。", "中风险",
              "周法务", "scan-hx-eq-old-2025",
              "二期旧条目：仅有旧名称扫描页 EV-HX-008，无合同编号或唯一签署证据，无法按新规则唯一归属，保留待核。",
              contract_name="海星二期合同", scan_id=4, evidence_ids=[8],
              status="待核", pending=True, disposal="归属待核", legacy_only=True),
    ]
    # 一期旧条目（id 24-27），其中 27 为串案焦点
    starfish_risks += [
        _risk(24, "保密条款范围过宽", "第3条 保密义务：保密义务长期有效且范围过宽。", "中风险",
              "陈法务", "scan-hx-yq-old-2024", "一期旧条目，只写旧名称「海星一期合同」。",
              contract_name="海星一期合同", scan_id=3, legacy_only=True),
        _risk(25, "知识产权归属不明", "第2条 知识产权：软件代码与技术文档归属尚未明确约定。", "高风险",
              "陈法务", "scan-hx-yq-old-2024",
              "一期旧风险，已生成建议 REPL-0004 并审批 APPR-0002，历史归属 HX-CONT-0001，原来源保持可查。",
              contract_name="海星合同", contract_code="HX-CONT-0001", scan_id=3, evidence_ids=[9],
              status="已确认", pending=False, abnormal=True, disposal="已登记",
              resolution="明确项目成果知识产权归委托方所有",
              attribution={"status": "已签发", "receipt_no": "ATTR-R0025-C0004", "contract_id": 4,
                            "contract_name": "海星合同", "contract_code": "HX-CONT-0001",
                            "proof": "historical_chain", "evidence_ids": [9],
                            "decided_by": "陈法务", "decided_at": "2026-01-12 10:20:00"}),
        _risk(26, "单方解约权不平衡", "第6条 合同解除：甲方有权随时单方解除一期合同。", "高风险",
              "陈法务", "scan-hx-yq-old-2024", "一期旧条目，只写旧名称。",
              contract_name="海星一期合同", scan_id=3, legacy_only=True, abnormal=True),
        _risk(27, "逾期违约金过高",
              "第4条 逾期交付责任：乙方逾期交付海星一期系统，每逾期一日按合同总价千分之五支付违约金，逾期超三十日另付合同总价30%违约金。",
              "高风险", "陈法务", "scan-hx-yq-old-2024",
              "串案焦点旧风险：记录只写旧名称「海星一期合同」，按名称检索曾错误串到更名后的海星二期；"
              "合同登记员刚补交唯一指认一期的签署页 EV-HX-002，归属回执尚未签发；两位法务将并发恢复本登记请求。",
              contract_name="海星一期合同", contract_code="", scan_code="",
              scan_id=3, evidence_ids=[1, 2], status="待核", pending=True, abnormal=True,
              disposal="归属待核", resolution="将逾期违约金调降至每日万分之五并设置上限",
              legacy_only=True),
    ]
    # 更名后只写同名、无法唯一归属的旧条目（id 28）
    starfish_risks.append(
        _risk(28, "违约责任约定不明",
              "第1条 违约责任：违约责任与赔偿计算方式约定不明（旧条目）。", "中风险",
              "陈法务", "scan-hx-rename-legacy",
              "旧条目合同名仅写更名后的同名「海星合同」，而一期 HX-CONT-0001 与二期 HX-CONT-0002 现同名；"
              "无扫描编号、无签署页，无法唯一归属，保留待核，不得因名称更换自动转给任一合同。",
              contract_name="海星合同", legacy_only=True, status="待核", pending=True,
              disposal="归属待核")
    )
    SEED_ROWS["risk_entry"].extend(starfish_risks)

    SEED_ROWS["replacement"].extend([
        {
            "id": 4, "status": "已确认", "pending": False, "abnormal": True,
            "原文摘录": "第2条 知识产权：项目实施过程中形成的软件代码与技术文档知识产权归属尚未明确约定。（2024年一期旧扫描 EV-HX-009）",
            "风险说明": "风险类型：知识产权归属不明，严重程度：高风险；确认归属：海星一期合同 HX-CONT-0001（回执 ATTR-R0025-C0004）",
            "修正方案": "明确区分背景知识产权与项目成果知识产权，约定项目成果归委托方所有、乙方保留背景IP。",
            "增补条款": "项目成果知识产权归海星海洋科技有限公司所有，乙方仅保留其背景技术知识产权。",
            "归属合同": "海星合同", "合同编号": "HX-CONT-0001", "来源证据": "EV-HX-009",
            "登记编号": "REPL-0004", "负责人": "陈法务", "生效版本": "v1.0",
            "备注说明": "基于风险记录 RISK-0025 生成；已采纳并审批通过（APPR-0002），原来源保持可查。",
            "_risk_id": 25, "_linked_risk": "RISK-0025", "_contract_id": 4,
            "_contract_code": "HX-CONT-0001", "_evidence_ids": [9], "_evidence_code": "EV-HX-009",
            "_attribution_receipt_no": "ATTR-R0025-C0004",
        },
        {
            "id": 5, "status": "已确认", "pending": False, "abnormal": True,
            "原文摘录": "第5条 园区运维：乙方为海星二期智慧园区提供7×24小时运维服务，故障响应超过15分钟的，每小时支付违约金2000元。（旧扫描 EV-HX-003）",
            "风险说明": "风险类型：违约金过高，严重程度：高风险；确认归属：海星二期合同 HX-CONT-0002（回执 ATTR-R0020-C0005）",
            "修正方案": "将运维违约金调整为按日累计并设置合同总额上限，增设合理响应宽限期。",
            "增补条款": "单次故障违约金不超过500元，单日累计不超过合同年费的5%。",
            "归属合同": "海星合同", "合同编号": "HX-CONT-0002", "来源证据": "EV-HX-003",
            "登记编号": "REPL-0005", "负责人": "周法务", "生效版本": "v1.0",
            "备注说明": "基于风险记录 RISK-0020 生成；已采纳并审批通过（APPR-0003），原来源保持可查。",
            "_risk_id": 20, "_linked_risk": "RISK-0020", "_contract_id": 5,
            "_contract_code": "HX-CONT-0002", "_evidence_ids": [3], "_evidence_code": "EV-HX-003",
            "_attribution_receipt_no": "ATTR-R0020-C0005",
        },
    ])

    SEED_ROWS["approval"].extend([
        {
            "id": 2, "status": "已确认", "pending": False, "abnormal": False,
            "审批人": "陈法务", "审批意见": "同意按修正方案补充知识产权归属条款。",
            "审批时间": "2026-01-12 10:20:00", "流转状态": "已审批",
            "登记编号": "APPR-0002", "负责人": "陈法务", "生效版本": "v1.0",
            "备注说明": "修正建议 REPL-0004 已采纳并审批通过；来源风险 RISK-0025 归属一期 HX-CONT-0001。",
            "_replacement_id": 4, "_replacement_code": "REPL-0004",
            "_risk_id": 25, "_contract_id": 4, "_contract_code": "HX-CONT-0001",
            "_evidence_ids": [9],
        },
        {
            "id": 3, "status": "已确认", "pending": False, "abnormal": False,
            "审批人": "周法务", "审批意见": "同意调整运维违约金上限。",
            "审批时间": "2026-02-03 09:10:00", "流转状态": "已审批",
            "登记编号": "APPR-0003", "负责人": "周法务", "生效版本": "v1.0",
            "备注说明": "修正建议 REPL-0005 已采纳并审批通过；来源风险 RISK-0020 归属二期 HX-CONT-0002。",
            "_replacement_id": 5, "_replacement_code": "REPL-0005",
            "_risk_id": 20, "_contract_id": 5, "_contract_code": "HX-CONT-0002",
            "_evidence_ids": [3],
        },
    ])

    SEED_ROWS["stamp"].extend([
        {
            "id": 2, "status": "已确认", "pending": False, "abnormal": False,
            "签章类型": "合同专用章", "用章时间": "2026-01-12 11:00:00",
            "用章人员": "陈法务", "审批单号": "APPR-0002",
            "登记编号": "STAM-0002", "负责人": "陈法务", "生效版本": "v1.0",
            "备注说明": "REPL-0004 审批通过后签章，对应一期知识产权补充条款。",
            "_approval_id": 2, "_approval_code": "APPR-0002", "_contract_id": 4,
        },
        {
            "id": 3, "status": "已确认", "pending": False, "abnormal": False,
            "签章类型": "合同专用章", "用章时间": "2026-02-03 10:00:00",
            "用章人员": "周法务", "审批单号": "APPR-0003",
            "登记编号": "STAM-0003", "负责人": "周法务", "生效版本": "v1.0",
            "备注说明": "REPL-0005 审批通过后签章，对应二期运维违约金调整。",
            "_approval_id": 3, "_approval_code": "APPR-0003", "_contract_id": 5,
        },
    ])

    SEED_ROWS["attribution_receipt"] = [
        {
            "id": 1, "status": "已签发", "pending": False, "abnormal": False,
            "回执编号": "ATTR-R0025-C0004", "风险编号": "RISK-0025",
            "归属合同": "海星合同", "合同编号": "HX-CONT-0001",
            "核认结论": "唯一归属海星一期（id=4）", "依据证据": "EV-HX-009",
            "签发人": "陈法务", "登记编号": "ATTR-0001", "负责人": "陈法务",
            "生效版本": "v1.0", "备注说明": "历史归属回执，关联建议 REPL-0004、审批 APPR-0002，原来源保持可查。",
            "_risk_id": 25, "_contract_id": 4, "_evidence_ids": [9],
        },
        {
            "id": 2, "status": "已签发", "pending": False, "abnormal": False,
            "回执编号": "ATTR-R0020-C0005", "风险编号": "RISK-0020",
            "归属合同": "海星合同", "合同编号": "HX-CONT-0002",
            "核认结论": "唯一归属海星二期（id=5）", "依据证据": "EV-HX-003",
            "签发人": "周法务", "登记编号": "ATTR-0002", "负责人": "周法务",
            "生效版本": "v1.0", "备注说明": "历史归属回执，关联建议 REPL-0005、审批 APPR-0003，原来源保持可查。",
            "_risk_id": 20, "_contract_id": 5, "_evidence_ids": [3],
        },
    ]

    SEED_ROWS["registration_request"] = [
        {
            "id": 1, "status": "待确认", "pending": True, "abnormal": True,
            "请求编号": "REG-STAR-27-001", "关联风险": "RISK-0027",
            "请求合同": "海星合同（串案恢复队列）", "申请人": "风险登记岗",
            "请求状态": "恢复中·尚未确认", "登记编号": "REG-0001",
            "负责人": "陈法务", "生效版本": "scan-hx-yq-old-2024",
            "备注说明": "海星串案后旧风险27的登记请求正在恢复；签署页 EV-HX-002 已补交且唯一指认一期，归属回执尚未签发；两位法务将分别从一期（HX-CONT-0001）与二期（HX-CONT-0002）风险清单并发恢复。",
            "_risk_id": 27, "_contract_id": None,
        },
    ]


_add_starfish_scenario()
