import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { mockLoans } from './mock/loans.ts'

// https://vite.dev/config/
export default defineConfig({
  appType: 'spa',
  plugins: [react(), mockLoans()],
})
