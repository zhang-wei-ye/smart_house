/**
 * 格式化时间为 YYYY-MM-DD HH:mm:ss
 */
function extractDateTimeParts(dateStr) {
  if (!dateStr) return null
  const raw = String(dateStr).trim()
  const normalized = raw.replace('T', ' ')
  const match = normalized.match(
    /^(\d{4})-(\d{2})-(\d{2})(?:\s+(\d{2}):(\d{2})(?::(\d{2}))?)?/
  )
  if (!match) return null
  return {
    year: match[1],
    month: match[2],
    day: match[3],
    hours: match[4] || '00',
    minutes: match[5] || '00',
    seconds: match[6] || '00'
  }
}

export function formatDateTime(dateStr) {
  if (!dateStr) return '--'
  const parts = extractDateTimeParts(dateStr)
  if (parts) {
    return `${parts.year}-${parts.month}-${parts.day} ${parts.hours}:${parts.minutes}:${parts.seconds}`
  }

  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return '--'
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(
    date.getDate()
  ).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(
    date.getMinutes()
  ).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
}

/**
 * 格式化时间为 YYYY-MM-DD
 */
export function formatDate(dateStr) {
  if (!dateStr) return '--'
  const parts = extractDateTimeParts(dateStr)
  if (parts) {
    return `${parts.year}-${parts.month}-${parts.day}`
  }

  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return '--'
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  
  return `${year}-${month}-${day}`
}

/**
 * 格式化时间为 HH:mm:ss
 */
export function formatTime(dateStr) {
  if (!dateStr) return '--'
  const parts = extractDateTimeParts(dateStr)
  if (parts) {
    return `${parts.hours}:${parts.minutes}:${parts.seconds}`
  }

  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return '--'
  
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return `${hours}:${minutes}:${seconds}`
}
