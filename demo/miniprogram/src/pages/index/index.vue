<template>
  <view class="container">
    <!-- 顶部状态栏 -->
    <view class="header-card">
      <view class="header-left">
        <text class="greenhouse-icon">🏡</text>
        <view class="header-meta">
          <text class="greenhouse-name">智慧大棚</text>
          <view class="user-row">
            <text class="user-name" v-if="userName">👤 {{ userName }}</text>
            <view class="online-tag">
              <text class="tag-dot"></text>
              <text class="tag-text">在线</text>
            </view>
          </view>
        </view>
      </view>
      <view class="header-right">
        <text class="update-time">🕐 {{ lastUpdate }}</text>
        <text class="logout-btn" @tap="handleLogout">退出</text>
      </view>
    </view>

    <!-- 环境数据卡片 -->
    <view class="env-card" v-for="item in envItems" :key="item.key" :class="{ warning: isWarning(item) }">
      <view class="card-content">
        <view class="card-icon" :style="{ background: item.gradient }">
          <text class="emoji">{{ item.icon }}</text>
        </view>
        <view class="card-info">
          <text class="card-label">{{ item.label }}</text>
          <view class="card-value-row">
            <text class="card-value">{{ getValue(item.key) }}</text>
            <text class="card-unit">{{ item.unit }}</text>
          </view>
          <text class="card-range">📊 正常: {{ item.min }}-{{ item.max }}{{ item.unit }}</text>
        </view>
        <view class="card-status">
          <view class="status-tag" :class="getStatusClass(item)">
            <text>{{ getStatusText(item) }}</text>
          </view>
        </view>
      </view>
      <!-- 进度条 -->
      <view class="progress-bar">
        <view class="progress-fill" :style="{ width: getPercentage(item) + '%', background: getProgressColor(item) }"></view>
      </view>
    </view>

    <!-- 快捷操作 -->
    <view class="quick-section">
      <text class="section-title">⚡ 快捷操作</text>
      <view class="quick-grid">
        <view class="quick-item" @tap="goTo('/pages/devices/devices')">
          <text class="quick-icon">🎛️</text>
          <text class="quick-name">设备控制</text>
        </view>
        <view class="quick-item" @tap="goTo('/pages/alerts/alerts')">
          <text class="quick-icon">🔔</text>
          <text class="quick-name">告警中心</text>
        </view>
        <view class="quick-item" @tap="goTo('/pages/history/history')">
          <text class="quick-icon">📊</text>
          <text class="quick-name">历史数据</text>
        </view>
        <view class="quick-item" @tap="refresh">
          <text class="quick-icon">🔄</text>
          <text class="quick-name">刷新数据</text>
        </view>
      </view>
    </view>

    <!-- 系统状态 -->
    <view class="status-section">
      <text class="section-title">📡 系统状态</text>
      <view class="status-grid">
        <view class="status-item">
          <text class="status-icon">🌡️</text>
          <view class="status-info">
            <text class="status-label">温控系统</text>
            <text class="status-value success">正常</text>
          </view>
        </view>
        <view class="status-item">
          <text class="status-icon">💧</text>
          <view class="status-info">
            <text class="status-label">灌溉系统</text>
            <text class="status-value success">正常</text>
          </view>
        </view>
        <view class="status-item">
          <text class="status-icon">📡</text>
          <view class="status-info">
            <text class="status-label">传感器</text>
            <text class="status-value success">5/5</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import api, { auth } from '@/utils/api'
import { formatDateTime } from '@/utils/format'

