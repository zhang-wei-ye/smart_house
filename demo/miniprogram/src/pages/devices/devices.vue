<template>
  <view class="container">
    <view class="card" v-for="device in devices" :key="device.type">
      <view class="device-row">
        <text class="device-icon">{{ device.icon }}</text>
        <view class="device-info">
          <text class="device-name">{{ device.name }}</text>
          <text class="device-status">{{ device.on ? '运行中' : '已关闭' }}</text>
        </view>
        <switch :checked="device.on" @change="toggleDevice(device)" :disabled="device.loading" color="#07c160" />
      </view>
    </view>
  </view>
</template>

<script>
import api, { auth } from '@/utils/api'

export default {
  data() {
    return {
      devices: [
        { type: 'fan', name: '风扇', icon: '🌀', on: false, loading: false },
        { type: 'pump', name: '水泵', icon: '💦', on: false, loading: false },
        { type: 'heater', name: '加热器', icon: '🔥', on: false, loading: false },
        { type: 'light', name: '补光灯', icon: '💡', on: false, loading: false },
        { type: 'shade', name: '遮阳帘', icon: '🏠', on: false, loading: false },
        { type: 'window', name: '电动窗', icon: '🪟', on: false, loading: false }
      ]
    }
  },
  onLoad() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.fetchStatus()
  },
  onShow() {
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
    }
  },
  methods: {
    async fetchStatus() {
      try {
        const res = await api.getDevicesStatus()
        res.devices?.forEach(d => {
          const dev = this.devices.find(x => x.type === d.device_type)
          if (dev) dev.on = d.status === 'on'
        })
      } catch (e) {}
    },
    async toggleDevice(device) {
      device.loading = true
      try {
        await api.controlDevice({ device_type: device.type, action: device.on ? 'off' : 'on' })
        device.on = !device.on
        uni.showToast({ title: `${device.name}${device.on ? '开启' : '关闭'}成功` })
      } catch (e) {
        uni.showToast({ title: '操作失败', icon: 'error' })
      } finally { device.loading = false }
    }
  }
}
</script>

<style>
.container { padding: 20rpx; }
.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; }
.device-row { display: flex; align-items: center; }
.device-icon { font-size: 48rpx; margin-right: 20rpx; }
.device-info { flex: 1; }
.device-name { font-size: 32rpx; font-weight: bold; display: block; }
.device-status { font-size: 24rpx; color: #999; }
</style>
