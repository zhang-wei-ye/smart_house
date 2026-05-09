<template>
  <view class="login-page">
    <view class="bg-decor decor-1"></view>
    <view class="bg-decor decor-2"></view>

    <view class="login-card">
      <view class="brand">
        <text class="brand-icon">🌱</text>
        <text class="brand-name">智慧大棚</text>
        <text class="brand-sub">环境监测 · 智能控制 · 病害识别</text>
      </view>

      <view class="form">
        <view class="form-item">
          <text class="form-label">账号</text>
          <view class="input-wrap">
            <text class="input-icon">👤</text>
            <input
              class="input"
              type="text"
              v-model="username"
              placeholder="请输入账号"
              placeholder-class="input-placeholder"
              :disabled="loading"
              confirm-type="next"
              @confirm="focusPassword"
            />
          </view>
        </view>

        <view class="form-item">
          <text class="form-label">密码</text>
          <view class="input-wrap">
            <text class="input-icon">🔒</text>
            <input
              class="input"
              :type="showPassword ? 'text' : 'password'"
              :password="!showPassword"
              v-model="password"
              placeholder="请输入密码"
              placeholder-class="input-placeholder"
              :disabled="loading"
              confirm-type="done"
              :focus="passwordFocus"
              @confirm="handleLogin"
            />
            <text class="input-toggle" @tap="toggleShowPassword">
              {{ showPassword ? '🙈' : '👁️' }}
            </text>
          </view>
        </view>

        <button
          class="login-btn"
          :class="{ 'login-btn-loading': loading }"
          :disabled="loading"
          @tap="handleLogin"
        >
          <text v-if="!loading">登录</text>
          <text v-else>登录中...</text>
        </button>

        <view class="tip">
          <text class="tip-text">注册请前往 Web 端管理系统</text>
        </view>
      </view>
    </view>

    <view class="footer">
      <text class="footer-text">智慧大棚监测系统 · {{ year }}</text>
    </view>
  </view>
</template>

<script>
import { auth } from '@/utils/api'

export default {
  data() {
    return {
      username: '',
      password: '',
      loading: false,
      showPassword: false,
      passwordFocus: false,
      year: new Date().getFullYear()
    }
  },
  onLoad() {
    if (auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/index/index' })
    }
  },
  methods: {
    focusPassword() {
      this.passwordFocus = false
      this.$nextTick(() => { this.passwordFocus = true })
    },
    toggleShowPassword() {
      this.showPassword = !this.showPassword
    },
    async handleLogin() {
      if (this.loading) return
      const username = (this.username || '').trim()
      const password = this.password || ''
      if (!username) {
        uni.showToast({ title: '请输入账号', icon: 'none' })
        return
      }
      if (!password) {
        uni.showToast({ title: '请输入密码', icon: 'none' })
        return
      }

      this.loading = true
      uni.showLoading({ title: '登录中...', mask: true })
      try {
        await auth.login(username, password)
        uni.hideLoading()
        uni.showToast({ title: '登录成功', icon: 'success', duration: 1200 })
        setTimeout(() => {
          uni.reLaunch({ url: '/pages/index/index' })
        }, 600)
      } catch (error) {
        uni.hideLoading()
        const msg = error?.detail || error?.errMsg || '登录失败，请稍后重试'
        uni.showToast({ title: msg, icon: 'none', duration: 2000 })
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style>
.login-page {
  min-height: 100vh;
  background: linear-gradient(160deg, #e8f5e9 0%, #f1f8ff 60%, #fff 100%);
  padding: 80rpx 48rpx 40rpx 48rpx;
  position: relative;
  overflow: hidden;
}

.bg-decor {
  position: absolute;
  border-radius: 50%;
  filter: blur(40rpx);
  opacity: 0.55;
  z-index: 0;
}
.decor-1 {
  width: 360rpx; height: 360rpx;
  background: radial-gradient(circle, #67c23a 0%, rgba(103,194,58,0) 70%);
  top: -80rpx; right: -120rpx;
}
.decor-2 {
  width: 420rpx; height: 420rpx;
  background: radial-gradient(circle, #409eff 0%, rgba(64,158,255,0) 70%);
  bottom: 120rpx; left: -160rpx;
}

.login-card {
  position: relative;
  z-index: 1;
  background: #fff;
  border-radius: 32rpx;
  padding: 56rpx 48rpx 48rpx 48rpx;
  box-shadow: 0 12rpx 40rpx rgba(31, 87, 50, 0.08);
}

.brand {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 56rpx;
}
.brand-icon {
  font-size: 96rpx;
  margin-bottom: 16rpx;
}
.brand-name {
  font-size: 44rpx;
  font-weight: bold;
  color: #1f3a2c;
  letter-spacing: 4rpx;
}
.brand-sub {
  font-size: 24rpx;
  color: #909399;
  margin-top: 12rpx;
  letter-spacing: 1rpx;
}

.form-item {
  margin-bottom: 32rpx;
}
.form-label {
  display: block;
  font-size: 26rpx;
  color: #606266;
  margin-bottom: 12rpx;
  padding-left: 8rpx;
}
.input-wrap {
  display: flex;
  align-items: center;
  background: #f5f7fa;
  border: 2rpx solid transparent;
  border-radius: 16rpx;
  padding: 0 24rpx;
  height: 96rpx;
  transition: border-color 0.2s;
}
.input-wrap:focus-within {
  border-color: #67c23a;
  background: #fff;
}
.input-icon {
  font-size: 32rpx;
  margin-right: 16rpx;
  opacity: 0.7;
}
.input {
  flex: 1;
  font-size: 30rpx;
  color: #303133;
  height: 96rpx;
  line-height: 96rpx;
  background: transparent;
  border: none;
}
.input-placeholder {
  color: #c0c4cc;
  font-size: 28rpx;
}
.input-toggle {
  font-size: 32rpx;
  margin-left: 12rpx;
  padding: 8rpx;
  color: #909399;
}

.login-btn {
  margin-top: 16rpx;
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  border-radius: 16rpx;
  background: linear-gradient(135deg, #67c23a 0%, #5daf34 100%);
  color: #fff;
  font-size: 32rpx;
  font-weight: bold;
  letter-spacing: 4rpx;
  box-shadow: 0 8rpx 24rpx rgba(103, 194, 58, 0.3);
  border: none;
}
.login-btn::after { border: none; }
.login-btn[disabled] {
  background: linear-gradient(135deg, #a5d781 0%, #94c46f 100%);
  color: #fff;
  opacity: 0.85;
}

.tip {
  margin-top: 32rpx;
  text-align: center;
}
.tip-text {
  font-size: 24rpx;
  color: #909399;
}

.footer {
  position: relative;
  z-index: 1;
  margin-top: 60rpx;
  text-align: center;
}
.footer-text {
  font-size: 22rpx;
  color: #b0b3b8;
  letter-spacing: 2rpx;
}
</style>
