import { defineConfig } from 'vite';

export default defineConfig({
  server: {
    host: '0.0.0.0',
    watch: {
      ignored: ['**/.tmp-chrome-qa*/**', '**/audit/**', '**/portfolio/**'],
    },
  },
});
