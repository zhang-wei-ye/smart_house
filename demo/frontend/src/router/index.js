import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useGreenhouseStore } from '../stores/greenhouse'

const routes = [
  { path: '/auth', name: 'Auth', component: () => import('../views/Auth.vue') },
  { path: '/', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
  { path: '/history', name: 'History', component: () => import('../views/History.vue') },
  { path: '/devices', name: 'Devices', component: () => import('../views/Devices.vue') },
  { path: '/threshold', name: 'Threshold', component: () => import('../views/Threshold.vue') },
  { path: '/disease', name: 'Disease', component: () => import('../views/Disease.vue') },
  { path: '/alerts', name: 'Alerts', component: () => import('../views/Alerts.vue') },
  { path: '/export', name: 'Export', component: () => import('../views/Export.vue') }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to) => {
  const authStore = useAuthStore()
  const greenhouseStore = useGreenhouseStore()

  if (authStore.user?.greenhouse_id) {
    greenhouseStore.setGreenhouseId(authStore.user.greenhouse_id)
  }

  if (!authStore.isLoggedIn && to.path !== '/auth') {
    return '/auth'
  }
  if (authStore.isLoggedIn && to.path === '/auth') {
    return '/'
  }
  return true
})

export default router
