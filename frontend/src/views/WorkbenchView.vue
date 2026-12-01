<template>
  <section class="page" :data-module="meta.key">
    <header class="page-head">
      <div>
        <h2>{{ meta.name }}</h2>
        <p class="page-desc">{{ meta.desc }}</p>
      </div>
      <div class="page-actions">
        <button class="btn primary" data-testid="open-create" type="button" @click="openCreate">
          登记{{ meta.entity }}
        </button>
        <button class="btn" data-testid="export" type="button" @click="exportRows">
          导出{{ meta.name }}清单
        </button>
      </div>
    </header>

    <div v-if="noticeMessage" class="notice-banner" data-testid="action-notice" role="status">
      {{ noticeMessage }}
    </div>
    <div v-if="errorMessage" class="notice-banner error" data-testid="action-error" role="alert">
      {{ errorMessage }}
    </div>

    <!-- 合同作用域：从实际打开的合同进入风险/建议办理 -->
    <div v-if="scopeContract" class="scope-banner" data-testid="contract-scope-banner">
      <div class="scope-info">
        <strong>当前办理合同：{{ scopeContract['合同名称'] }}</strong>
        <span class="scope-meta">登记编号 {{ scopeContract['登记编号'] }} · 合同 id {{ scopeContract.id }} · 签约主体 {{ scopeContract['签约主体'] }}</span>
        <span v-if="formerNames.length" class="scope-meta">曾用名：{{ formerNames.join('、') }}</span>
        <span class="scope-lock">风险读取与登记按该合同的稳定 id 与版本圈定，标题相同/互相包含不会串到其他合同</span>
      </div>
      <div class="scope-controls">
        <label class="actor-field">
          <span>办理法务</span>
          <input v-model="actorName" data-testid="actor-name" placeholder="输入法务姓名" />
        </label>
        <button class="btn ghost" data-testid="clear-scope" type="button" @click="clearScope">
          退出合同清单
        </button>
      </div>
    </div>
    <div v-else-if="meta.key === 'risk_entry'" class="scope-hint" data-testid="global-risk-hint">
      当前为全部风险列表。请先在「合同登记」中打开某份合同的「风险清单」进入办理；
      对旧风险的登记会按签署页等唯一来源证据裁决归属，跨合同认领将被拦截。
    </div>
    <div v-else-if="meta.key === 'replacement' && scopeRiskId" class="scope-hint" data-testid="risk-scope-hint">
      正在核对风险 #{{ scopeRiskId }} 按确认归属承接的修正建议（按稳定风险 id 过滤，不按合同名重选证据）。
      <button class="link" type="button" @click="clearScope">清除核对条件</button>
    </div>

    <div class="stat-row">
      <article v-for="item in stats" :key="item.label" class="stat-card">
        <span class="stat-label">{{ item.label }}</span>
        <strong class="stat-value">{{ item.value }}</strong>
      </article>
    </div>

    <p class="status-legend">
      <span v-for="item in statusSummary" :key="item.status" class="legend-item">
        {{ item.status }}：{{ item.count }}
      </span>
    </p>

    <form class="filter-bar" @submit.prevent="reload">
      <label v-for="field in filterFields" :key="field" class="filter-item">
        <span>{{ field }}</span>
        <input v-model="filters[field]" :data-testid="`filter-${field}`" :placeholder="`按${field}检索`" />
      </label>
      <button class="btn" data-testid="query" type="submit">查询</button>
      <button class="btn ghost" data-testid="reset" type="button" @click="resetFilters">重置条件</button>
    </form>

    <div class="table-scroll"><table class="data-table">
      <thead>
        <tr>
          <th v-for="column in meta.fields" :key="column">{{ column }}</th>
          <th v-if="showAttributionColumn" class="attr-col">归属与证据</th>
          <th>当前状态</th>
          <th>可执行动作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="String(row.id)" :data-testid="`row-${row.id}`" :data-status="String(row.status)">
          <td v-for="column in meta.fields" :key="column">{{ row[column] ?? '—' }}</td>
          <td v-if="showAttributionColumn" class="attr-cell">
            <template v-if="meta.key === 'risk_entry'">
              <span class="badge" :class="attributionBadgeClass(row)" :data-testid="`attr-badge-${row.id}`">
                {{ attributionLabel(row) }}
              </span>
              <button class="link attr-link" :data-testid="`attribution-${row.id}`" type="button" @click="openAttribution(row)">
                归属证据
              </button>
              <button class="link attr-link" :data-testid="`goto-suggestion-${row.id}`" type="button" @click="gotoSuggestions(row)">
                查看建议
              </button>
            </template>
            <template v-else-if="meta.key === 'replacement'">
              <span class="badge" :class="row._contract_id ? 'badge-ok' : 'badge-warn'" :data-testid="`repl-attr-badge-${row.id}`">
                {{ row.合同编号 || row.归属合同 || '归属待承接' }}
              </span>
              <button class="link attr-link" :data-testid="`evidence-${row.id}`" type="button" @click="openEvidence(row)">
                原文证据
              </button>
            </template>
          </td>
          <td>{{ row.status }}</td>
          <td class="row-actions">
            <button
              v-if="meta.key === 'contract'"
              class="link"
              :data-testid="`risk-list-${row.id}`"
              type="button"
              @click="openContractRiskList(row)"
            >
              风险清单
            </button>
            <button
              v-for="action in meta.actions"
              :key="action"
              class="link"
              type="button"
              :data-testid="`action-${row.id}-${action}`"
              @click="runAction(action, row)"
            >
              {{ action }}
            </button>
          </td>
        </tr>
        <tr v-if="!rows.length">
          <td :colspan="meta.fields.length + 2 + (showAttributionColumn ? 1 : 0)" class="empty-state">
            暂无{{ meta.name }}数据，可先登记{{ meta.entity }}
          </td>
        </tr>
      </tbody>
    </table></div>

    <div v-if="showCreate" class="modal-backdrop" data-testid="create-modal">
      <form class="modal" @submit.prevent="submitCreate">
        <h3>登记{{ meta.entity }}</h3>
        <label v-for="field in meta.fields" :key="field" class="create-field">
          <span>{{ field }}</span>
          <input v-model="createValues[field]" :data-testid="`create-${field}`" :required="meta.fields.slice(0, 3).includes(field)" />
        </label>
        <div class="page-actions">
          <button class="btn" type="button" @click="showCreate = false">取消</button>
          <button class="btn primary" data-testid="submit-create" type="submit" :disabled="creating">
            {{ creating ? '提交中…' : '确认登记' }}
          </button>
        </div>
      </form>
    </div>

    <div v-if="modalOpen" class="modal-backdrop" data-testid="detail-modal" @click.self="closeModal">
      <div class="modal detail-modal">
        <h3>{{ modalTitle }}</h3>
        <p v-if="modalLoading" class="scope-hint">正在读取归属与证据…</p>
        <template v-else>
          <template v-if="modalKind === 'attribution' && attrDetail">
            <dl class="detail-grid">
              <dt>裁决结论</dt>
              <dd>
                <span class="badge" :class="attrDetail.decision.outcome === 'ambiguous' || attrDetail.decision.outcome === 'none' ? 'badge-warn' : 'badge-ok'">
                  {{ outcomeText(attrDetail.decision.outcome) }}
                </span>
                <span class="scope-meta">依据：{{ attrDetail.decision.proof }}</span>
              </dd>
              <dt>归属合同</dt>
              <dd>
                <template v-if="attrDetail.contract">
                  {{ attrDetail.contract['合同名称'] }}（编号 {{ attrDetail.contract['登记编号'] }}，id {{ attrDetail.contract.id }}）
                </template>
                <span v-else>—</span>
              </dd>
              <dt>裁决说明</dt>
              <dd>
                <ul class="reason-list">
                  <li v-for="(reason, idx) in attrDetail.decision.reasons" :key="idx">{{ reason }}</li>
                </ul>
              </dd>
              <dt>归属回执</dt>
              <dd>
                <span v-if="!attrDetail.receipts.length" class="badge badge-warn">尚未签发</span>
                <span v-for="rc in attrDetail.receipts" :key="rc.id" class="badge badge-ok receipt-badge">
                  {{ rc['回执编号'] }} → {{ rc['合同编号'] }}
                </span>
              </dd>
            </dl>

            <h4 class="detail-subtitle">扫描证据 / 签署页原文</h4>
            <div
              v-for="ev in attrDetail.evidence"
              :key="String(ev.id)"
              class="evidence-card"
              :data-testid="`evidence-card-${ev.id}`"
            >
              <div class="evidence-head">
                <strong>{{ ev['证据编号'] }}</strong>
                <span class="badge">{{ ev['证据类型'] }}</span>
                <span v-if="ev.unique_source" class="badge badge-unique">唯一来源指认</span>
                <span class="scope-meta">{{ ev['所属合同'] }}<template v-if="ev['合同编号']"> · {{ ev['合同编号'] }}</template><template v-if="ev['页码']"> · {{ ev['页码'] }}</template></span>
              </div>
              <p class="evidence-text">{{ ev['原文摘录'] }}</p>
              <p class="evidence-note">{{ ev['备注说明'] }}</p>
            </div>
            <p v-if="!attrDetail.evidence.length" class="scope-hint">暂无关联证据。</p>

            <h4 class="detail-subtitle">登记请求留痕</h4>
            <table class="mini-table">
              <thead>
                <tr><th>请求编号</th><th>合同上下文</th><th>办理人</th><th>结果</th><th>承接建议</th></tr>
              </thead>
              <tbody>
                <tr v-for="req in attrDetail.requests" :key="String(req.id)">
                  <td>{{ req['请求编号'] }}</td>
                  <td>{{ req['请求合同'] }}</td>
                  <td>{{ req['申请人'] }}</td>
                  <td><span class="badge" :class="requestBadgeClass(req)">{{ req['请求状态'] }}</span></td>
                  <td>{{ req._suggestion_code || '—' }}</td>
                </tr>
              </tbody>
            </table>
          </template>

          <template v-else-if="modalKind === 'evidence' && evDetail">
            <dl class="detail-grid">
              <dt>修正建议</dt>
              <dd>{{ evDetail.replacement['登记编号'] }}（{{ evDetail.replacement['风险说明'] }}）</dd>
              <dt>确认归属合同</dt>
              <dd>
                <template v-if="evDetail.contract">
                  {{ evDetail.contract['合同名称'] }}（编号 {{ evDetail.contract['登记编号'] }}，id {{ evDetail.contract.id }}）
                </template>
                <span v-else>{{ evDetail.replacement['归属合同'] || '—' }}</span>
              </dd>
              <dt>归属回执</dt>
              <dd>{{ evDetail.replacement._attribution_receipt_no || '—' }}</dd>
              <dt>修正方案</dt>
              <dd>{{ evDetail.replacement['修正方案'] }}</dd>
            </dl>
            <h4 class="detail-subtitle">锁定的扫描证据原文（采纳时按此链交接，不再按合同名重选）</h4>
            <div
              v-for="ev in evDetail.evidence"
              :key="String(ev.id)"
              class="evidence-card"
              :data-testid="`repl-evidence-card-${ev.id}`"
            >
              <div class="evidence-head">
                <strong>{{ ev['证据编号'] }}</strong>
                <span class="badge">{{ ev['证据类型'] }}</span>
                <span v-if="ev.unique_source" class="badge badge-unique">唯一来源指认</span>
                <span class="scope-meta">{{ ev['所属合同'] }} · {{ ev['合同编号'] || '无编号' }}</span>
              </div>
              <p class="evidence-text">{{ ev['原文摘录'] }}</p>
            </div>
            <p v-if="!evDetail.evidence.length" class="scope-hint">该建议未绑定证据 id（历史记录），原文以建议「原文摘录」为准。</p>
          </template>
        </template>
        <div class="page-actions modal-actions">
          <button class="btn primary" data-testid="close-detail" type="button" @click="closeModal">关闭核对</button>
        </div>
      </div>
    </div>

    <footer class="page-foot">
      <span>共 {{ total }} 条{{ meta.name }}记录</span>
      <span v-if="errorMessage" class="error-text">{{ errorMessage }}</span>
    </footer>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import {
  createEntry,
  downloadEntries,
  fetchEntry,
  getAttribution,
  getReplacementEvidence,
  listEntries,
  moduleMeta,
  runAction as applyAction,
} from '@/api/backend-service'
import type {
  AttributionDetail,
  EntryRow,
  ReplacementEvidenceDetail,
} from '@/data/types'

