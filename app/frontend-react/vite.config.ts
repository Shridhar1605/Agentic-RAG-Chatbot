import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/chat': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        // Disable response buffering so SSE tokens flow through immediately.
        // Without this the proxy holds chunks until its internal buffer fills.
        configure: (proxy) => {
          proxy.on('proxyRes', (proxyRes) => {
            // Force no compression / buffering on SSE responses
            if ((proxyRes.headers['content-type'] ?? '').includes('text/event-stream')) {
              proxyRes.headers['x-accel-buffering'] = 'no';
              delete proxyRes.headers['content-encoding'];
            }
          });
        },
      },
      '/upload': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
