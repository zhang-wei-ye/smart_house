const BASE_URL = 'http://127.0.0.1:8001/api/v1'
const DEFAULT_GREENHOUSE_ID = 'GH001'

// v2 后缀：升级版本以丢弃旧版本（自动登录写死账号时期）残留的本地缓存。
const GREENHOUSE_ID_STORAGE_KEY = 'smart_greenhouse_id_v2'
const TOKEN_STORAGE_KEY = 'smart_greenhouse_token_v2'
const USER_STORAGE_KEY = 'smart_greenhouse_user_v2'
const LOGIN_PAGE_PATH = '/pages/login/login'

// 启动时清理旧版 v1 的本地缓存（强制需要使用新登录页登录一次）。
;(function purgeLegacyStorage() {
  try {
    const legacyKeys = ['smart_greenhouse_token', 'smart_greenhouse_user', 'smart_greenhouse_id']
    legacyKeys.forEach((key) => {
      const exists = uni.getStorageSync(key)
      if (exists !== '' && exists !== undefined && exists !== null) {
        uni.removeStorageSync(key)
      }
    })
  } catch (_) {}
})()

const toQueryString = (params) => {
  return Object.keys(params)
    .filter(key => params[key] !== undefined && params[key] !== null)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')
}

const getStoredToken = () => uni.getStorageSync(TOKEN_STORAGE_KEY) || ''
const getStoredGreenhouseId = () => uni.getStorageSync(GREENHOUSE_ID_STORAGE_KEY) || DEFAULT_GREENHOUSE_ID
const getStoredUser = () => {
  try {
    const raw = uni.getStorageSync(USER_STORAGE_KEY)
    if (!raw) return null
    return typeof raw === 'string' ? JSON.parse(raw) : raw
  } catch (_) {
    return null
  }
}

const setStoredToken = (token) => {
  uni.setStorageSync(TOKEN_STORAGE_KEY, token || '')
}

const setStoredGreenhouseId = (greenhouseId) => {
  uni.setStorageSync(GREENHOUSE_ID_STORAGE_KEY, greenhouseId || DEFAULT_GREENHOUSE_ID)
}

const setStoredUser = (user) => {
  if (!user) {
    uni.removeStorageSync(USER_STORAGE_KEY)
    return
  }
  try {
    uni.setStorageSync(USER_STORAGE_KEY, JSON.stringify(user))
  } catch (_) {
    uni.setStorageSync(USER_STORAGE_KEY, '')
  }
}

const isLoggedIn = () => Boolean(getStoredToken())

let redirectingToLogin = false
const redirectToLogin = () => {
  if (redirectingToLogin) return
  redirectingToLogin = true
  try {
    uni.reLaunch({
      url: LOGIN_PAGE_PATH,
      complete: () => {
        setTimeout(() => { redirectingToLogin = false }, 500)
      }
    })
  } catch (_) {
    redirectingToLogin = false
  }
}

const rawRequest = (url, method = 'GET', data = {}, headers = {}) => {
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
        reject({
          statusCode: 0,
          detail: errMsg.includes('timeout') ? '请求超时，请稍后重试' : '网络连接失败',
          errMsg
        })
      }
    })
  })
}

// 用户使用账号密码登录。成功后保存 token、用户信息、活跃大棚 ID。
const loginWithCredentials = async (username, password) => {
  const loginRes = await rawRequest('/auth/login', 'POST', { username, password })
  const token = loginRes?.token || ''
  if (!token) {
    throw { statusCode: 0, detail: '登录失败：未获取到 token' }
  }
  const user = loginRes?.user || null
  const activeGreenhouseId =
    user?.active_greenhouse_id ||
    user?.greenhouse_id ||
    DEFAULT_GREENHOUSE_ID

  setStoredToken(token)
  setStoredUser(user)
  setStoredGreenhouseId(activeGreenhouseId)

  // 同步告知后端当前活跃大棚，确保后续请求和 web 端一致。
  if (activeGreenhouseId) {
    try {
      await rawRequest('/auth/active-greenhouse', 'POST',
        { greenhouse_id: activeGreenhouseId },
        { 'X-Auth-Token': token }
      )
    } catch (_) {
      // 切换失败时仍保留登录态，由用户在页面层处理。
    }
  }

  return { token, user, greenhouseId: activeGreenhouseId }
}

// 退出登录：清空本地缓存并跳转登录页。
const logout = ({ redirect = true } = {}) => {
  setStoredToken('')
  setStoredUser(null)
  setStoredGreenhouseId('')
  if (redirect) redirectToLogin()
}

const request = async (url, method = 'GET', data = {}) => {
  const token = getStoredToken()
  if (!token) {
    redirectToLogin()
    throw { statusCode: 401, detail: '未登录' }
  }
  try {
    const greenhouseId = getStoredGreenhouseId()
    return await rawRequest(url, method, data, {
      'X-Auth-Token': token,
      'X-Selected-Greenhouse-Id': greenhouseId
    })
  } catch (error) {
    if (error?.statusCode === 401) {
      // 登录态失效，清空缓存并回到登录页。
      setStoredToken('')
      setStoredUser(null)
      redirectToLogin()
    }
    throw error
  }
}

export const auth = {
  login: loginWithCredentials,
  logout,
  isLoggedIn,
  getStoredUser,
  getStoredToken,
  getStoredGreenhouseId,
  redirectToLogin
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
