import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// 只在开发服务器中读取，不会将后端地址或凭据打包到浏览器。
const proxy = {
  '/api': {
    target: process.env.AGENT_API_TARGET || 'http://127.0.0.1:8000',
    changeOrigin: true,
    rewrite: (path) => path.replace(/^\/api/, ''),
  },
}

export default defineConfig({
  plugins: [vue()],
  server: { port: 5173, strictPort: true, proxy },
  preview: { port: 4173, strictPort: true, proxy },
})
