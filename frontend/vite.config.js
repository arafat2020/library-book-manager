import { defineConfig } from 'vite';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);

const proxy = {
  '/api': 'http://127.0.0.1:5000'
};

export default defineConfig({
  server: { proxy },
  preview: { proxy }
});
