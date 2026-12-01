/** 工作台的记录、分页结果与操作回执。 */

export type EntryRow = {
  id: number
  status: string
  pending: boolean
  abnormal: boolean
  [field: string]: any
}

export type ModuleMeta = {
  key: string
  name: string
  entity: string
  desc: string
  fields: string[]
  statuses: string[]
  actions: string[]
  actionTargets: Record<string, string>
  hold?: { action: string; source: string; match_field: string; source_status: string; message: string } | null
  metrics: string[]
}

export type PageResult = {
  items: EntryRow[]
  total: number
  page: number
  size: number
}

export type ActionResult = {
  ok: boolean
  message: string
  entry?: EntryRow | null
}

export type OverviewResult = {
  cards: { label: string; value: number }[]
  modules: { name: string; created: number; pending: number; abnormal: number }[]
}

export type ActionContext = {
  contractId?: number | null
  actor?: string
}

export type AttributionDetail = {
  risk: EntryRow
  contract: EntryRow | null
  decision: {
    outcome: string
    contract_id: number | null
    contract: EntryRow | null
    proof: string
    reasons: string[]
    evidence: EntryRow[]
  }
  evidence: EntryRow[]
  receipts: EntryRow[]
  requests: EntryRow[]
  suggestions: EntryRow[]
}

export type ReplacementEvidenceDetail = {
  replacement: EntryRow
  evidence: EntryRow[]
  risk: EntryRow | null
  contract: EntryRow | null
}

export type ContractRiskList = {
  contract: EntryRow
  items: EntryRow[]
  total: number
  page: number
  size: number
}
