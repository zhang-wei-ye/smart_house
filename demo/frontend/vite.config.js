import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    headers: {
      'Cache-Control': 'no-store'
    },
    proxy: {
      '/api': { target: 'http://localhost:8001', changeOrigin: true }
    }
  }
})
