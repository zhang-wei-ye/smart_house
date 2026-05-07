import { defineStore } from 'pinia'
import { ref } from 'vue'
import { greenhouseApi } from '../api'

export const useGreenhouseStore = defineStore('greenhouse', () => {
  const greenhouseId = ref('')
  const currentData = ref(null)
  const loading = ref(false)

  const setGreenhouseId = (id) => {
    if (id === undefined || id === null) return
    greenhouseId.value = id
    window.__SMART_GREENHOUSE_ID__ = id
  }

  const loadFromStorage = () => {
    greenhouseId.value = ''
    window.__SMART_GREENHOUSE_ID__ = ''
  }

  const fetchCurrentData = async () => {
    if (!greenhouseId.value) return
    loading.value = true
    try {
      const { data } = await greenhouseApi.getCurrentEnvironment(greenhouseId.value)
      currentData.value = data.data
    } catch (e) { console.error(e) }
    finally { loading.value = false }
  }

  return { greenhouseId, currentData, loading, fetchCurrentData, setGreenhouseId, loadFromStorage }
})
