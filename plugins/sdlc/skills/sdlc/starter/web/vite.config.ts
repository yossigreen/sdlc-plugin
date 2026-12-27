import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  plugins: [react()],
  server: {
    // The browser talks to one origin, so the API needs no CORS setup in development.
    proxy: { '/api': 'http://localhost:3001' },
  },
  test: { environment: 'jsdom' },
});
