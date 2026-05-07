<template>
  <div class="devices">
    <el-row :gutter="20">
      <el-col :span="8" v-for="device in devices" :key="device.type">
        <el-card shadow="hover" :class="{ 'device-active': device.on }">
          <div class="device-card" :class="{ 'is-running': device.on }">
            <div class="device-name">{{ device.name }}</div>
            <div class="control-row">
              <div class="switch-side">
                <el-switch v-model="device.on" @change="toggleDevice(device)" :loading="device.loading" />
                <div class="device-status">{{ device.on ? '运行中' : '已关闭' }}</div>
              </div>
              <div class="impact-side">
                <div class="impact-tip">{{ device.on ? getImpactHint(device) : '' }}</div>
                <div class="impact-live" :class="getImpactClass(device)">{{ getImpactLiveText(device) }}</div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-card style="margin-top: 20px">
      <template #header>控制日志</template>
      <el-table :data="logs" max-height="300">
        <el-table-column label="设备" width="100">
          <template #default="{ row }">{{ deviceNames[row.device_type] || row.device_type }}</template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">{{ actionNames[row.action] || row.action }}</template>
        </el-table-column>
        <el-table-column label="触发方式" width="100">
          <template #default="{ row }">{{ triggerNames[row.trigger_type] || row.trigger_type }}</template>
        </el-table-column>
        <el-table-column prop="success" label="状态" width="80">
          <template #default="{ row }"><el-tag :type="row.success ? 'success' : 'danger'">{{ row.success ? '成功' : '失败' }}</el-tag></template>
        </el-table-column>
        <el-table-column label="时间" width="180">
          <template #default="{ row }">{{ formatDateTime(row.timestamp) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { greenhouseApi, thresholdApi } from '../api'
import { useGreenhouseStore } from '../stores/greenhouse'
import { formatDateTime } from '../utils/format'
import { ElMessage } from 'element-plus'

const store = useGreenhouseStore()
const logs = ref([])
const currentThreshold = ref(null)
const autoClosingDevices = reactive(new Set())
const autoCloseRunning = ref(false)

// 中文映射
const deviceNames = {
  fan: '风扇', pump: '水泵', heater: '加热器',
  light: '补光灯', window: '电动窗'
}
const actionNames = { on: '开启', off: '关闭', set: '设置' }
const triggerNames = { auto: '自动', manual: '手动' }

const devices = reactive([
  { type: 'fan', name: '风扇', on: false, loading: false },
  { type: 'pump', name: '水泵', on: false, loading: false },
  { type: 'heater', name: '加热器', on: false, loading: false },
  { type: 'light', name: '补光灯', on: false, loading: false },
  { type: 'window', name: '电动窗', on: false, loading: false }
])

const impactMetrics = [
  { key: 'temperature', label: '温度', unit: '°C', precision: 1 },
  { key: 'humidity', label: '空气湿度', unit: '%', precision: 1 },
  { key: 'soil_moisture', label: '土壤湿度', unit: '%', precision: 1 },
  { key: 'light_intensity', label: '光照强度', unit: 'Lux', precision: 0 },
  { key: 'co2_concentration', label: 'CO₂浓度', unit: 'ppm', precision: 0 }
]

const simulatedOffset = reactive({
  temperature: 0,
  humidity: 0,
  soil_moisture: 0,
  light_intensity: 0,
  co2_concentration: 0
})

const impactRules = {
  fan: { metric: 'humidity', deltaPerSecond: -0.35 },
  pump: { metric: 'soil_moisture', deltaPerSecond: 0.45 },
  heater: { metric: 'temperature', deltaPerSecond: 0.3 },
  light: { metric: 'light_intensity', deltaPerSecond: 360 },
  window: { metric: 'co2_concentration', deltaPerSecond: -12 }
}

let impactTimer = null

const clamp = (value, min, max) => Math.min(max, Math.max(min, value))
const getBaseMetric = (key) => Number(store.currentData?.[key] ?? 0)
const getMetricMeta = (key) => impactMetrics.find((m) => m.key === key)

const thresholdFieldMap = {
  temperature: 'temperature',
  humidity: 'humidity',
  soil_moisture: 'soil_moisture',
  light_intensity: 'light_intensity',
  co2_concentration: 'co2_concentration'
}

const getTargetRateByMetric = (metricKey) => {
  let rate = 0
  devices.forEach((device) => {
    const rule = impactRules[device.type]
    if (device.on && rule?.metric === metricKey) rate += rule.deltaPerSecond
  })
  return rate
}

const tickSimulation = () => {
  Object.keys(simulatedOffset).forEach((metricKey) => {
    const targetRate = getTargetRateByMetric(metricKey)
    if (targetRate !== 0) {
      simulatedOffset[metricKey] += targetRate
    } else {
      simulatedOffset[metricKey] *= 0.82
      if (Math.abs(simulatedOffset[metricKey]) < 0.01) simulatedOffset[metricKey] = 0
    }
  })
  autoStopDevicesWhenBackInRange()
}

const startImpactAnimation = () => {
  if (impactTimer) clearInterval(impactTimer)
  impactTimer = setInterval(() => {
    tickSimulation()
  }, 1000)
}

