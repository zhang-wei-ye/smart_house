<template>
  <div class="dashboard">
    <!-- 顶部状态栏 -->
    <el-card class="header-card" shadow="never">
      <div class="header-content">
        <div class="header-left">
          <span class="greenhouse-icon">🏡</span>
          <span class="greenhouse-name">智慧大棚监控中心</span>
          <el-tag :type="isOnline ? 'success' : 'danger'" size="small">
            {{ isOnline ? '在线' : '离线' }}
          </el-tag>
        </div>
        <div class="header-right">
          <span class="update-time">🕐 {{ lastUpdate }}</span>
          <el-button type="primary" size="small" @click="refresh" :loading="loading" circle>
            <span>🔄</span>
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 环境数据卡片 -->
    <el-row :gutter="16" class="env-cards">
      <el-col :xs="24" :sm="12" :md="8" :lg="8" v-for="item in envCards" :key="item.key">
        <el-card shadow="hover" class="env-card" :class="{ warning: isWarning(item) }">
          <div class="card-content">
            <div class="card-icon" :style="{ background: `linear-gradient(135deg, ${item.color}, ${item.colorEnd})` }">
              <span class="emoji">{{ item.emoji }}</span>
            </div>
            <div class="card-info">
              <div class="card-label">{{ item.label }}</div>
              <div class="card-value">
                {{ getValue(item.key) }}
                <span class="unit">{{ item.unit }}</span>
              </div>
              <div class="card-range">
                <span class="range-icon">📊</span>
                正常范围: {{ item.min }} - {{ item.max }}{{ item.unit }}
              </div>
            </div>
            <div class="card-status">
              <el-tag :type="getStatusType(item)" size="small">
                {{ getStatusText(item) }}
              </el-tag>
            </div>
          </div>
          <div class="card-progress">
            <el-progress 
              :percentage="getPercentage(item)" 
              :color="getProgressColor(item)"
              :stroke-width="6"
              :show-text="false"
            />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作 -->
    <el-card class="quick-actions" shadow="hover">
      <template #header>
        <span>⚡ 快捷操作</span>
      </template>
      <el-row :gutter="16">
        <el-col :span="6" v-for="action in quickActions" :key="action.name">
          <div class="action-item" @click="action.handler">
            <span class="action-icon">{{ action.icon }}</span>
            <span class="action-name">{{ action.name }}</span>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <!-- 系统状态 -->
    <el-row :gutter="16" class="status-row">
      <el-col :span="8">
        <el-card shadow="hover" class="status-card">
          <div class="status-item">
            <span class="status-icon">🌡️</span>
            <div class="status-info">
              <div class="status-label">温控系统</div>
              <el-tag type="success" size="small">正常运行</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="status-card">
          <div class="status-item">
            <span class="status-icon">💧</span>
            <div class="status-info">
              <div class="status-label">灌溉系统</div>
              <el-tag type="success" size="small">正常运行</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="status-card">
          <div class="status-item">
            <span class="status-icon">📡</span>
            <div class="status-info">
              <div class="status-label">传感器</div>
              <el-tag type="success" size="small">5/5 在线</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useGreenhouseStore } from '../stores/greenhouse'
import { thresholdApi } from '../api'
import { formatDateTime } from '../utils/format'

const router = useRouter()
const store = useGreenhouseStore()
const loading = computed(() => store.loading)
const isOnline = ref(true)
const nowTime = ref('')

const defaultRanges = {
  temperature: { min: 18, max: 32 },
  humidity: { min: 50, max: 80 },
  light_intensity: { min: 20000, max: 60000 },
  soil_moisture: { min: 50, max: 80 },
  co2_concentration: { min: 400, max: 1200 }
}

const thresholdRanges = ref({ ...defaultRanges })
const getGrowthStageStorageKey = (greenhouseId) => `smart-greenhouse-active-growth-stage:${greenhouseId}`

const envCards = computed(() => [
  { key: 'temperature', label: '温度', unit: '°C', emoji: '🌡️', color: '#f56c6c', colorEnd: '#f78989', min: 18, max: 32 },
  { key: 'humidity', label: '空气湿度', unit: '%', emoji: '💧', color: '#409eff', colorEnd: '#66b1ff', min: 50, max: 80 },
  { key: 'light_intensity', label: '光照强度', unit: 'Lux', emoji: '☀️', color: '#e6a23c', colorEnd: '#ebb563', min: 20000, max: 60000 },
  { key: 'soil_moisture', label: '土壤湿度', unit: '%', emoji: '🌱', color: '#67c23a', colorEnd: '#85ce61', min: 50, max: 80 },
  { key: 'co2_concentration', label: 'CO₂浓度', unit: 'ppm', emoji: '💨', color: '#909399', colorEnd: '#a6a9ad', min: 400, max: 1200 }
].map((item) => ({
  ...item,
  min: thresholdRanges.value[item.key]?.min ?? item.min,
  max: thresholdRanges.value[item.key]?.max ?? item.max
})))

const quickActions = [
  { name: '设备控制', icon: '🎛️', handler: () => router.push('/devices') },
  { name: '病害检测', icon: '🔬', handler: () => router.push('/disease') },
  { name: '告警中心', icon: '🔔', handler: () => router.push('/alerts') },
  { name: '数据导出', icon: '📊', handler: () => router.push('/export') }
]