const props = defineProps<{ moduleKey: string }>()
const route = useRoute()
const router = useRouter()
const meta = moduleMeta(props.moduleKey)
const rows = ref<EntryRow[]>([])
const total = ref(0)
const errorMessage = ref('')
const noticeMessage = ref('')
const filters = ref<Record<string, string>>({})
const filterFields = meta.fields.slice(0, 3)
const showCreate = ref(false)
const creating = ref(false)
const createValues = ref<Record<string, string>>({})
const actorName = ref('法务人员')

const scopeContract = ref<EntryRow | null>(null)

const modalKind = ref<'attribution' | 'evidence' | null>(null)
const modalLoading = ref(false)
const attrDetail = ref<AttributionDetail | null>(null)
const evDetail = ref<ReplacementEvidenceDetail | null>(null)
const modalOpen = computed(() => modalKind.value !== null)
const modalTitle = computed(() =>
  modalKind.value === 'attribution' ? '风险归属与扫描证据核对' : '修正建议原文证据核对',
)
const showAttributionColumn = computed(
  () => meta.key === 'risk_entry' || meta.key === 'replacement',
)

const scopeContractId = computed(() => queryNumber('contractId'))
const scopeRiskId = computed(() => queryNumber('riskId'))
const formerNames = computed<string[]>(() => {
  const former = scopeContract.value?.['曾用名']
  return Array.isArray(former) ? former.map(String) : []
})

