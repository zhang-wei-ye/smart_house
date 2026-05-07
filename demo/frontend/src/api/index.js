import axios from 'axios'

const api = axios.create({ baseURL: '/api/v1', timeout: 30000 })

api.interceptors.request.use((config) => {
  try {
    const auth = window.__SMART_AUTH__ || {}
    const greenhouseId = window.__SMART_GREENHOUSE_ID__ || ''
    if (auth?.token) {
      config.headers['X-Auth-Token'] = auth.token
    }
    if (greenhouseId) {
      config.headers['X-Selected-Greenhouse-Id'] = greenhouseId
    }
  } catch (error) {
    // ignore runtime auth header errors
  }
  return config
})

export const greenhouseApi = {
  getCurrentEnvironment: (id) => api.get(`/greenhouse/${id}/environment/current`),
  getHistoryData: (id, params) => api.get(`/greenhouse/${id}/environment/history`, { params }),
  getDevicesStatus: (id) => api.get(`/greenhouse/${id}/devices/status`),
  controlDevice: (id, data) => api.post(`/greenhouse/${id}/devices/control`, data),
  getControlLogs: (id) => api.get(`/greenhouse/${id}/devices/logs`),
  getStatistics: (id, params) => api.get(`/greenhouse/${id}/statistics`, { params }),
  exportData: (id, params) => api.get(`/greenhouse/${id}/export`, { params, responseType: 'blob' }),
  detectDisease: (id, data) => api.post(`/greenhouse/${id}/disease/detect`, data),
  uploadAndDetect: (id, formData) => api.post(`/greenhouse/${id}/disease/upload`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  getDiseaseHistory: (id, params) => api.get(`/greenhouse/${id}/disease/history`, { params }),
  getModelInfo: () => api.get('/disease/model/info'),
  getAlerts: (id, params) => api.get(`/greenhouse/${id}/alerts`, { params }),
  markAlertRead: (alertId) => api.put(`/alerts/${alertId}/read`),
  getUnreadCount: (id) => api.get(`/greenhouse/${id}/alerts/unread-count`)
}

export const thresholdApi = {
  getCrops: () => api.get('/threshold/crops'),
  getConfig: (crop, stage) => api.get(`/threshold/${crop}/${stage}`, { params: { _t: Date.now() } }),
  updateConfig: (crop, stage, data) => api.put(`/threshold/${crop}/${stage}`, data),
  getCurrentConfig: (id) => api.get(`/greenhouse/${id}/threshold/current`, { params: { _t: Date.now() } }),
  getGreenhouseStageConfig: (id, stage) => api.get(`/greenhouse/${id}/threshold/${stage}`, { params: { _t: Date.now() } }),
  updateGreenhouseStageConfig: (id, stage, data) => api.put(`/greenhouse/${id}/threshold/${stage}`, data)
}

export const authApi = {
  getGreenhouses: () => api.get('/auth/greenhouses'),
  createGreenhouse: (data) => api.post('/auth/greenhouses', data),
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  setActiveGreenhouse: (greenhouse_id) => api.post('/auth/active-greenhouse', { greenhouse_id })
}

export default api
