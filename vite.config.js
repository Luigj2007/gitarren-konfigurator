import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'

// base './' -> funktioniert auf GitHub Pages (Unterpfad) genauso wie auf Netlify/Vercel
export default defineConfig({
  base: './',
  plugins: [svelte()],
  // Threlte/three nicht doppelt bündeln
  resolve: { dedupe: ['three'] },
  ssr: { noExternal: ['three'] }
})