const getValue = (key) => store.currentData?.[key] ?? '--'
const updateNowTime = () => {
  nowTime.value = formatDateTime(new Date())
}
const lastUpdate = computed(() => nowTime.value || '--')
const refresh = () => store.fetchCurrentData()
const refreshRealtimeData = () => {
  refresh()
  fetchCurrentThreshold()
}
const handleThresholdUpdated = (event) => {
  const changedGreenhouseId = event?.detail?.greenhouseId
  if (changedGreenhouseId && event?.detail?.growthStage) {
    localStorage.setItem(getGrowthStageStorageKey(changedGreenhouseId), event.detail.growthStage)
  }
  if (!changedGreenhouseId || changedGreenhouseId === store.greenhouseId) {
    const t = event?.detail?.thresholds
    if (t) {
      thresholdRanges.value = {
        temperature: t.temperature || defaultRanges.temperature,
        humidity: t.humidity || defaultRanges.humidity,
        light_intensity: t.light_intensity || defaultRanges.light_intensity,
        soil_moisture: t.soil_moisture || defaultRanges.soil_moisture,
        co2_concentration: t.co2_concentration || defaultRanges.co2_concentration
      }
    } else {
      fetchCurrentThreshold()
    }
  }
}

const fetchCurrentThreshold = async () => {
  if (!store.greenhouseId) return
  try {
    const stage = localStorage.getItem(getGrowthStageStorageKey(store.greenhouseId))
    const { data } = stage
      ? await thresholdApi.getGreenhouseStageConfig(store.greenhouseId, stage)
      : await thresholdApi.getCurrentConfig(store.greenhouseId)
    const t = data?.thresholds || {}
    thresholdRanges.value = {
      temperature: t.temperature || defaultRanges.temperature,
      humidity: t.humidity || defaultRanges.humidity,
      light_intensity: t.light_intensity || defaultRanges.light_intensity,
      soil_moisture: t.soil_moisture || defaultRanges.soil_moisture,
      co2_concentration: t.co2_concentration || defaultRanges.co2_concentration
    }
  } catch (e) {
    thresholdRanges.value = { ...defaultRanges }
    console.error(e)
  }
}

const isWarning = (item) => {
  const val = store.currentData?.[item.key]
  return val != null && (val < item.min || val > item.max)
}

const getStatusType = (item) => {
  const val = store.currentData?.[item.key]
  if (val == null) return 'info'
  if (val < item.min || val > item.max) return 'danger'
  return 'success'
}

const getStatusText = (item) => {
  const val = store.currentData?.[item.key]
  if (val == null) return '无数据'
  if (val < item.min) return '偏低'
  if (val > item.max) return '偏高'
  return '正常'
}

const getPercentage = (item) => {
  const val = store.currentData?.[item.key]
  if (val == null) return 0
  const range = item.max - item.min
  const percent = ((val - item.min) / range) * 100
  return Math.max(0, Math.min(100, percent))
}

const getProgressColor = (item) => {
  const val = store.currentData?.[item.key]
  if (val == null) return '#909399'
  if (val < item.min || val > item.max) return '#f56c6c'
  return '#67c23a'
}

let refreshTimer
let clockTimer
onMounted(() => {
  updateNowTime()
  fetchCurrentThreshold()
  refresh()
  refreshTimer = setInterval(refreshRealtimeData, 10000)
  clockTimer = setInterval(updateNowTime, 1000)
  window.addEventListener('threshold-updated', handleThresholdUpdated)
})
onUnmounted(() => {
  clearInterval(refreshTimer)
  clearInterval(clockTimer)
  window.removeEventListener('threshold-updated', handleThresholdUpdated)
})

watch(
  () => store.greenhouseId,
  () => {
    fetchCurrentThreshold()
    refresh()
  }
)
</script>

<style scoped>
.dashboard { padding: 16px; background: #f5f7fa; min-height: 100vh; }

.header-card { margin-bottom: 16px; border-radius: 12px; }
.header-content { display: flex; justify-content: space-between; align-items: center; }
.header-left { display: flex; align-items: center; gap: 12px; }
.greenhouse-icon { font-size: 28px; }
.greenhouse-name { font-size: 20px; font-weight: bold; color: #303133; }
.header-right { display: flex; align-items: center; gap: 16px; }
.update-time { color: #909399; font-size: 14px; }

.env-cards { margin-bottom: 16px; }
.env-card { border-radius: 12px; margin-bottom: 16px; transition: all 0.3s; }
.env-card:hover { transform: translateY(-4px); }
.env-card.warning { border-left: 4px solid #f56c6c; }

.card-content { display: flex; align-items: flex-start; gap: 16px; }
.card-icon { 
  width: 64px; height: 64px; border-radius: 16px; 
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.emoji { font-size: 32px; }
.card-info { flex: 1; }
.card-label { color: #909399; font-size: 14px; margin-bottom: 4px; }
.card-value { font-size: 32px; font-weight: bold; color: #303133; }
.unit { font-size: 14px; color: #909399; font-weight: normal; }
.card-range { font-size: 12px; color: #c0c4cc; margin-top: 4px; }
.range-icon { margin-right: 4px; }
.card-status { flex-shrink: 0; }
.card-progress { margin-top: 12px; }

.quick-actions { border-radius: 12px; margin-bottom: 16px; }
.action-item { 
  display: flex; flex-direction: column; align-items: center; 
  padding: 16px; cursor: pointer; border-radius: 12px;
  transition: all 0.3s;
}
.action-item:hover { background: #f5f7fa; }
.action-icon { font-size: 32px; margin-bottom: 8px; }
.action-name { font-size: 14px; color: #606266; }

.status-row { margin-bottom: 16px; }
.status-card { border-radius: 12px; }
.status-item { display: flex; align-items: center; gap: 12px; }
.status-icon { font-size: 32px; }
.status-info { flex: 1; }
.status-label { font-size: 14px; color: #909399; margin-bottom: 4px; }
</style>
