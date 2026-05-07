import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref('')
  const user = ref(null)

  const isLoggedIn = computed(() => Boolean(token.value))

  const loadFromStorage = () => {
    // 登录态不持久化，每次启动需重新登录
    token.value = ''
    user.value = null
    window.__SMART_AUTH__ = { token: '', user: null }
  }

  const setAuth = (payload) => {
    token.value = payload.token
    user.value = payload.user
    window.__SMART_AUTH__ = payload
  }

  const logout = () => {
    token.value = ''
    user.value = null
    window.__SMART_AUTH__ = { token: '', user: null }
  }

  return { token, user, isLoggedIn, loadFromStorage, setAuth, logout }
})