export default {
  data() {
    return {
      envData: null,
      lastUpdate: '--',
      refreshTimer: null,
      pollingActive: false,
      refreshIntervalMs: 15000,
      userName: '',
      thresholdRanges: {
        temperature: { min: 18, max: 32 },
        humidity: { min: 50, max: 80 },
        light_intensity: { min: 20000, max: 60000 },
        soil_moisture: { min: 50, max: 80 },
        co2_concentration: { min: 400, max: 1200 }
      },
      envItems: [
        { key: 'temperature', label: '温度', unit: '°C', icon: '🌡️', gradient: 'linear-gradient(135deg, #f56c6c, #f78989)', min: 18, max: 32 },
        { key: 'humidity', label: '空气湿度', unit: '%', icon: '💧', gradient: 'linear-gradient(135deg, #409eff, #66b1ff)', min: 50, max: 80 },
        { key: 'light_intensity', label: '光照强度', unit: 'Lux', icon: '☀️', gradient: 'linear-gradient(135deg, #e6a23c, #ebb563)', min: 20000, max: 60000 },
        { key: 'soil_moisture', label: '土壤湿度', unit: '%', icon: '🌱', gradient: 'linear-gradient(135deg, #67c23a, #85ce61)', min: 50, max: 80 },
        { key: 'co2_concentration', label: 'CO₂浓度', unit: 'ppm', icon: '💨', gradient: 'linear-gradient(135deg, #909399, #a6a9ad)', min: 400, max: 1200 }
      ]
    }
  },
  onLoad() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.loadUser()
    this.fetchData()
    this.startAutoRefresh()
  },
  onShow() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.loadUser()
    this.startAutoRefresh()
  },
  onHide() {
    this.stopAutoRefresh()
  },
  onUnload() {
    this.stopAutoRefresh()
  },
  onPullDownRefresh() { this.fetchData().finally(() => uni.stopPullDownRefresh()) },
  methods: {
    loadUser() {
      const user = auth.getStoredUser()
      this.userName = user?.username || ''
    },
    handleLogout() {
      uni.showModal({
        title: '退出登录',
        content: '确定要退出当前账号吗？',
        confirmText: '退出',
        confirmColor: '#f56c6c',
        success: (res) => {
          if (!res.confirm) return
          this.stopAutoRefresh()
          auth.logout()
        }
      })
    },
    async fetchData() {
      const now = new Date()
      try {
        const res = await api.getCurrentEnvironment()
        this.envData = res.data
      } catch (e) {
        // 网络/鉴权失败由 api 层统一处理（401 会自动跳登录页）
      } finally {
        this.lastUpdate = formatDateTime(now)
      }
    },
    applyThresholds() {
      this.envItems = this.envItems.map((item) => ({
        ...item,
        min: this.thresholdRanges[item.key]?.min ?? item.min,
        max: this.thresholdRanges[item.key]?.max ?? item.max
      }))
    },
    refresh() {
      uni.showLoading({ title: '刷新中...' })
      Promise.resolve(this.fetchData()).finally(() => uni.hideLoading())
    },
    startAutoRefresh() {
      if (this.pollingActive) return
      this.pollingActive = true
      this.scheduleNextPoll()
    },
    stopAutoRefresh() {
      this.pollingActive = false
      if (!this.refreshTimer) return
      clearTimeout(this.refreshTimer)
      this.refreshTimer = null
    },
    scheduleNextPoll() {
      if (!this.pollingActive) return
      this.refreshTimer = setTimeout(async () => {
        await this.fetchData()
        this.scheduleNextPoll()
      }, this.refreshIntervalMs)
    },
    getValue(key) { return this.envData?.[key] ?? '--' },
    isWarning(item) {
      const val = this.envData?.[item.key]
      return val != null && (val < item.min || val > item.max)
    },
    getStatusClass(item) {
      const val = this.envData?.[item.key]
      if (val == null) return 'info'
      if (val < item.min || val > item.max) return 'danger'
      return 'success'
    },
    getStatusText(item) {
      const val = this.envData?.[item.key]
      if (val == null) return '无数据'
      if (val < item.min) return '偏低'
      if (val > item.max) return '偏高'
      return '正常'
    },
    getPercentage(item) {
      const val = this.envData?.[item.key]
      if (val == null) return 0
      const range = item.max - item.min
      const percent = ((val - item.min) / range) * 100
      return Math.max(0, Math.min(100, percent))
    },
    getProgressColor(item) {
      const val = this.envData?.[item.key]
      if (val == null) return '#909399'
      if (val < item.min || val > item.max) return '#f56c6c'
      return '#67c23a'
    },
    goTo(url) {
      uni.switchTab({ url })
    }
  }
}
</script>

