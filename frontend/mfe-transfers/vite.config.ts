import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import federation from '@originjs/vite-plugin-federation'

export default defineConfig({
  base: '/mfe/transfers/',
  plugins: [
    react(),
    federation({
      name: 'transfers',
      filename: 'remoteEntry.js',
      exposes: { './Transfers': './src/Transfers.tsx' },
      shared: ['react', 'react-dom'],
    }),
  ],
  build: { target: 'esnext', modulePreload: false, cssCodeSplit: false },
})
