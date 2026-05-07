import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'
import { copyFileSync, mkdirSync, readdirSync, existsSync, readFileSync, writeFileSync } from 'fs'
import { resolve, join, isAbsolute } from 'path'

// 复制静态资源插件
function copyStaticPlugin() {
  return {
    name: 'copy-static',
    writeBundle(outputOptions) {
      const srcDir = resolve(__dirname, 'static')
      const outputDir = outputOptions?.dir || 'dist/dev/mp-weixin'
      const normalizedOutputDir = isAbsolute(outputDir) ? outputDir : resolve(__dirname, outputDir)
      const destDir = join(normalizedOutputDir, 'static')
      
      if (!existsSync(srcDir)) return
      
      if (!existsSync(destDir)) {
        mkdirSync(destDir, { recursive: true })
      }
      
      readdirSync(srcDir).forEach(file => {
        copyFileSync(join(srcDir, file), join(destDir, file))
      })
    }
  }
}

// 确保微信 app.json 包含 lazyCodeLoading 配置
function patchAppJsonPlugin() {
  return {
    name: 'patch-app-json',
    writeBundle(outputOptions) {
      const outputDir = outputOptions?.dir || 'dist/dev/mp-weixin'
      const normalizedOutputDir = isAbsolute(outputDir) ? outputDir : resolve(__dirname, outputDir)
      const appJsonPath = join(normalizedOutputDir, 'app.json')
      if (!existsSync(appJsonPath)) return

      try {
        const appJson = JSON.parse(readFileSync(appJsonPath, 'utf-8'))
        appJson.lazyCodeLoading = 'requiredComponents'
        writeFileSync(appJsonPath, `${JSON.stringify(appJson, null, 2)}\n`, 'utf-8')
      } catch (error) {
        // 忽略写入失败，避免影响构建流程
      }
    }
  }
}

export default defineConfig({
  plugins: [uni(), copyStaticPlugin(), patchAppJsonPlugin()]
})
