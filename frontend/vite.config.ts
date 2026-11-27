/// <reference types="vitest/config" />
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

// The FastAPI backend runs locally on port 8000. Vite forwards the API paths to it,
// so frontend and API share the same origin.
const backend = 'http://localhost:8000'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    port: 5173,
    proxy: { '/auth': backend, '/devices': backend, '/loans': backend },
  },
  test: {
    environment: 'happy-dom',
    include: ['tests/**/*.test.ts'],
  },
  preview: {
    proxy: { '/auth': backend, '/devices': backend, '/loans': backend },
  },
})