function queryNumber(key: string): number | null {
  const raw = route.query[key]
  const value = Array.isArray(raw) ? raw[0] : raw
  if (!value) return null
  const n = Number(value)
  return Number.isFinite(n) ? n : null
}

const stats = computed(() => [
  { label: meta.metrics[0], value: total.value },
  { label: meta.metrics[1], value: rows.value.filter((row) => row.status === meta.statuses[1]).length },
  {
    label: meta.metrics[2],
    value: rows.value.filter((row) => row.status === (meta.statuses.includes('已确认') ? '已确认' : meta.statuses[meta.statuses.length - 1])).length,
  },
])
const statusSummary = computed(() =>
  meta.statuses.map((status) => ({
    status,
    count: rows.value.filter((row) => String(row.status) === status).length,
  })),
)

function currentScope() {
  return { contractId: scopeContractId.value, riskId: scopeRiskId.value }
}

async function loadScopeContract() {
  if (scopeContractId.value) {
    try {
      scopeContract.value = await fetchEntry('contract', scopeContractId.value)
    } catch {
      scopeContract.value = null
    }
  } else {
    scopeContract.value = null
  }
}

function resetFilters() {
  filters.value = {}
  void reload()
}

function clearScope() {
  void router.replace({ path: route.path, query: {} })
}

