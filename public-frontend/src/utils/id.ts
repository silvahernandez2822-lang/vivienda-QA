export function genId(): string {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) {
    return crypto.randomUUID()
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`
}

/** Resolves after at least `ms` milliseconds, no matter how fast `promise`
 * settles — used so the AI's replies never feel instantaneous/robotic. */
export async function withMinDelay<T>(promise: Promise<T>, ms: number): Promise<T> {
  const start = Date.now()
  const result = await promise
  const elapsed = Date.now() - start
  if (elapsed < ms) {
    await new Promise((resolve) => setTimeout(resolve, ms - elapsed))
  }
  return result
}
