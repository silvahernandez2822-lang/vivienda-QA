import { api } from '@/api/client'
import type { PublicProjectDetail, PublicProjectListItem } from '@/types/domain'

/** Never hardcoded on the frontend — this is the exact same `Project` table
 * the advisor CRM uses, filtered server-side to what's safe/relevant to
 * show publicly (see `apps.storefront.api.views.PublicProjectListView`). */
export async function fetchProjects(): Promise<PublicProjectListItem[]> {
  const { data } = await api.get<PublicProjectListItem[]>('public/projects/')
  return data
}

export async function fetchProjectBySlug(slug: string): Promise<PublicProjectDetail> {
  const { data } = await api.get<PublicProjectDetail>(`public/projects/${slug}/`)
  return data
}
