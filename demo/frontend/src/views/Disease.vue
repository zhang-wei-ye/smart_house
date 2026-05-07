<template>
  <div class="disease">
    <el-card>
      <template #header>
        <div class="header-actions">
          <el-upload
            :auto-upload="false"
            :show-file-list="false"
            accept="image/jpeg,image/png,image/jpg"
            :on-change="handleFileChange"
          >
            <el-button type="primary" :loading="detecting">上传图片检测</el-button>
          </el-upload>
          <el-button @click="detect" :loading="detecting">快速检测</el-button>
          <el-tag v-if="modelInfo" :type="modelInfo.simulation_mode ? 'warning' : 'success'" style="margin-left: 10px">
            {{ modelStatusText }}
          </el-tag>
        </div>
      </template>
      <div v-if="result" class="result">
        <div class="result-header">
          <span>检测时间: {{ formatDateTime(result.timestamp) }}</span>
          <el-tag :type="result.disease_count > 0 ? 'danger' : 'success'">
            {{ result.disease_count > 0 ? `发现 ${result.disease_count} 个病害` : '未发现病害' }}
          </el-tag>
        </div>
        <div v-if="previewUrl" class="image-preview">
          <img :src="previewUrl" alt="检测图片" />
        </div>
        <el-table :data="result.detections" v-if="result.detections?.length">
          <el-table-column prop="disease_type" label="病害类型" />
          <el-table-column prop="confidence" label="置信度">
            <template #default="{ row }">
              <el-progress :percentage="row.confidence * 100" :color="getConfidenceColor(row.confidence)" />
            </template>
          </el-table-column>
          <el-table-column label="位置">
            <template #default="{ row }">
              x:{{ row.bounding_box.x }}, y:{{ row.bounding_box.y }}, 
              宽:{{ row.bounding_box.width }}, 高:{{ row.bounding_box.height }}
            </template>
          </el-table-column>
        </el-table>
      </div>
      <el-empty v-else description="请上传图片或执行快速检测" />
    </el-card>
    <el-card style="margin-top: 20px">
      <template #header>检测历史</template>
      <el-table :data="history" max-height="300">
        <el-table-column label="时间" width="180">
          <template #default="{ row }">{{ formatDateTime(row.timestamp) }}</template>
        </el-table-column>
        <el-table-column prop="disease_count" label="病害数量" width="100" />
        <el-table-column label="病害类型">
          <template #default="{ row }">{{ row.detections.map(d => d.disease_type).join(', ') || '无' }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { greenhouseApi } from '../api'
import { useGreenhouseStore } from '../stores/greenhouse'
import { formatDateTime } from '../utils/format'
import { ElMessage } from 'element-plus'

const store = useGreenhouseStore()
const detecting = ref(false)
const result = ref(null)
const history = ref([])
const modelInfo = ref(null)
const previewUrl = ref(null)
const DISEASE_CLASS_NAMES = {
  0: '苹果健康', 1: '苹果黑星病', 2: '苹果黑星病斑点', 3: '苹果灰斑病',
  4: '樱桃健康', 5: '樱桃白粉病', 6: '玉米灰斑病', 7: '玉米锈病',
  8: '玉米枯萎病', 9: '玉米健康', 10: '葡萄黑痘病', 11: '葡萄黑腐病',
  12: '葡萄叶枯病', 13: '葡萄健康', 14: '柑桔健康', 15: '柑桔黄龙病',
  16: '桃健康', 17: '桃疮痂病', 18: '辣椒健康', 19: '辣椒疮痂病',
  20: '马铃薯早疫病', 21: '马铃薯晚疫病', 22: '马铃薯健康', 23: '水稻稻瘟病',
  24: '水稻白叶枯病', 25: '水稻纹枯病', 26: '水稻健康', 27: '番茄白粉病',
  28: '番茄疮痂病', 29: '番茄早疫病', 30: '番茄晚疫病', 31: '番茄叶霉病',
  32: '番茄斑枯病', 33: '番茄红蜘蛛', 34: '番茄黄化曲叶病毒', 35: '番茄健康',
  36: '苹果锈病', 37: '苹果锈病斑点', 38: '玉米叶斑病', 39: '玉米锈病斑点',
  40: '葡萄白粉病', 41: '葡萄轮斑病', 42: '柑桔溃疡病', 43: '桃卷叶病',
  44: '辣椒疫病', 45: '马铃薯环腐病', 46: '水稻稻曲病', 47: '番茄灰霉病',
  48: '番茄菌核病', 49: '苹果褐斑病', 50: '苹果斑点落叶病', 51: '苹果腐烂病',
  52: '苹果干枯病', 53: '苹果病毒病', 54: '梨黑星病', 55: '梨黑斑病',
  56: '梨锈病', 57: '梨白粉病', 58: '梨叶斑病', 59: '梨健康', 60: '黄瓜白粉病'
}
const modelStatusText = computed(() => {
  if (!modelInfo.value) return ''
  const modeText = modelInfo.value.simulation_mode ? '模型未加载（回退模式）' : '模型已加载'
  const pathText = modelInfo.value.model_path ? ` | ${modelInfo.value.model_path}` : ''
  return `${modeText}${pathText}`
})

