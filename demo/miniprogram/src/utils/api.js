const BASE_URL = 'http://127.0.0.1:8001/api/v1'
const DEFAULT_GREENHOUSE_ID = 'GH001'
const GREENHOUSE_ID_STORAGE_KEY = 'smart_greenhouse_id'
const TOKEN_STORAGE_KEY = 'smart_greenhouse_token'
const LOGIN_PAYLOAD = {
  username: '15822269520',
  password: 'dameng888'
}
let bootstrapTokenPromise = null
const DEBUG_ENDPOINT = 'http://127.0.0.1:7280/ingest/8c3142ac-bef7-4a34-98ca-44383237a715'
const DEBUG_SESSION_ID = '12aada'

const debugLog = (hypothesisId, location, message, data = {}, runId = 'initial') => {
  // #region agent log
  try {
    const sender = (typeof wx !== 'undefined' && wx.request) ? wx.request : (typeof uni !== 'undefined' ? uni.request : null)
    if (!sender) return
    sender({
      url: DEBUG_ENDPOINT,
      method: 'POST',
      timeout: 5000,
      header: { 'Content-Type': 'application/json', 'X-Debug-Session-Id': DEBUG_SESSION_ID },
      data: { sessionId: DEBUG_SESSION_ID, runId, hypothesisId, location, message, data, timestamp: Date.now() },
      success: () => {},
      fail: () => {}
    })
  } catch (_) {}
  // #endregion
}

// 将对象转换为查询字符串
const toQueryString = (params) => {
  return Object.keys(params)
    .filter(key => params[key] !== undefined && params[key] !== null)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')
}

const getStoredToken = () => uni.getStorageSync(TOKEN_STORAGE_KEY) || ''
const getStoredGreenhouseId = () => uni.getStorageSync(GREENHOUSE_ID_STORAGE_KEY) || DEFAULT_GREENHOUSE_ID

const setStoredToken = (token) => {
  uni.setStorageSync(TOKEN_STORAGE_KEY, token || '')
}

const setStoredGreenhouseId = (greenhouseId) => {
  uni.setStorageSync(GREENHOUSE_ID_STORAGE_KEY, greenhouseId || DEFAULT_GREENHOUSE_ID)
}

const rawRequest = (url, method = 'GET', data = {}, headers = {}) => {
  const startedAt = Date.now()
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + url,
      method,
      data,
      timeout: 60000,
      header: {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        Pragma: 'no-cache',
        Expires: '0',
        ...headers
      },
      success: (res) => {
        // #region agent log
        debugLog('H9', 'src/utils/api.js:rawRequest.success', 'rawRequest done', {
          url, statusCode: res.statusCode, durationMs: Date.now() - startedAt
        })
        // #endregion
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
          return
        }
        reject({
          statusCode: res.statusCode,
          detail: res.data?.detail || '请求失败',
          data: res.data
        })
      },
      fail: (error) => {
        const errMsg = error?.errMsg || ''
        // #region agent log
        debugLog('H6', 'src/utils/api.js:rawRequest.fail', 'rawRequest fail (any url)', {
          url, durationMs: Date.now() - startedAt, errMsg
        })
        // #endregion
        reject({
          statusCode: 0,
          detail: errMsg.includes('timeout') ? '请求超时，请稍后重试' : '网络连接失败',
          errMsg
        })
      }
    })
  })
}

const loginAndGetToken = async () => {
  // #region agent log
  debugLog('H2', 'src/utils/api.js:loginAndGetToken.start', 'login start', {
    hasCachedToken: !!getStoredToken()
  })
  // #endregion
  const loginRes = await rawRequest('/auth/login', 'POST', LOGIN_PAYLOAD)
  const token = loginRes?.token || ''
  if (!token) {
    throw new Error('小程序自动登录失败：未获取到 token')
  }
  const loginGreenhouseId =
    loginRes?.user?.active_greenhouse_id ||
    loginRes?.user?.greenhouse_id ||
    getStoredGreenhouseId()
  setStoredToken(token)
  setStoredGreenhouseId(loginGreenhouseId)
  return token
}

const ensureToken = async () => {
  // 小程序冷启动时强制刷新一次 token，避免先用过期 token 触发 401 噪声日志。
  if (!bootstrapTokenPromise) {
    bootstrapTokenPromise = loginAndGetToken().catch((err) => {
      bootstrapTokenPromise = null
      throw err
    })
  }
  await bootstrapTokenPromise
  const current = getStoredToken()
  if (current) return current
  return loginAndGetToken()
}

const request = async (url, method = 'GET', data = {}, retry = true) => {
  try {
    const token = await ensureToken()
    const greenhouseId = getStoredGreenhouseId()
    return await rawRequest(url, method, data, {
      'X-Auth-Token': token,
      'X-Selected-Greenhouse-Id': greenhouseId
    })
  } catch (error) {
    if (retry && error?.statusCode === 401) {
      setStoredToken('')
      const token = await loginAndGetToken()
      const greenhouseId = getStoredGreenhouseId()
      return rawRequest(url, method, data, {
        'X-Auth-Token': token,
        'X-Selected-Greenhouse-Id': greenhouseId
      })
    }
    throw error
  }
}

export const api = {
  getCurrentEnvironment: () => request(`/greenhouse/${getStoredGreenhouseId()}/environment/current?_t=${Date.now()}`),
  getHistoryData: (params) => request(`/greenhouse/${getStoredGreenhouseId()}/environment/history?${toQueryString(params)}`),
  getDevicesStatus: () => request(`/greenhouse/${getStoredGreenhouseId()}/devices/status`),
  controlDevice: (data) => request(`/greenhouse/${getStoredGreenhouseId()}/devices/control`, 'POST', data),
  getCurrentThreshold: () => request(`/greenhouse/${getStoredGreenhouseId()}/threshold/current`),
  getAlerts: (params = {}) => request(
    `/greenhouse/${getStoredGreenhouseId()}/alerts?${toQueryString({
      limit: 200,
      include_read: true,
      _t: Date.now(),
      ...params
    })}`
  ),
  markAlertRead: (id) => request(`/alerts/${id}/read`, 'PUT'),
  getUnreadCount: () => request(`/greenhouse/${getStoredGreenhouseId()}/alerts/unread-count`)
}

export default api
