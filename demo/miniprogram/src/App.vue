<script>
import { auth } from '@/utils/api'

export default {
  globalData: {
    baseUrl: 'http://localhost:8000/api/v1',
    greenhouseId: 'GH001'
  },
  onLaunch() {
    // 未登录则跳转到登录页；已登录则保持当前默认入口（监控首页）。
    if (!auth.isLoggedIn()) {
      uni.reLaunch({ url: '/pages/login/login' })
    }
  }
}
</script>

<style>
page { background: #f5f5f5; }
.container { padding: 20rpx; }
.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; box-shadow: 0 2rpx 10rpx rgba(0,0,0,0.05); }
.card-title { font-size: 32rpx; font-weight: bold; margin-bottom: 16rpx; }
</style>
