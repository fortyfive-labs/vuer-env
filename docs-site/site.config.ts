import { initDocs } from '@dreamlake/dockit'

declare const __APP_VERSION__: string

const pageMetadata = import.meta.glob<{ section?: string; title?: string }>(
  './pages/**/+Page.mdx', { eager: true, query: '?frontmatter', import: 'default' },
)
const guideSections: Record<string, string> = {
  Overview: 'Getting Started',
  Implementation: 'Robot & Simulation',
  Abstractions: 'Design',
  Visualization: 'Reference designs',
}
const developerNotes = new Set([
  'abstractions', 'plans', 'evidence', 'evidence/robots',
  'guide/additional-methods', 'guide/backend-contract', 'guide/camera-calibration',
  'guide/cartesian-options', 'guide/chassis-state', 'guide/composition',
  'guide/control-modes', 'guide/create-the-env', 'guide/feasibility',
  'guide/hierarchical-environments', 'guide/imus', 'guide/inference-loop',
  'guide/lab-room-lidar', 'guide/overview', 'guide/perturbations', 'guide/registry',
  'guide/reset', 'guide/robot-control', 'guide/s1-collision-mjfit', 'guide/spaces',
  'guide/type-interface', 'guide/wrappers',
])
const referenceGroups = {
  'Environment interface': ['interface', 'spaces', 'registry'],
  'Wrappers and control': ['wrappers', 'controllers', 'timing'],
  'Robots and backends': ['sim', 'robots'],
  'Navigation': ['slam', 'navigation'],
  'Python clients': ['sync', 'aio', 'control-client'],
  'Data and training': ['compose', 'record', 'vector'],
}
const referenceSections = Object.fromEntries(Object.entries(referenceGroups).flatMap(
  ([section, slugs]) => slugs.map((slug, order) => [slug, { section, order }]),
))
const pages = Object.fromEntries(Object.entries(pageMetadata).map(([file, frontmatter]) => {
  const section = frontmatter.section
  const route = file.split('/').at(-2)
  const navigation = file === './pages/examples/first-simulation/+Page.mdx'
    ? { section: 'Getting Started', order: 1.5 }
    : {
        section: section && (guideSections[section] ?? section),
        ...(developerNotes.has(file.slice("./pages/".length, -"/+Page.mdx".length))
          ? { hidden: true, section: 'Developer Notes' } : {}),
        ...(file.startsWith('./pages/guide/') && frontmatter.title
          ? { title: frontmatter.title.replace(/^\d+\.\s+/, '') } : {}),
        ...(route === 'feasibility' ? { title: 'API feasibility notes' } : {}),
        ...(file.startsWith('./pages/api/') && route ? referenceSections[route] : {}),
      }
  return [file, { frontmatter: { ...frontmatter, ...navigation } }]
}))
const rawPages = import.meta.env.DEV
  ? import.meta.glob<string>('./pages/**/+Page.mdx', { eager: true, query: '?raw', import: 'default' })
  : {}
initDocs({
  site: {
    brand: 'Vuer Lab',
    subtitle: 'Simulation and robot environments',
    repoUrl: 'https://github.com/fortyfive-labs/vuer-env',
    docsRepoUrl: 'https://github.com/fortyfive-labs/vuer-env',
    docsBranch: 'main',
    breadcrumbRoot: 'Vuer Lab',
    url: 'https://vuer-lab.dreamlake.ai',
    skill: 'vuer-lab-docs',
    summary: 'Use one Python environment API for simulation and robot integrations. Load a robot, run a policy and replay a demonstration against the simulation that recorded it.',
    versionChips: [{ label: 'vuer-lab', version: __APP_VERSION__, dropdown: true }],
    themeToggle: 'cycle',
    docsPagesPath: 'docs-site/pages',
  },
  pages,
  rawPages,
  sectionOrder: [
    'Getting Started', 'Core API', 'Manager API', 'Examples', 'Case Studies', 'Robot & Simulation', 'Reference designs', 'Design',
    'Training', 'Performance', 'Contributing', 'Developer Notes',
    'API reference', ...Object.keys(referenceGroups), 'Composition', 'Agentic API',
    'Connect a runtime', 'Simulator engines', 'USD and scene interoperability',
  ],
  tabs: [
    { id: 'guide', label: 'Guide', numeral: 'I', landing: '/', urlPrefix: '/guide' },
    { id: 'composition', label: 'Composition', numeral: 'II', landing: '/composition', urlPrefix: '/composition' },
    { id: 'agentic-api', label: 'Agentic API', numeral: 'III', landing: '/agentic-api', urlPrefix: '/agentic-api' },
    { id: 'simulation', label: 'Simulation Backends', numeral: 'IV', landing: '/simulation', urlPrefix: '/simulation' },
    { id: 'api', label: 'References', numeral: 'V', landing: '/api', urlPrefix: '/api' },
  ],
})
