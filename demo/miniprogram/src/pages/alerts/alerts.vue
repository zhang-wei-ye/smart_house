<template>
  <view class="container">
    <view class="card" v-for="alert in alerts" :key="alert.alert_id" :class="{ unread: !alert.is_read }" @tap="markRead(alert)">
      <view class="alert-header">
        <view class="alert-tags">
          <text class="alert-type-tag" :class="`type-${alert.alert_type}`">{{ typeNames[alert.alert_type] || '其他' }}</text>
          <text class="alert-type" :class="alert.alert_level">{{ levelNames[alert.alert_level] }}</text>
        </view>
        <text class="alert-time">{{ alert.timestamp }}</text>
      </view>
      <text class="alert-title">{{ alert.title }}</text>
      <text class="alert-message">{{ alert.message }}</text>
    </view>
    <view class="empty" v-if="!alerts.length">暂无告警</view>
  </view>
</template>

<script>
import api, { auth } from '@/utils/api'
import { formatDateTime } from '@/utils/format'

export default {
  data() {
    return {
      alerts: [],
      levelNames: { info: '提示', warning: '警告', critical: '严重' },
      typeNames: { environment: '环境', disease: '病害', device: '设备' },
      refreshTimer: null
    }
  },
  onLoad() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.fetchAlerts()
  },
  onShow() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.fetchAlerts()
    this.startAutoRefresh()
  },
  onHide() { this.stopAutoRefresh() },
  onUnload() { this.stopAutoRefresh() },
  onPullDownRefresh() { this.fetchAlerts().finally(() => uni.stopPullDownRefresh()) },
  methods: {
    async fetchAlerts() {
      try {
        const res = await api.getAlerts()
        this.alerts = (res.alerts || []).map(a => ({
          ...a,
          timestamp: formatDateTime(a.created_at || a.timestamp)
        }))
      } catch (e) {}
    },
    startAutoRefresh() {
      this.stopAutoRefresh()
      this.refreshTimer = setInterval(() => {
        this.fetchAlerts()
      }, 10000)
    },
    stopAutoRefresh() {
      if (this.refreshTimer) {
        clearInterval(this.refreshTimer)
        this.refreshTimer = null
      }
    },
    async markRead(alert) {
      if (alert.is_read) return
      try {
        await api.markAlertRead(alert.alert_id)
        alert.is_read = true
      } catch (e) {}
    }
  }
}
</script>

<style>
.container { padding: 20rpx; }
.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; }
.card.unread { border-left: 8rpx solid #f56c6c; }
.alert-header { display: flex; justify-content: space-between; margin-bottom: 12rpx; }
.alert-tags { display: flex; gap: 12rpx; }
.alert-type-tag { font-size: 22rpx; padding: 4rpx 12rpx; border-radius: 8rpx; }
.alert-type-tag.type-environment { background: #e8f4ff; color: #1677ff; }
.alert-type-tag.type-disease { background: #fef0f0; color: #f56c6c; }
.alert-type-tag.type-device { background: #f0f9eb; color: #67c23a; }
.alert-type { font-size: 24rpx; padding: 4rpx 12rpx; border-radius: 8rpx; }
.alert-type.info { background: #e6f7ff; color: #1890ff; }
.alert-type.warning { background: #fff7e6; color: #fa8c16; }
.alert-type.critical { background: #fff1f0; color: #f5222d; }
.alert-time { font-size: 24rpx; color: #999; }
.alert-title { font-size: 32rpx; font-weight: bold; display: block; margin-bottom: 8rpx; }
.alert-message { font-size: 28rpx; color: #666; }
.empty { text-align: center; padding: 100rpx; color: #999; }
</style>
