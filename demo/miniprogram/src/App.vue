<script>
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
  globalData: {
    baseUrl: 'http://localhost:8000/api/v1',
    greenhouseId: 'GH001'
  },
  onLaunch() {
    debugLog('H5', 'src/App.vue:onLaunch', 'app launch', {})
  },
  onError(err) {
    debugLog('H5', 'src/App.vue:onError', 'global onError', {
      err: typeof err === 'string' ? err : (err && err.message) || String(err),
      stack: typeof err === 'string' ? err : (err && err.stack) || ''
    })
  },
  onUnhandledRejection(res) {
    debugLog('H5', 'src/App.vue:onUnhandledRejection', 'unhandled rejection', {
      reason: res && res.reason && (res.reason.message || res.reason.errMsg || JSON.stringify(res.reason)) || String(res)
    })
  }
}
</script>

<style>
page { background: #f5f5f5; }
.container { padding: 20rpx; }
.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; box-shadow: 0 2rpx 10rpx rgba(0,0,0,0.05); }
.card-title { font-size: 32rpx; font-weight: bold; margin-bottom: 16rpx; }
</style>
