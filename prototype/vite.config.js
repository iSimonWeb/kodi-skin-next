import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

const repo = fileURLToPath(new URL('..', import.meta.url));

export default defineConfig({
  // Fonts and textures come straight from the skin, so the prototype and Kodi
  // draw the same files. `@skin/...` resolves to skin.next/ in CSS and JS.
  resolve: {
    alias: { '@skin': fileURLToPath(new URL('../skin.next', import.meta.url)) },
  },
  server: {
    host: '127.0.0.1',
    port: 5199,
    fs: { allow: [repo] },
  },
  build: {
    rollupOptions: {
      input: { tokens: fileURLToPath(new URL('tokens.html', import.meta.url)) },
    },
  },
});