const stopImpactAnimation = () => {
  if (impactTimer) clearInterval(impactTimer)
  impactTimer = null
}

const getMetricPreviewValue = (key) => {
  const metric = getMetricMeta(key)
  const value = clamp(getBaseMetric(key) + (simulatedOffset[key] || 0), 0, 99999)
  return value.toFixed(metric?.precision ?? 1)
}

const getMetricPreviewNumber = (key) => Number(getMetricPreviewValue(key))

const isMetricInThresholdRange = (metricKey, value) => {
  const thresholdKey = thresholdFieldMap[metricKey]
  const range = currentThreshold.value?.[thresholdKey]
  if (!range) return false
  return value >= Number(range.min) && value <= Number(range.max)
}

const getImpactHint = (device) => {
  const hints = {
    fan: '空气湿度会逐步下降',
    pump: '土壤湿度会逐步上升',
    heater: '温度会逐步上升',
    light: '光照强度会逐步上升',
    window: 'CO₂浓度会逐步下降'
  }
  return hints[device.type] || '无明显联动影响'
}

const getImpactClass = (device) => {
  const rule = impactRules[device.type]
  if (!rule) return 'neutral'
  const offset = simulatedOffset[rule.metric] || 0
  if (!offset) return 'neutral'
  return offset > 0 ? 'up' : 'down'
}

const getImpactLiveText = (device) => {
  const rule = impactRules[device.type]
  if (!rule) return '当前无明显变化'
  const metric = getMetricMeta(rule.metric)
  return `${metric?.label}: ${getMetricPreviewValue(rule.metric)}${metric?.unit}`
}

const fetchStatus = async () => {
  try {
    const { data } = await greenhouseApi.getDevicesStatus(store.greenhouseId)
    data.devices?.forEach(d => {
      const dev = devices.find(x => x.type === d.device_type)
      if (dev) dev.on = d.status === 'on'
    })
  } catch (e) { console.error(e) }
}

const fetchThreshold = async () => {
  try {
    const { data } = await thresholdApi.getCurrentConfig(store.greenhouseId)
    currentThreshold.value = data.thresholds || null
  } catch (e) {
    console.error(e)
  }
}

const fetchLogs = async () => {
  try {
    const { data } = await greenhouseApi.getControlLogs(store.greenhouseId)
    logs.value = data.logs || []
  } catch (e) { console.error(e) }
}

const toggleDevice = async (device) => {
  device.loading = true
  try {
    await greenhouseApi.controlDevice(store.greenhouseId, { device_type: device.type, action: device.on ? 'on' : 'off' })
    ElMessage.success(`${device.name} ${device.on ? '开启' : '关闭'}成功`)
    fetchLogs()
  } catch (e) {
    device.on = !device.on
    ElMessage.error('操作失败')
  } finally { device.loading = false }
}

const autoStopDevicesWhenBackInRange = async () => {
  if (autoCloseRunning.value) return
  autoCloseRunning.value = true
  try {
    for (const device of devices) {
      const rule = impactRules[device.type]
      if (!rule || !device.on || device.loading || autoClosingDevices.has(device.type)) continue
      const preview = getMetricPreviewNumber(rule.metric)
      if (!isMetricInThresholdRange(rule.metric, preview)) continue

      autoClosingDevices.add(device.type)
      const oldState = device.on
      device.on = false
      device.loading = true
      try {
        await greenhouseApi.controlDevice(store.greenhouseId, {
          device_type: device.type,
          action: 'off'
        })
        ElMessage.success(`${device.name}已回到阈值范围，自动关闭`)
        fetchLogs()
        fetchStatus()
      } catch (e) {
        device.on = oldState
      } finally {
        device.loading = false
        autoClosingDevices.delete(device.type)
      }
    }
  } finally {
    autoCloseRunning.value = false
  }
}

onMounted(() => {
  fetchStatus()
  fetchLogs()
  fetchThreshold()
  store.fetchCurrentData()
  startImpactAnimation()
})

onUnmounted(() => stopImpactAnimation())
</script>

<style scoped>
.devices { padding: 10px; }
.el-col { margin-bottom: 20px; }
.device-card { text-align: center; padding: 20px; transition: transform 0.25s ease; }
.device-card.is-running { animation: devicePulse 1.2s ease-in-out infinite; }
.device-name { font-size: 18px; font-weight: bold; margin-bottom: 15px; }
.control-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  text-align: left;
  max-width: 300px;
  margin: 0 auto;
}
.switch-side { min-width: 82px; }
.device-status { margin-top: 10px; color: #909399; font-size: 12px; }
.impact-side { flex: 1; min-height: 64px; display: flex; flex-direction: column; justify-content: center; }
.impact-tip { margin-top: 2px; font-size: 12px; color: #606266; min-height: 18px; }
.impact-live { margin-top: 4px; font-size: 12px; }
.impact-live.neutral { color: #909399; }
.impact-live.up { color: #67c23a; }
.impact-live.down { color: #f56c6c; }
.device-active { border: 1px solid rgba(103, 194, 58, 0.35); }

@keyframes devicePulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.03); }
}
</style>
