<template>
  <router-view v-if="$route.path === '/auth'" />

  <el-container v-else class="app-container">
    <el-aside width="220px">
      <div class="logo">🌱 智慧大棚</div>
      <div v-if="isSuperAdmin" class="greenhouse-switcher">
        <div class="switcher-label">选择大棚</div>
        <el-select
          v-model="selectedGreenhouse"
          placeholder="请选择大棚"
          size="small"
          style="width: 100%"
          @change="handleGreenhouseChange"
        >
          <el-option
            v-for="gh in greenhouseOptions"
            :key="gh.id"
            :label="gh.name"
            :value="gh.id"
          />
        </el-select>
      </div>
      <el-menu :default-active="$route.path" router>
        <el-menu-item index="/"><el-icon><Monitor /></el-icon>实时监控</el-menu-item>
        <el-menu-item index="/history"><el-icon><DataLine /></el-icon>历史数据</el-menu-item>
        <el-menu-item index="/devices"><el-icon><Setting /></el-icon>设备控制</el-menu-item>
        <el-menu-item index="/threshold"><el-icon><Operation /></el-icon>阈值配置</el-menu-item>
        <el-menu-item index="/disease"><el-icon><Camera /></el-icon>病害检测</el-menu-item>
        <el-menu-item index="/alerts"><el-icon><Bell /></el-icon>告警中心</el-menu-item>
        <el-menu-item index="/export"><el-icon><Download /></el-icon>数据导出</el-menu-item>
      </el-menu>
      <div class="user-panel">
        <div class="user-name">{{ authStore.user?.username }}</div>
        <el-button size="small" type="danger" plain @click="handleLogout">退出登录</el-button>
      </div>
    </el-aside>
    <el-main><router-view /></el-main>
  </el-container>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { Monitor, DataLine, Setting, Operation, Camera, Bell, Download } from '@element-plus/icons-vue'
import { useAuthStore } from './stores/auth'
import { useGreenhouseStore } from './stores/greenhouse'
import { authApi } from './api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const greenhouseStore = useGreenhouseStore()
const greenhouseOptions = ref([])

const isSuperAdmin = computed(() => authStore.user?.role === 'super_admin')
const selectedGreenhouse = computed({
  get: () => greenhouseStore.greenhouseId,
  set: (val) => greenhouseStore.setGreenhouseId(val)
})

const loadGreenhousesForSuperAdmin = async () => {
  if (!isSuperAdmin.value) return
  try {
    const { data } = await authApi.getGreenhouses()
    greenhouseOptions.value = data.data || []
    if (!greenhouseStore.greenhouseId && greenhouseOptions.value.length > 0) {
      greenhouseStore.setGreenhouseId(greenhouseOptions.value[0].id)
    }
  } catch (error) {
    greenhouseOptions.value = []
  }
}

const handleGreenhouseChange = async (id) => {
  greenhouseStore.setGreenhouseId(id)
  try {
    await authApi.setActiveGreenhouse(id)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '切换大棚失败')
  }
}

watch(
  () => authStore.user,
  (user) => {
    if (!user) return
    if (user.role === 'super_admin') {
      loadGreenhousesForSuperAdmin()
      return
    }
    greenhouseOptions.value = []
    greenhouseStore.setGreenhouseId(user.greenhouse_id)
    authApi.setActiveGreenhouse(user.greenhouse_id).catch(() => {})
  },
  { immediate: true }
)

onMounted(() => {
  if (isSuperAdmin.value) {
    loadGreenhousesForSuperAdmin()
  }
})

const handleLogout = () => {
  authStore.logout()
  greenhouseStore.setGreenhouseId('')
  router.push('/auth')
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
.app-container { height: 100vh; }
.logo { padding: 20px; font-size: 18px; font-weight: bold; text-align: center; border-bottom: 1px solid #eee; }
.el-aside { background: #fff; border-right: 1px solid #eee; }
.el-main { background: #f5f7fa; padding: 20px; }
.greenhouse-switcher {
  padding: 12px 16px;
  border-bottom: 1px solid #eee;
}
.switcher-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
}
.user-panel {
  padding: 16px;
  border-top: 1px solid #eee;
  margin-top: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.user-name {
  color: #606266;
  font-size: 13px;
  word-break: break-all;
}
.el-aside {
  display: flex;
  flex-direction: column;
}
</style>
