<template>
  <div class="alerts">
    <el-card>
      <template #header>
        <span>告警中心</span>
        <el-badge :value="unreadCount" :hidden="!unreadCount" style="margin-left: 10px" />
      </template>
      <el-table :data="alerts" @row-click="markRead">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="alert_type" label="类型" width="100">
          <template #default="{ row }"><el-tag>{{ typeNames[row.alert_type] }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="alert_level" label="级别" width="80">
          <template #default="{ row }"><el-tag :type="levelTypes[row.alert_level]">{{ levelNames[row.alert_level] }}</el-tag></template>
        </el-table-column>
        <el-table-column label="时间" width="180">
          <template #default="{ row }">{{ formatDateTime(row.timestamp) }}</template>
        </el-table-column>
        <el-table-column prop="is_read" label="状态" width="80">
          <template #default="{ row }"><el-tag :type="row.is_read ? 'info' : 'warning'">{{ row.is_read ? '已读' : '未读' }}</el-tag></template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { greenhouseApi } from '../api'
import { useGreenhouseStore } from '../stores/greenhouse'
import { formatDateTime } from '../utils/format'

const store = useGreenhouseStore()
const alerts = ref([])
const unreadCount = ref(0)
const typeNames = { environment: '环境', disease: '病害', device: '设备' }
const levelNames = { info: '提示', warning: '警告', critical: '严重' }
const levelTypes = { info: 'info', warning: 'warning', critical: 'danger' }

const fetchAlerts = async () => {
  try {
    const { data } = await greenhouseApi.getAlerts(store.greenhouseId, {})
    alerts.value = data.alerts || []
  } catch (e) { console.error(e) }
}

const fetchUnread = async () => {
  try {
    const { data } = await greenhouseApi.getUnreadCount(store.greenhouseId)
    unreadCount.value = data.unread_count
  } catch (e) { console.error(e) }
}

const markRead = async (row) => {
  if (row.is_read) return
  try {
    await greenhouseApi.markAlertRead(row.alert_id)
    row.is_read = true
    unreadCount.value = Math.max(0, unreadCount.value - 1)
  } catch (e) { console.error(e) }
}

onMounted(() => { fetchAlerts(); fetchUnread() })
</script>

<style scoped>
.alerts { padding: 10px; }
</style>
