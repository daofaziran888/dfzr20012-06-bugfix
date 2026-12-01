/** 工作台的记录、分页结果与操作回执。 */

import { request } from './client'
import { moduleMeta } from '@/data/modules'
import type {
  ActionContext,
  ActionResult,
  AttributionDetail,
  ContractRiskList,
  EntryRow,
  OverviewResult,
  PageResult,
  ReplacementEvidenceDetail,
} from '@/data/types'

export { moduleMeta }

export type ListScope = {
  contractId?: number | null
  riskId?: number | null
}

export async function listEntries(
  key: string,
  filters: Record<string, string> = {},
  scope: ListScope = {},
): Promise<PageResult> {
  const query = new URLSearchParams(filters)
  query.set('size', '200')
  if (scope.contractId) query.set('contract_id', String(scope.contractId))
  if (scope.riskId) query.set('risk_id', String(scope.riskId))
  const items: EntryRow[] = []
  for (let page = 1; ; page++) {
    query.set('page', String(page))
    const response = await request(`/api/${key}?${query}`)
    if (!response.ok) throw new Error('业务数据读取失败')
    const result: PageResult = await response.json()
    items.push(...result.items)
    if (!result.items.length || items.length >= result.total) {
      return { ...result, items, total: items.length }
    }
  }
}

export async function fetchEntry(key: string, id: number | string): Promise<EntryRow> {
  const response = await request(`/api/${key}/${id}`)
  if (!response.ok) throw new Error('记录读取失败')
  return (await response.json()) as EntryRow
}

export async function createEntry(
  key: string,
  values: Record<string, string>,
): Promise<ActionResult> {
  const response = await request(`/api/${key}`, {
    method: 'POST',
    body: JSON.stringify({ values }),
  })
  return await response.json()
}

export async function runAction(
  key: string,
  id: number,
  action: string,
  context: ActionContext = {},
): Promise<ActionResult> {
  const body: Record<string, unknown> = { action }
  if (context.contractId) body.contract_id = context.contractId
  if (context.actor) body.actor = context.actor
  const response = await request(`/api/${key}/${id}/actions`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
  return await response.json()
}

export async function recoverRisk(
  riskId: number,
  context: ActionContext = {},
): Promise<ActionResult> {
  const body: Record<string, unknown> = {}
  if (context.contractId) body.contract_id = context.contractId
  if (context.actor) body.actor = context.actor
  const response = await request(`/api/risk_entry/${riskId}/recover`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
  return await response.json()
}

export async function getAttribution(riskId: number): Promise<AttributionDetail> {
  const response = await request(`/api/risk_entry/${riskId}/attribution`)
  if (!response.ok) throw new Error('归属核验信息读取失败')
  return (await response.json()) as AttributionDetail
}

export async function getReplacementEvidence(replId: number): Promise<ReplacementEvidenceDetail> {
  const response = await request(`/api/replacement/${replId}/evidence`)
  if (!response.ok) throw new Error('建议证据读取失败')
  return (await response.json()) as ReplacementEvidenceDetail
}

export async function getContractRiskList(contractId: number): Promise<ContractRiskList> {
  const response = await request(`/api/contract/${contractId}/risks`)
  if (!response.ok) throw new Error('合同风险清单读取失败')
  return (await response.json()) as ContractRiskList
}

export async function downloadEntries(
  key: string,
  filters: Record<string, string> = {},
  scope: ListScope = {},
): Promise<void> {
  const query = new URLSearchParams(filters)
  if (scope.contractId) query.set('contract_id', String(scope.contractId))
  if (scope.riskId) query.set('risk_id', String(scope.riskId))
  const queryString = query.toString()
  const response = await request(`/api/${key}/export${queryString ? `?${queryString}` : ''}`)
  if (!response.ok) throw new Error('业务数据导出失败')
  const url = URL.createObjectURL(await response.blob())
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = `${key}.csv`
  document.body.appendChild(anchor)
  anchor.click()
  document.body.removeChild(anchor)
  URL.revokeObjectURL(url)
}

export async function loadOverview(): Promise<OverviewResult> {
  const response = await request('/api/overview')
  if (!response.ok) throw new Error('运营概览读取失败')
  return await response.json()
}
