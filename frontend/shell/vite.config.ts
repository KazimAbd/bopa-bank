import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import federation from '@originjs/vite-plugin-federation'

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'shell',
      remotes: {
        accounts: '/mfe/accounts/assets/remoteEntry.js',
        transfers: '/mfe/transfers/assets/remoteEntry.js',
      },
      shared: ['react', 'react-dom'],
    }),
  ],
  build: { target: 'esnext', modulePreload: false },
  server: { proxy: { '/api': 'http://localhost:8000', '/mfe': 'http://localhost:8000' } },
})
