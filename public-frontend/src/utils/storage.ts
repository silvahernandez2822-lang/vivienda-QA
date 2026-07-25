/** Thin, defensive localStorage wrapper. The public site never writes to
 * the database directly — this only ever persists client-side UI/session
 * state (the current conversation id + a local copy of the message
 * transcript so it survives a page refresh), never business data. */

export function readJSON<T>(key: string): T | null {
  try {
    const raw = localStorage.getItem(key)
    if (!raw) return null
    return JSON.parse(raw) as T
  } catch {
    return null
  }
}

export function writeJSON<T>(key: string, value: T): void {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch {
    // Storage full / disabled (private browsing) — fail silently, the
    // conversation simply won't survive a refresh, which is an acceptable
    // degradation for a demo storefront.
  }
}

export function removeKey(key: string): void {
  try {
    localStorage.removeItem(key)
  } catch {
    // ignore
  }
}
