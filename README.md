# 合同风险条款审查台

法务、业务人员和签约方在审查台中对合同条款进行文本比对、风险提示和条款修正，系统基于本地规则匹配识别常见条款陷阱并提供替换建议。

界面使用 Vue 3 + Vite + TypeScript，服务使用 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              21个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 合同登记 | `contract` | 合同 | 合同名称、签约主体、合同金额 |
| 条款扫描 | `clause_scanner` | 扫描报告 | 被扫合同、扫描范围、扫描结果 |
| 风险记录 | `risk_entry` | 风险条目 | 风险类型、涉及条款、严重程度 |
| 修正建议 | `replacement` | 建议条目 | 原文摘录、风险说明、修正方案 |
| 审查规则 | `rule_set` | 规则 | 规则名称、适用情形、触发条件 |
| 模板管理 | `template` | 模板 | 模板名称、合同类型、版本号 |
| 版本比对 | `compare` | 比对记录 | 基准版本、对比版本、差异数量 |
| 审批流程 | `approval` | 审批节点 | 审批人、审批意见、审批时间 |
| 签章管理 | `stamp` | 签章记录 | 签章类型、用章时间、用章人员 |
| 签约方信息 | `party_info` | 签约方 | 主体名称、统一代码、法定代表人 |
| 归档记录 | `archive` | 归档 | 归档分类、保存位置、保管期限 |
| 到期提醒 | `expiry` | 提醒记录 | 关联合同、到期性质、提醒日期 |
| 条款冲突 | `conflict` | 冲突记录 | 冲突条款、冲突根源、协商方案 |
| 补充协议 | `amendment` | 补充协议 | 原始合同、补充内容、签署日期 |
| 争议案件 | `dispute` | 案件 | 案由、涉案合同、标的金额 |
| 风险统计 | `statistics` | 统计报告 | 统计周期、合同总数、风险合同数 |
| 外聘意见 | `external_opinion` | 意见书 | 律所名称、出具日期、法律意见 |
| 案例库 | `knowledge` | 案例 | 案例名称、案由分类、裁判结果 |
| 扫描证据 | `scan_evidence` | 证据材料 | 证据编号、证据类型、原文摘录、稳定合同/风险/扫描关联 |
| 登记请求 | `registration_request` | 恢复登记请求 | 请求编号、合同上下文、请求状态、承接建议号 |
| 归属回执 | `attribution_receipt` | 归属回执 | 回执编号、归属合同、依据证据、签发状态 |

## 证据归属与「海星串案」修复

同一客户的「海星一期」（合同 id=4，编号 `HX-CONT-0001`）与「海星二期」
（合同 id=5，编号 `HX-CONT-0002`）更名后同名「海星合同」。旧风险 **27**
（`RISK-0027`）只写旧名称「海星一期合同」，合同登记员补交的签署页
`EV-HX-002` 载明合同编号 `HX-CONT-0001` 与一期用印，可唯一指认一期。
修复后的归属规则：

- **按实际打开的合同办理**：合同登记每行提供「风险清单」，进入
  `/risk_entry?contractId=<合同id>`；列表与动作都携带稳定 `contract_id`，
  不再用合同名做子串/互相包含匹配。`GET /api/risk_entry?contract_id=...`
  与 `GET /api/contract/{id}/risks` 只返回该合同稳定归属的风险，
  旧名称精确命中曾用名的无链接条目以「待核候选」进入，已稳定归属他合同的
  风险即使同名也不串入。
- **证据按稳定编号消费**：证据行用 `_contract_id/_risk_id/_scan_id` 关联；
  建议的 `原文摘录` 取风险条款对应的扫描页原文，签署页只作归属证据。
  修正建议继承确认归属命中的合同与证据 id，采纳生成审批节点时原样搬运，
  不再按合同名重新选择证据（`GET /api/replacement/{id}/evidence` 可核对）。
- **冲突拦截与一次归属**：登记/恢复动作支持 `{action, contract_id, actor}`
  上下文（通用动作接口与 `POST /api/risk_entry/{id}/recover`）。裁决以
  唯一来源证据（`unique_source`）→ 证据稳定 id → 风险扫描 id → 精确名称
  候选的顺序进行；证据指向与发起合同不一致时返回 `ok:false` 并说明事实
  （二期 `HX-CONT-0002` 不能认领）。核认闸门在 SQLite `BEGIN IMMEDIATE`
  写事务内完成，回执与建议幂等：同一旧风险只签发一张回执、只生成一条建议，
  并发恢复不会给两份合同同时生成建议。
- **待核与历史链保留**：无法唯一归属的旧风险（如只写同名「海星合同」的
  风险 28、仅有旧名称页的风险 23）保持「待核」，不自动转给更名后的任一
  合同；已有建议/审批的旧链（`REPL-0004/APPR-0002` 归属一期、
  `REPL-0005/APPR-0003` 归属二期）原来源链接不变。
- 核验视图：`GET /api/risk_entry/{id}/attribution` 返回裁决、证据原文、
  回执与两笔并发请求留痕（`registration_request` 中 `won` 一笔关联建议号，
  `rejected_conflict` 一笔记录拦截事实）。

回归测试：`cd backend && .venv/bin/pytest tests/test_starfish_attribution.py -q`
（含双线程/六线程并发恢复风险 27 的确定性断言，整套测试 `pytest tests/` 共 24 项）。

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 各模块的校验和状态流转位于对应的服务文件中。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。