function openContractRiskList(row: EntryRow) {
  void router.push({ path: '/risk_entry', query: { contractId: String(row.id) } })
}

function gotoSuggestions(row: EntryRow) {
  void router.push({ path: '/replacement', query: { riskId: String(row.id) } })
}

async function exportRows() {
  errorMessage.value = ''
  try {
    await downloadEntries(meta.key, filters.value, currentScope())
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '导出失败'
  }
}

function openCreate() {
  createValues.value = Object.fromEntries(meta.fields.map((field) => [field, '']))
  errorMessage.value = ''
  showCreate.value = true
}

async function submitCreate() {
  creating.value = true
  errorMessage.value = ''
  try {
    const result = await createEntry(meta.key, createValues.value)
    if (!result.ok) throw new Error(result.message)
    showCreate.value = false
    await reload()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '登记失败'
  } finally {
    creating.value = false
  }
}

async function runAction(action: string, row: EntryRow) {
  errorMessage.value = ''
  noticeMessage.value = ''
  try {
    const context: { contractId?: number; actor: string } = { actor: actorName.value || '法务人员' }
    const contextCid = scopeContractId.value ?? (row._contract_id ? Number(row._contract_id) : null)
    if (contextCid && Number.isFinite(contextCid)) context.contractId = contextCid
    const result = await applyAction(meta.key, Number(row.id), action, context)
    if (!result.ok) throw new Error(result.message)
    noticeMessage.value = result.message || '操作已完成'
    await reload()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '操作失败'
  }
}

