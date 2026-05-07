<template>
  <div class="history">
    <el-card>
      <template #header>
        <el-date-picker v-model="dateRange" type="datetimerange" range-separator="至" 
          start-placeholder="开始时间" end-placeholder="结束时间" 
          format="YYYY-MM-DD HH:mm:ss" value-format="YYYY-MM-DD HH:mm:ss"
          @change="fetchData" />
        <el-button type="primary" @click="fetchData" style="margin-left: 10px">查询</el-button>
      </template>
      <div ref="chartRef" style="height: 400px"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import { greenhouseApi } from '../api'
import { useGreenhouseStore } from '../stores/greenhouse'
import { formatDateTime } from '../utils/format'

const store = useGreenhouseStore()
const chartRef = ref(null)
const dateRange = ref([new Date(Date.now() - 24 * 3600000), new Date()])
let chart = null

const fetchData = async () => {
  const [start, end] = dateRange.value || [new Date(Date.now() - 24 * 3600000), new Date()]
  try {
    const { data } = await greenhouseApi.getHistoryData(store.greenhouseId, {
      start_time: start instanceof Date ? start.toISOString() : start, 
      end_time: end instanceof Date ? end.toISOString() : end
    })
    updateChart(data.data || [])
  } catch (e) { console.error(e) }
}

const updateChart = (records) => {
  const times = records.map(r => formatDateTime(r.timestamp))
  chart?.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['温度', '空气湿度', '光照强度', '土壤湿度', 'CO₂'] },
    xAxis: { type: 'category', data: times },
    yAxis: [
      { type: 'value', name: '温度/湿度' },
      { type: 'value', name: 'CO₂(ppm)' },
      { type: 'value', name: '光照(Lux)', position: 'right', offset: 70 }
    ],
    series: [
      { name: '温度', type: 'line', data: records.map(r => r.temperature), smooth: true },
      { name: '空气湿度', type: 'line', data: records.map(r => r.humidity), smooth: true },
      { name: '光照强度', type: 'line', yAxisIndex: 2, data: records.map(r => r.light_intensity), smooth: true },
      { name: '土壤湿度', type: 'line', data: records.map(r => r.soil_moisture), smooth: true },
      { name: 'CO₂', type: 'line', yAxisIndex: 1, data: records.map(r => r.co2_concentration), smooth: true }
    ]
  })
}

onMounted(() => {
  chart = echarts.init(chartRef.value)
  fetchData()
})
</script>

<style scoped>
.history { padding: 10px; }
</style>
