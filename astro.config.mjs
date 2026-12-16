import { defineConfig } from 'astro/config'
import UnoCSS from '@unocss/astro'

export default defineConfig({
  site: 'https://vivo.plantolive.app',
  integrations: [UnoCSS({ injectReset: false })],
})
