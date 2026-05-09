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
import api, { auth } from '@/utils/api'
import { formatDateTime } from '@/utils/format'

export default {
  data() {
    const today = new Date().toISOString().split('T')[0]
    const yesterday = new Date(Date.now() - 86400000).toISOString().split('T')[0]
    return { startDate: yesterday, endDate: today, historyData: [] }
  },
  onLoad() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.fetchData()
  },
  onShow() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
    }
  },
  methods: {
    async fetchData() {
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
      } catch (e) {}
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
