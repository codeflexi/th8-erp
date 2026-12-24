import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { viteSingleFile } from 'vite-plugin-singlefile'

// Everything (JS, CSS, fonts) goes into one index.html, so the page opens by double-click and can sit on any path.
export default defineConfig({ base: './', plugins: [vue(), viteSingleFile()] })
