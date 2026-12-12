import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Built output goes to ../../script-studio (served at /script-studio/). reference-vault/ lives there and is never touched.
export default defineConfig({
  plugins: [react()],
  base: './',
  // ssarch1: ASCII output, so the built bundle holds zero em dash characters (the linter's check is written as \u2014).
  esbuild: { charset: 'ascii' },
  build: { outDir: '../../script-studio', emptyOutDir: false, assetsDir: 'assets' },
});
