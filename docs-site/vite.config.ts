import { usdPreview } from './usdPreview'
import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'
import { dockit } from '@dreamlake/dockit/vite'
// The DreamLake artifact uses a separate Vike project.
process.env.VIKE_CRAWL ??= JSON.stringify({ ignore: ['artifact/**'] })

const { version } = JSON.parse(readFileSync(new URL('./package.json', import.meta.url), 'utf8'))

export default defineConfig({
  plugins: [usdPreview(), ...dockit()],
  define: { __APP_VERSION__: JSON.stringify(version) },
  server: { port: Number(process.env.PORT) || 3020 },
})
