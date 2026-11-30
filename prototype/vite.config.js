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
    // WSL sits behind NAT: listen on every interface so a Windows browser can reach it.
    host: '0.0.0.0',
    port: 5199,
    fs: { allow: [repo] },
  },
  build: {
    rollupOptions: {
      input: {
        home: fileURLToPath(new URL('home.html', import.meta.url)),
        tokens: fileURLToPath(new URL('tokens.html', import.meta.url)),
        player: fileURLToPath(new URL('player.html', import.meta.url)),
        settings: fileURLToPath(new URL('settings.html', import.meta.url)),
      },
    },
  },
});