<style>
.container { padding: 24rpx; background: #f5f7fa; min-height: 100vh; }

/* 顶部状态栏 */
.header-card { 
  background: #fff; border-radius: 24rpx; padding: 24rpx; 
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 24rpx; box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.05);
}
.header-left { display: flex; align-items: center; gap: 16rpx; flex: 1; min-width: 0; }
.header-meta { display: flex; flex-direction: column; gap: 6rpx; min-width: 0; }
.greenhouse-icon { font-size: 48rpx; }
.greenhouse-name { font-size: 32rpx; font-weight: bold; color: #303133; }
.user-row { display: flex; align-items: center; gap: 12rpx; flex-wrap: wrap; }
.user-name { font-size: 22rpx; color: #606266; max-width: 220rpx; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.online-tag { 
  display: flex; align-items: center; gap: 8rpx;
  background: #f0f9eb; padding: 4rpx 14rpx; border-radius: 20rpx;
}
.tag-dot { width: 12rpx; height: 12rpx; background: #67c23a; border-radius: 50%; }
.tag-text { font-size: 22rpx; color: #67c23a; }
.header-right { display: flex; flex-direction: column; align-items: flex-end; gap: 10rpx; flex-shrink: 0; }
.update-time { font-size: 22rpx; color: #909399; }
.logout-btn {
  font-size: 22rpx; color: #f56c6c;
  background: #fef0f0; padding: 6rpx 18rpx; border-radius: 16rpx;
}
.logout-btn:active { background: #fde2e2; }

/* 环境数据卡片 */
.env-card { 
  background: #fff; border-radius: 24rpx; padding: 28rpx; 
  margin-bottom: 20rpx; box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.05);
  transition: all 0.3s;
}
.env-card.warning { border-left: 8rpx solid #f56c6c; }
.card-content { display: flex; align-items: flex-start; gap: 24rpx; }
.card-icon { 
  width: 100rpx; height: 100rpx; border-radius: 24rpx; 
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.emoji { font-size: 48rpx; }
.card-info { flex: 1; }
.card-label { font-size: 26rpx; color: #909399; display: block; margin-bottom: 8rpx; }
.card-value-row { display: flex; align-items: baseline; gap: 8rpx; }
.card-value { font-size: 56rpx; font-weight: bold; color: #303133; }
.card-unit { font-size: 26rpx; color: #909399; }
.card-range { font-size: 22rpx; color: #c0c4cc; display: block; margin-top: 8rpx; }
.card-status { flex-shrink: 0; }
.status-tag { padding: 8rpx 20rpx; border-radius: 20rpx; font-size: 22rpx; }
.status-tag.success { background: #f0f9eb; color: #67c23a; }
.status-tag.danger { background: #fef0f0; color: #f56c6c; }
.status-tag.info { background: #f4f4f5; color: #909399; }

/* 进度条 */
.progress-bar { 
  height: 12rpx; background: #f0f0f0; border-radius: 6rpx; 
  margin-top: 20rpx; overflow: hidden;
}
.progress-fill { height: 100%; border-radius: 6rpx; transition: width 0.5s; }

/* 快捷操作 */
.quick-section { 
  background: #fff; border-radius: 24rpx; padding: 28rpx; 
  margin-bottom: 20rpx; box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.05);
}
.section-title { font-size: 30rpx; font-weight: bold; color: #303133; display: block; margin-bottom: 24rpx; }
.quick-grid { display: flex; justify-content: space-around; }
.quick-item { 
  display: flex; flex-direction: column; align-items: center; 
  padding: 20rpx; border-radius: 16rpx;
}
.quick-item:active { background: #f5f7fa; }
.quick-icon { font-size: 48rpx; margin-bottom: 12rpx; }
.quick-name { font-size: 24rpx; color: #606266; }

/* 系统状态 */
.status-section { 
  background: #fff; border-radius: 24rpx; padding: 28rpx; 
  box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.05);
}
.status-grid { display: flex; justify-content: space-between; }
.status-item { display: flex; align-items: center; gap: 16rpx; flex: 1; }
.status-icon { font-size: 40rpx; }
.status-info { display: flex; flex-direction: column; }
.status-label { font-size: 22rpx; color: #909399; }
.status-value { font-size: 24rpx; font-weight: bold; }
.status-value.success { color: #67c23a; }
.status-value.danger { color: #f56c6c; }
</style>
