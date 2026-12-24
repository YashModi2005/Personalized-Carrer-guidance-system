import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Own port, so that other projects on 5173 do not get in the way. The backend allows only this address.
  server: { port: 5180, strictPort: true },
})
