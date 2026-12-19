import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'
import { mockLoans } from './mock/loans.ts'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), ['BACKEND_URL', 'FRONTEND_URL'])
  if (!env.FRONTEND_URL || !env.BACKEND_URL) throw new Error('Copy .env.example to .env')
  const frontend = new URL(env.FRONTEND_URL)
  const target = new URL(env.BACKEND_URL).origin
  const proxy = { '/api': target, '/auth': target }
  return {
    plugins: [react(), mockLoans()],
    server: { host: frontend.hostname, port: Number(frontend.port), strictPort: true, proxy },
    preview: { proxy },
  }
})
