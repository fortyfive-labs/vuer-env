import { usdPreview } from './usdPreview'
import { defineConfig } from 'vite'
import { dockit } from '@dreamlake/dockit/vite'
// The DreamLake artifact uses a separate Vike project.
process.env.VIKE_CRAWL ??= JSON.stringify({ ignore: ['artifact/**'] })

export default defineConfig({ plugins: [usdPreview(), ...dockit()], server: { port: Number(process.env.PORT) || 3020 } })
