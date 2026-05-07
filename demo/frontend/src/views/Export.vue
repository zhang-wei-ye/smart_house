<template>
  <div class="export">
    <el-card>
      <template #header>数据导出</template>
      <el-form label-width="100px">
        <el-form-item label="时间范围">
          <el-date-picker v-model="dateRange" type="datetimerange" range-separator="至" 
            start-placeholder="开始时间" end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm:ss" value-format="YYYY-MM-DD HH:mm:ss" />
        </el-form-item>
        <el-form-item label="导出格式">
          <el-radio-group v-model="format">
            <el-radio value="csv">CSV</el-radio>
            <el-radio value="excel">Excel</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="exportData" :loading="exporting">导出数据</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    <el-card style="margin-top: 20px">
      <template #header>数据统计</template>
      <el-descriptions :column="2" border v-if="stats">
        <el-descriptions-item v-for="(param, key) in stats.parameters" :key="key" :label="param.name">
          平均: {{ param.statistics.avg }} | 最大: {{ param.statistics.max }} | 最小: {{ param.statistics.min }}
          <el-tag size="small" style="margin-left: 10px">{{ trendNames[param.trend.trend] }}</el-tag>
        </el-descriptions-item>
      </el-descriptions>
      <el-button @click="fetchStats" style="margin-top: 10px">刷新统计</el-button>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { greenhouseApi } from '../api'
import { useGreenhouseStore } from '../stores/greenhouse'
import { ElMessage } from 'element-plus'

const store = useGreenhouseStore()
const dateRange = ref([new Date(Date.now() - 7 * 24 * 3600000), new Date()])
const format = ref('csv')
const exporting = ref(false)
const stats = ref(null)
const trendNames = { stable: '稳定', increasing: '上升', decreasing: '下降', insufficient_data: '数据不足' }

const exportData = async () => {
  exporting.value = true
  try {
    const [start, end] = dateRange.value
    const response = await greenhouseApi.exportData(store.greenhouseId, {
      format: format.value, 
      start_time: start instanceof Date ? start.toISOString() : start, 
      end_time: end instanceof Date ? end.toISOString() : end
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `greenhouse_data.${format.value === 'excel' ? 'xlsx' : 'csv'}`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) { ElMessage.error('导出失败') }
  finally { exporting.value = false }
}

const fetchStats = async () => {
  try {
    const [start, end] = dateRange.value
    const { data } = await greenhouseApi.getStatistics(store.greenhouseId, {
      start_time: start instanceof Date ? start.toISOString() : start, 
      end_time: end instanceof Date ? end.toISOString() : end
    })
    stats.value = data
  } catch (e) { console.error(e) }
}

onMounted(fetchStats)
</script>

<style scoped>
.export { padding: 10px; }
</style>