const normalizeDiseaseType = (val) => {
  const text = String(val ?? '').trim()
  if (/^\d+$/.test(text)) {
    const idx = Number(text)
    return DISEASE_CLASS_NAMES[idx] || `未知病害_${idx}`
  }
  return text
}

const normalizeResult = (data) => {
  if (!data || !Array.isArray(data.detections)) return data
  return {
    ...data,
    detections: data.detections.map((d) => ({
      ...d,
      disease_type: normalizeDiseaseType(d.disease_type)
    }))
  }
}

// 获取置信度颜色
const getConfidenceColor = (confidence) => {
  if (confidence >= 0.8) return '#f56c6c'
  if (confidence >= 0.5) return '#e6a23c'
  return '#67c23a'
}

// 上传图片检测
const handleFileChange = async (file) => {
  if (!file.raw) return
  
  detecting.value = true
  previewUrl.value = URL.createObjectURL(file.raw)
  
  try {
    const formData = new FormData()
    formData.append('file', file.raw)
    
    const { data } = await greenhouseApi.uploadAndDetect(store.greenhouseId, formData)
    result.value = normalizeResult(data)
    ElMessage.success(`检测完成 (${data.model_mode === 'simulation' ? '模型未加载' : 'best.pt'})`)
    fetchHistory()
  } catch (e) {
    ElMessage.error('检测失败')
    console.error(e)
  } finally {
    detecting.value = false
  }
}

// 快速检测
const detect = async () => {
  detecting.value = true
  previewUrl.value = null
  try {
    const { data } = await greenhouseApi.detectDisease(store.greenhouseId, {})
    result.value = normalizeResult(data)
    ElMessage.success('快速检测完成')
    fetchHistory()
  } catch (e) { ElMessage.error('检测失败') }
  finally { detecting.value = false }
}

// 获取检测历史
const fetchHistory = async () => {
  try {
    const { data } = await greenhouseApi.getDiseaseHistory(store.greenhouseId, {})
    history.value = (data.results || []).map((item) => normalizeResult(item))
  } catch (e) { console.error(e) }
}

// 获取模型信息
const fetchModelInfo = async () => {
  try {
    const { data } = await greenhouseApi.getModelInfo()
    modelInfo.value = data
  } catch (e) { console.error(e) }
}

onMounted(() => {
  fetchHistory()
  fetchModelInfo()
})
</script>

<style scoped>
.disease { padding: 10px; }
.header-actions { display: flex; align-items: center; gap: 10px; }
.result { padding: 10px; }
.result-header { display: flex; justify-content: space-between; margin-bottom: 15px; }
.image-preview { margin-bottom: 15px; text-align: center; }
.image-preview img { max-width: 100%; max-height: 300px; border-radius: 8px; }
</style>
