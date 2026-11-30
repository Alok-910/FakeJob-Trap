import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

const publicIndexOutput: Plugin = {
  name: 'public-demo-index-output',
  enforce: 'post',
  generateBundle(_options, bundle) {
    const html = bundle['public-demo.html'];
    if (!html || html.type !== 'asset') {
      throw new Error('Expected the public demo HTML asset was not emitted.');
    }

    this.emitFile({
      type: 'asset',
      fileName: 'index.html',
      source: html.source,
    });
  },
};

// Isolated static build: this entry point contains no API client or prediction form.
export default defineConfig({
  plugins: [react(), publicIndexOutput],
  build: {
    outDir: 'dist-public',
    emptyOutDir: true,
    rollupOptions: {
      input: 'public-demo.html',
    },
  },
});
