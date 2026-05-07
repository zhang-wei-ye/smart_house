<template>
  <div class="threshold">
    <el-card>
      <template #header>
        <span style="margin-right: 12px; color: #909399">作物：{{ cropNames[cropType] || cropType || '--' }}</span>
        <el-select v-model="growthStage" placeholder="选择生长阶段" @change="fetchConfig" style="width: 180px">
          <el-option v-for="s in stages" :key="s" :label="stageNames[s]" :value="s" />
        </el-select>
      </template>
      <el-form :model="form" label-width="120px" v-if="form">
        <el-row :gutter="20">
          <el-col :span="12" v-for="item in formItems" :key="item.key">
            <el-form-item :label="item.label">
              <el-input-number v-model="form[item.minKey]" :min="0" /> - <el-input-number v-model="form[item.maxKey]" :min="0" />
              <span style="margin-left: 10px">{{ item.unit }}</span>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item><el-button type="primary" @click="saveConfig" :loading="saving">保存配置</el-button></el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { thresholdApi } from '../api'
import { useGreenhouseStore } from '../stores/greenhouse'
import { ElMessage } from 'element-plus'

const cropType = ref('')
const growthStage = ref('')
const form = ref(null)
const saving = ref(false)
const availableStages = ref([])
const store = useGreenhouseStore()
const cropNames = { tomato: '番茄', cucumber: '黄瓜', pepper: '辣椒', strawberry: '草莓', lettuce: '生菜' }
const stageNames = { seedling: '幼苗期', flowering: '开花期', fruiting: '结果期' }
const stages = computed(() => availableStages.value)
const getGrowthStageStorageKey = (greenhouseId) => `smart-greenhouse-active-growth-stage:${greenhouseId}`
const formItems = [
  { label: '温度', minKey: 'temp_min', maxKey: 'temp_max', unit: '°C' },
  { label: '湿度', minKey: 'humidity_min', maxKey: 'humidity_max', unit: '%' },
  { label: '光照强度', minKey: 'light_min', maxKey: 'light_max', unit: 'Lux' },
  { label: '土壤湿度', minKey: 'soil_moisture_min', maxKey: 'soil_moisture_max', unit: '%' },
  { label: 'CO₂浓度', minKey: 'co2_min', maxKey: 'co2_max', unit: 'ppm' }
]

const fillFormByThresholds = (t) => {
  if (!t) return
  form.value = {
    temp_min: t.temperature.min, temp_max: t.temperature.max,
    humidity_min: t.humidity.min, humidity_max: t.humidity.max,
    light_min: t.light_intensity.min, light_max: t.light_intensity.max,
    soil_moisture_min: t.soil_moisture.min, soil_moisture_max: t.soil_moisture.max,
    co2_min: t.co2_concentration.min, co2_max: t.co2_concentration.max
  }
}

const fetchCrops = async () => {
  try {
    if (!store.greenhouseId) return

    const { data: current } = await thresholdApi.getCurrentConfig(store.greenhouseId)

    cropType.value = current.registered_crop_type || current.crop_type
    growthStage.value = current.growth_stage
    availableStages.value = current.available_stages?.length
      ? current.available_stages
      : (current.growth_stage ? [current.growth_stage] : [])
    if (!stages.value.includes(growthStage.value) && stages.value.length) {
      growthStage.value = stages.value[0]
    }
    fillFormByThresholds(current.thresholds)
    fetchConfig()
  } catch (e) { console.error(e) }
}

const fetchConfig = async () => {
  if (!store.greenhouseId || !growthStage.value) return
  try {
    const { data } = await thresholdApi.getGreenhouseStageConfig(store.greenhouseId, growthStage.value)
    fillFormByThresholds(data.thresholds)
  } catch (e) {
    console.error(e)
  }
}

const saveConfig = async () => {
  saving.value = true
  try {
    await thresholdApi.updateGreenhouseStageConfig(store.greenhouseId, growthStage.value, form.value)
    localStorage.setItem(getGrowthStageStorageKey(store.greenhouseId), growthStage.value)
    window.dispatchEvent(new CustomEvent('threshold-updated', {
      detail: {
        greenhouseId: store.greenhouseId,
        growthStage: growthStage.value,
        thresholds: {
          temperature: { min: form.value.temp_min, max: form.value.temp_max },
          humidity: { min: form.value.humidity_min, max: form.value.humidity_max },
          light_intensity: { min: form.value.light_min, max: form.value.light_max },
          soil_moisture: { min: form.value.soil_moisture_min, max: form.value.soil_moisture_max },
          co2_concentration: { min: form.value.co2_min, max: form.value.co2_max }
        }
      }
    }))
    ElMessage.success('配置保存成功')
  } catch (e) { ElMessage.error('保存失败') }
  finally { saving.value = false }
}

onMounted(fetchCrops)
</script>

<style scoped>
.threshold { padding: 10px; }
</style>
