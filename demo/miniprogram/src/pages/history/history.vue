<template>
  <view class="container">
    <view class="filter">
      <picker mode="date" :value="startDate" @change="e => startDate = e.detail.value">
        <view class="picker">开始: {{ startDate }}</view>
      </picker>
      <picker mode="date" :value="endDate" @change="e => endDate = e.detail.value">
        <view class="picker">结束: {{ endDate }}</view>
      </picker>
      <button size="mini" type="primary" @tap="fetchData">查询</button>
    </view>
    <view class="card" v-for="(item, index) in historyData" :key="index">
      <text class="time">{{ item.timestamp }}</text>
      <view class="data-row">
        <text>🌡️ {{ item.temperature }}°C</text>
        <text>💧 {{ item.humidity }}%</text>
        <text>🌱 {{ item.soil_moisture }}%</text>
      </view>
      <view class="data-row">
        <text>☀️ {{ item.light_intensity }} Lux</text>
        <text>💨 {{ item.co2_concentration }} ppm</text>
      </view>
    </view>
    <view class="empty" v-if="!historyData.length">暂无数据</view>
  </view>
</template>

<script>
import api from '@/utils/api'
import { formatDateTime } from '@/utils/format'

const DEBUG_ENDPOINT = 'http://127.0.0.1:7280/ingest/8c3142ac-bef7-4a34-98ca-44383237a715'
const DEBUG_SESSION_ID = '12aada'

const debugLog = (hypothesisId, location, message, data = {}, runId = 'initial') => {
  // #region agent log
  try {
    const sender = (typeof wx !== 'undefined' && wx.request) ? wx.request : (typeof uni !== 'undefined' ? uni.request : null)
    if (!sender) return
    sender({
      url: DEBUG_ENDPOINT,
      method: 'POST',
      timeout: 5000,
      header: { 'Content-Type': 'application/json', 'X-Debug-Session-Id': DEBUG_SESSION_ID },
      data: { sessionId: DEBUG_SESSION_ID, runId, hypothesisId, location, message, data, timestamp: Date.now() },
      success: () => {},
      fail: () => {}
    })
  } catch (_) {}
  // #endregion
}

export default {
  data() {
    const today = new Date().toISOString().split('T')[0]
    const yesterday = new Date(Date.now() - 86400000).toISOString().split('T')[0]
    return { startDate: yesterday, endDate: today, historyData: [] }
  },
  onLoad() {
    // #region agent log
    debugLog('H3', 'src/pages/history/history.vue:onLoad', 'history page onLoad', {
      startDate: this.startDate, endDate: this.endDate
    })
    // #endregion
    this.fetchData()
  },
  methods: {
    async fetchData() {
      const startedAt = Date.now()
      const params = {
        start_time: this.startDate + 'T00:00:00',
        end_time: this.endDate + 'T23:59:59',
        limit: 50
      }
      try {
        const res = await api.getHistoryData(params)
        this.historyData = (res.data || []).map(d => ({
          ...d,
          timestamp: formatDateTime(d.timestamp)
        }))
      } catch (e) {
        // #region agent log
        debugLog('H3', 'src/pages/history/history.vue:fetchData.catch', 'history fetchData catch', {
          durationMs: Date.now() - startedAt,
          statusCode: e?.statusCode || 0,
          detail: e?.detail || '',
          errMsg: e?.errMsg || ''
        })
        // #endregion
      }
    }
  }
}
</script>

<style>
.container { padding: 20rpx; }
.filter { display: flex; align-items: center; gap: 16rpx; margin-bottom: 20rpx; flex-wrap: wrap; }
.picker { background: #fff; padding: 12rpx 20rpx; border-radius: 8rpx; font-size: 28rpx; }
.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; }
.time { font-size: 24rpx; color: #999; display: block; margin-bottom: 12rpx; }
.data-row { display: flex; gap: 24rpx; margin-bottom: 8rpx; font-size: 28rpx; }
.empty { text-align: center; padding: 100rpx; color: #999; }
</style>