function attributionLabel(row: EntryRow): string {
  const attr = row._attribution
  if (attr && attr.status === '已签发') return `已归属 ${attr.contract_code || attr.contract_id}`
  if (row._contract_id) return `已关联 ${row.合同编号 || row._contract_id}`
  if (row.status === '待核' || row._scope_role === '待核候选') return '归属待核'
  return '未归属'
}

function attributionBadgeClass(row: EntryRow): string {
  const attr = row._attribution
  if (attr && attr.status === '已签发') return 'badge-ok'
  if (row._contract_id) return 'badge-ok'
  return 'badge-warn'
}

function requestBadgeClass(req: EntryRow): string {
  if (req._phase === 'won' || req['请求状态'] === '已取得建议') return 'badge-ok'
  if (req._phase === 'rejected_conflict' || req['请求状态'] === '已拦截') return 'badge-danger'
  return 'badge-warn'
}

function outcomeText(outcome: string): string {
  const map: Record<string, string> = {
    settled: '已签发回执（归属锁定）',
    unique: '唯一证据指向一份合同',
    ambiguous: '无法唯一归属（保留待核）',
    none: '无归属线索（保留待核）',
  }
  return map[outcome] || outcome
}

async function openAttribution(row: EntryRow) {
  modalKind.value = 'attribution'
  modalLoading.value = true
  attrDetail.value = null
  try {
    attrDetail.value = await getAttribution(Number(row.id))
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '归属信息读取失败'
    modalKind.value = null
  } finally {
    modalLoading.value = false
  }
}

async function openEvidence(row: EntryRow) {
  modalKind.value = 'evidence'
  modalLoading.value = true
  evDetail.value = null
  try {
    evDetail.value = await getReplacementEvidence(Number(row.id))
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '证据信息读取失败'
    modalKind.value = null
  } finally {
    modalLoading.value = false
  }
}

function closeModal() {
  modalKind.value = null
  attrDetail.value = null
  evDetail.value = null
}

let requestNumber = 0
async function reload() {
  const current = ++requestNumber
  errorMessage.value = ''
  try {
    const payload = await listEntries(meta.key, filters.value, currentScope())
    if (current !== requestNumber) return
    rows.value = payload.items
    total.value = payload.total
  } catch (error) {
    if (current === requestNumber) errorMessage.value = error instanceof Error ? error.message : '业务列表读取失败'
  }
}

watch(
  () => route.query,
  async () => {
    await loadScopeContract()
    await reload()
  },
)

onMounted(async () => {
  await loadScopeContract()
  await reload()
})
</script>
