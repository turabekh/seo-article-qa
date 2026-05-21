const KEY = 'article-desk:recent-docs'
const MAX = 5

export function loadRecent () {
  try {
    const raw = localStorage.getItem(KEY)
    return raw ? JSON.parse(raw) : []
  } catch {
    return []
  }
}

export function pushRecent (docId, clientDomain) {
  if (!docId) return loadRecent()
  const entry = { docId, clientDomain: clientDomain || '', usedAt: Date.now() }
  const existing = loadRecent().filter((e) => e.docId !== docId)
  const next = [entry, ...existing].slice(0, MAX)
  try {
    localStorage.setItem(KEY, JSON.stringify(next))
  } catch { /* quota / private mode */ }
  return next
}

export function removeRecent (docId) {
  const next = loadRecent().filter((e) => e.docId !== docId)
  try {
    localStorage.setItem(KEY, JSON.stringify(next))
  } catch { /* noop */ }
  return next
}

export function clearRecent () {
  try { localStorage.removeItem(KEY) } catch { /* noop */ }
  return []
}