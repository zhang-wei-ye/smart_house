<template>
  <div class="auth-page">
    <el-card class="auth-card" shadow="hover">
      <template #header>
        <div class="title">智慧大棚系统</div>
      </template>

      <el-tabs v-model="tab">
        <el-tab-pane label="登录" name="login">
          <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" label-position="top">
            <el-form-item label="账号" prop="username">
              <el-input v-model="loginForm.username" placeholder="请输入账号" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="loginForm.password" type="password" show-password placeholder="请输入密码" />
            </el-form-item>
            <el-button type="primary" :loading="loginLoading" class="submit-btn" @click="submitLogin">登录</el-button>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="注册" name="register">
          <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" label-position="top">
            <el-form-item label="账号" prop="username">
              <el-input v-model="registerForm.username" placeholder="请输入账号" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="registerForm.password" type="password" show-password placeholder="请输入密码" />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input v-model="registerForm.confirmPassword" type="password" show-password placeholder="请再次输入密码" />
            </el-form-item>
            <el-form-item label="选择大棚" prop="greenhouse_id">
              <el-select v-model="registerForm.greenhouse_id" placeholder="请选择大棚" style="width: 100%" filterable>
                <el-option
                  v-for="gh in greenhouseOptions"
                  :key="gh.id"
                  :label="gh.name"
                  :value="gh.id"
                />
              </el-select>
            </el-form-item>
            <el-button link type="primary" @click="showCreateGreenhouse = !showCreateGreenhouse">
              {{ showCreateGreenhouse ? '收起创建大棚' : '没有可选大棚？创建新大棚' }}
            </el-button>
            <el-form
              v-if="showCreateGreenhouse"
              :model="greenhouseForm"
              :rules="greenhouseRules"
              ref="greenhouseFormRef"
              label-position="top"
              class="greenhouse-form"
            >
              <el-form-item label="大棚ID" prop="id">
                <el-input v-model="greenhouseForm.id" placeholder="例如 GH002" />
              </el-form-item>
              <el-form-item label="大棚名称" prop="name">
                <el-input v-model="greenhouseForm.name" placeholder="例如 2号大棚" />
              </el-form-item>
              <el-form-item label="位置" prop="location">
                <el-input v-model="greenhouseForm.location" placeholder="例如 东区B排" />
              </el-form-item>
              <el-form-item label="作物类型" prop="crop_type">
                <el-input v-model="greenhouseForm.crop_type" placeholder="例如 tomato" />
              </el-form-item>
              <el-form-item label="生长阶段" prop="growth_stage">
                <el-input v-model="greenhouseForm.growth_stage" placeholder="例如 seedling" />
              </el-form-item>
              <el-button type="primary" plain :loading="createGreenhouseLoading" @click="submitCreateGreenhouse">
                创建大棚
              </el-button>
            </el-form>
            <el-button type="success" :loading="registerLoading" class="submit-btn" @click="submitRegister">注册</el-button>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authApi } from '../api'
import { useAuthStore } from '../stores/auth'
import { useGreenhouseStore } from '../stores/greenhouse'

const router = useRouter()
const authStore = useAuthStore()
const greenhouseStore = useGreenhouseStore()

const tab = ref('login')
const greenhouseOptions = ref([])
const loginLoading = ref(false)
const registerLoading = ref(false)
const createGreenhouseLoading = ref(false)
const loginFormRef = ref()
const registerFormRef = ref()
const greenhouseFormRef = ref()
const showCreateGreenhouse = ref(false)

const loginForm = ref({
  username: '',
  password: ''
})

const registerForm = ref({
  username: '',
  password: '',
  confirmPassword: '',
  greenhouse_id: ''
})

const greenhouseForm = ref({
  id: '',
  name: '',
  location: '',
  crop_type: '',
  growth_stage: ''
})

const loginRules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) return callback(new Error('请再次输入密码'))
  if (value !== registerForm.value.password) return callback(new Error('两次密码输入不一致'))
  callback()
}

const registerRules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  confirmPassword: [{ validator: validateConfirmPassword, trigger: 'blur' }],
  greenhouse_id: [{ required: true, message: '请选择大棚', trigger: 'change' }]
}

const greenhouseRules = {
  id: [{ required: true, message: '请输入大棚ID', trigger: 'blur' }],
  name: [{ required: true, message: '请输入大棚名称', trigger: 'blur' }],
  location: [{ required: true, message: '请输入位置', trigger: 'blur' }],
  crop_type: [{ required: true, message: '请输入作物类型', trigger: 'blur' }],
  growth_stage: [{ required: true, message: '请输入生长阶段', trigger: 'blur' }]
}

const loadGreenhouses = async () => {
  try {
    const { data } = await authApi.getGreenhouses()
    greenhouseOptions.value = data.data || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '读取大棚列表失败')
    greenhouseOptions.value = []
  }
}

const submitCreateGreenhouse = async () => {
  if (!greenhouseFormRef.value) return
  await greenhouseFormRef.value.validate()
  createGreenhouseLoading.value = true
  try {
    await authApi.createGreenhouse(greenhouseForm.value)
    ElMessage.success('大棚创建成功')
    await loadGreenhouses()
    registerForm.value.greenhouse_id = greenhouseForm.value.id
    showCreateGreenhouse.value = false
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '创建大棚失败')
  } finally {
    createGreenhouseLoading.value = false
  }
}

const submitRegister = async () => {
  if (!registerFormRef.value) return
  await registerFormRef.value.validate()
  registerLoading.value = true
  try {
    await authApi.register({
      username: registerForm.value.username,
      password: registerForm.value.password,
      greenhouse_id: registerForm.value.greenhouse_id
    })
    ElMessage.success('注册成功，请登录')
    tab.value = 'login'
    loginForm.value.username = registerForm.value.username
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '注册失败')
  } finally {
    registerLoading.value = false
  }
}

const submitLogin = async () => {
  if (!loginFormRef.value) return
  await loginFormRef.value.validate()
  loginLoading.value = true
  try {
    const { data } = await authApi.login(loginForm.value)
    authStore.setAuth({ token: data.token, user: data.user })
    if (data.user?.role === 'super_admin') {
      const activeId = data.user?.active_greenhouse_id
      if (activeId) {
        greenhouseStore.setGreenhouseId(activeId)
        await authApi.setActiveGreenhouse(activeId)
      } else {
        const greenhouseResp = await authApi.getGreenhouses()
        const all = greenhouseResp?.data?.data || []
        if (all.length > 0) {
          greenhouseStore.setGreenhouseId(all[0].id)
          await authApi.setActiveGreenhouse(all[0].id)
        }
      }
    } else if (data.user?.greenhouse_id) {
      greenhouseStore.setGreenhouseId(data.user.greenhouse_id)
      await authApi.setActiveGreenhouse(data.user.greenhouse_id)
    }
    ElMessage.success('登录成功')
    router.push('/')
  } catch (error) {
    const msg = error?.response?.data?.detail || '密码输入错误'
    ElMessage.error(msg)
  } finally {
    loginLoading.value = false
  }
}

onMounted(() => {
  loadGreenhouses()
})
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #eef6ff 0%, #f7f9fc 100%);
  padding: 16px;
}

.auth-card {
  width: 440px;
  max-width: 100%;
  border-radius: 12px;
}

.title {
  font-size: 20px;
  font-weight: bold;
  text-align: center;
  color: #303133;
}

.submit-btn {
  width: 100%;
}

.greenhouse-form {
  margin: 8px 0 12px 0;
  padding: 12px;
  border: 1px dashed #dcdfe6;
  border-radius: 8px;
}
</style>
