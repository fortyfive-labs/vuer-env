// Generate the LLM-readable surfaces of the docs from a single source of
// truth: the MDX pages under `pages/**/+Page.mdx` (relative to this docs
// package). Nothing here is hand-maintained — every output is derived, so the
// rendered site, the web artifacts, and the importable skill never drift.
//
// Layout-agnostic: works whether the docs package is the repo root, `docs/`,
// or `packages/docs/`. The committed skill always lands at the *git repo root*
// under `skills/<name>/`; the web artifacts land in this package's
// `dist/client`. The public origin is taken from Netlify's `process.env.URL`
// at build time, falling back to `site.config.ts`'s `url`.
//
// Surfaces:
//   1. Web/fetch  → dist/client/<path>.md, /llms.txt, /llms-full.txt
//   2. Skill      → <repo-root>/skills/<name>/{SKILL.md,reference/*.md}
//                   + dist/client/skills/<name>.zip   (download)
//
// Usage:
//   node scripts/gen-llms.mjs           generate all surfaces
//   node scripts/gen-llms.mjs --check   exit 1 if the committed skill is stale
//
// Run order in `build`: AFTER `vike prerender`, BEFORE `pagefind`.

import { readFile, writeFile, mkdir, readdir, rm } from 'node:fs/promises'
import { existsSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { dirname, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const DOCS_DIR = join(__dirname, '..')
const PAGES_DIR = join(DOCS_DIR, 'pages')
const DIST_DIR = join(DOCS_DIR, 'dist', 'client')

// Repo root = git toplevel (robust across root / docs / packages/docs layouts).
const REPO_ROOT = (() => {
  try {
    return execFileSync('git', ['rev-parse', '--show-toplevel'], { cwd: DOCS_DIR, encoding: 'utf-8' }).trim()
  } catch {
    return join(DOCS_DIR, '..')
  }
})()

const CHECK = process.argv.includes('--check')

const siteConfig = await loadSiteConfig()
const SKILL_NAME = siteConfig.skill
const SKILL_DIR = join(REPO_ROOT, 'skills', SKILL_NAME)
// The workspace Docs-wide skill has no task-guide override. The public Notes
// skill is assembled by the public synchronizer from its separate guide source.
const SKILL_GUIDE_DIR = join(DOCS_DIR, 'skill-guides', SKILL_NAME)

// ── source: read + parse every page ──────────────────────────────────────

async function collectPageFiles(dir) {
  const out = []
  for (const ent of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, ent.name)
    if (ent.isDirectory()) out.push(...(await collectPageFiles(full)))
    else if (ent.name === '+Page.mdx') out.push(full)
  }
  return out
}

/** Minimal frontmatter parser — flat `key: value`, string/number/boolean. */
function parseFrontmatter(raw) {
  const m = raw.match(/^---\n([\s\S]*?)\n---\s*\n?/)
  const fm = {}
  if (!m) return { fm, body: raw }
  for (const line of m[1].split('\n')) {
    const kv = line.match(/^([A-Za-z][\w-]*):\s*(.*)$/)
    if (!kv) continue
    let v = kv[2].trim().replace(/^["']|["']$/g, '')
    if (v === 'true') v = true
    else if (v === 'false') v = false
    else if (/^-?\d+$/.test(v)) v = Number(v)
    fm[kv[1]] = v
  }
  return { fm, body: raw.slice(m[0].length) }
}

function pathFromFile(filePath) {
  const dir = relative(PAGES_DIR, filePath).replace(/\/\+Page\.mdx$/, '')
  return dir === 'index' ? '/' : `/${dir}`
}

/** Keep fence lines opaque to MDX cleanup, whitespace cleanup and link rewriting.
 * One token per line lets Callout conversion add its blockquote prefix to every
 * code line, including blank lines, without changing the example itself.
 */
function outsideFences(markdown, transform) {
  let prefix = 'DOCKIT_FENCE_LINE_'
  while (markdown.includes(prefix)) prefix += '_'
  const lines = []
  let fence = null
  const protectedMarkdown = markdown.split('\n').map((line) => {
    const match = line.match(/^[ \t]*(?:>[ \t]*)*(`{3,}|~{3,})(.*)$/)
    if (!fence && match && !(match[1][0] === '`' && match[2].includes('`'))) {
      fence = { character: match[1][0], length: match[1].length }
    } else if (!fence) {
      return line
    } else if (match && match[1][0] === fence.character && match[1].length >= fence.length && !match[2].trim()) {
      fence = null
    }
    const token = `${prefix}${lines.length}_END`
    lines.push(line)
    return token
  }).join('\n')
  return transform(protectedMarkdown).replace(new RegExp(`${prefix}(\\d+)_END`, 'g'), (_match, index) => lines[Number(index)])
}

/** Strip ESM imports and degrade custom MDX components to plain markdown. */
export function toMarkdown(body) {
  return outsideFences(body, (protectedBody) => {
    let s = protectedBody
    s = s.replace(/^[ \t]*import[\s\S]*?from\s+['"][^'"]+['"]\s*;?\s*$/gm, '')
    // The labels carry platform/client context that the fences alone may lack.
    s = s.replace(/<CodeExample\b[^>]*\blabel=(['"])(.*?)\1[^>]*>/g, (_match, _quote, label) => `\n\n**${label}**\n\n`)
    s = s.replace(
      /<Callout(?:\s+(?:variant|type)=["'](\w+)["'])?[^>]*>([\s\S]*?)<\/Callout>/g,
      (_m, variant, inner) => {
        const label = { warn: 'Warning', info: 'Note' }[variant] ?? 'Note'
        const text = inner.trim().replace(/\n/g, '\n> ')
        return `> **${label}:** ${text}`
      },
    )
    s = s.replace(/<Preview[^>]*>([\s\S]*?)<\/Preview>/g, (_m, inner) => inner.trim())
    s = s.replace(/<\/?[A-Z][\w]*(?:\s[^>]*)?\/?>/g, '')
    // Remove empty-line indentation left behind by stripped MDX components.
    s = s.replace(/^[ \t]+$/gm, '').replace(/^(>)[ \t]+$/gm, '$1')
    s = s.replace(/\n{3,}/g, '\n\n')
    return s.trim() + '\n'
  })
}

const pageFiles = await collectPageFiles(PAGES_DIR)
const pagesRaw = await Promise.all(
  pageFiles.map(async (f) => {
    const { fm, body } = parseFrontmatter(await readFile(f, 'utf-8'))
    return {
      file: f,
      path: pathFromFile(f),
      title: fm.title ?? pathFromFile(f),
      section: fm.section ?? '',
      order: fm.order ?? 99,
      description: fm.description ?? '',
      hidden: fm.hidden === true,
      noindex: fm.noindex === true,
      markdown: toMarkdown(body),
    }
  }),
)
pagesRaw.sort((a, b) => a.order - b.order)

// noindex pages are internal/dev — excluded from every public artifact.
const pages = pagesRaw.filter((p) => !p.noindex)

// ── helpers ──────────────────────────────────────────────────────────────

const mdFile = (p) => (p === '/' ? 'index.md' : `${p.slice(1)}.md`)
const mdUrl = (p) => `${siteConfig.url}/${mdFile(p)}`
function firstLine(md) {
  for (const line of md.split('\n')) {
    const t = line.trim()
    if (t && !t.startsWith('#') && !t.startsWith('>')) return t.replace(/[*_`]/g, '')
  }
  return ''
}
const blurb = (p) => p.description || firstLine(p.markdown)

const knownPath = new Set(pages.map((p) => p.path))
export function rewriteLinks(md, mode) {
  return outsideFences(md, (text) => text.replace(/\]\((\/[^)\s#]*)(#[^)\s]*)?\)/g, (m, path, anchor = '') => {
    if (!knownPath.has(path)) return mode === 'skill' ? `](${siteConfig.url}${path}${anchor})` : m
    if (mode === 'skill') {
      const p = pages.find((x) => x.path === path)
      return `](${refFile(p)}${anchor})`
    }
    return `](${path === '/' ? '/index' : path}.md${anchor})`
  }))
}

function bySection(items) {
  const order = []
  const map = new Map()
  for (const p of items) {
    if (!map.has(p.section)) {
      order.push(p.section)
      map.set(p.section, [])
    }
    map.get(p.section).push(p)
  }
  return order.map((label) => ({ label, items: map.get(label) }))
}

// ── artifact builders ─────────────────────────────────────────────────────

function buildLlmsTxt() {
  const lines = [`# ${siteConfig.brand}`, '', `> ${siteConfig.summary}`, '']
  for (const { label, items } of bySection(pages)) {
    lines.push(`## ${label || 'Docs'}`, '')
    for (const p of items) lines.push(`- [${p.title}](${mdUrl(p.path)})${blurb(p) ? `: ${blurb(p)}` : ''}`)
    lines.push('')
  }
  return lines.join('\n').trim() + '\n'
}

function buildLlmsFullTxt() {
  const parts = [
    `# ${siteConfig.brand} — Full documentation`,
    '',
    `> ${siteConfig.summary}`,
    '',
    `Generated from ${siteConfig.url}. ${pages.length} pages.`,
    '',
  ]
  for (const p of pages) {
    parts.push('---', '', `Source: ${siteConfig.url}${p.path === '/' ? '' : p.path}`, '', rewriteLinks(p.markdown, 'web').trim(), '')
  }
  return parts.join('\n').trim() + '\n'
}

const refFile = (p) => (p.path === '/' ? 'overview.md' : `${p.path.slice(1).replace(/\//g, '-')}.md`)

function buildSkillMd() {
  // Keep discovery concise; page titles belong in the reference index, not YAML.
  const description = `${siteConfig.summary} Use for the env API (vuer_env.make, reset, step with modes and dt, FixedRate), robot and sim control (executor limits, rejections, control ops), the simulator backends, the registry and the generated Python API reference.`
  const fm = [
    '---',
    `name: ${SKILL_NAME}`,
    `description: ${JSON.stringify(description)}`,
    '---',
    '',
  ]
  const body = [
    `# ${siteConfig.brand}`,
    '',
    siteConfig.summary,
    '',
    `This skill bundles the ${siteConfig.brand} documentation. Read the reference`,
    'file that matches the question; each is a self-contained markdown page.',
    '',
    '## Reference',
    '',
  ]
  for (const { label, items } of bySection(pages)) {
    body.push(`**${label || 'Docs'}**`, '')
    for (const p of items) body.push(`- \`reference/${refFile(p)}\` — ${p.title}${blurb(p) ? `: ${blurb(p)}` : ''}`)
    body.push('')
  }
  body.push(
    '## Canonical source',
    '',
    `These docs live at ${siteConfig.url}. Each page is also fetchable as markdown`,
    `at \`<page-url>.md\`, and the full corpus at ${siteConfig.url}/llms-full.txt.`,
    '',
  )
  return fm.join('\n') + body.join('\n').trim() + '\n'
}

async function readGuideFiles() {
  const files = {}
  if (!existsSync(SKILL_GUIDE_DIR)) return files
  for (const ent of await readdir(SKILL_GUIDE_DIR, { withFileTypes: true, recursive: true })) {
    if (!ent.isFile()) continue
    const full = join(ent.parentPath ?? ent.path, ent.name)
    const rel = relative(SKILL_GUIDE_DIR, full)
    if (rel === 'SKILL.md') files['SKILL.md'] = await readFile(full, 'utf-8')
    else if (rel.startsWith('actions/')) files[rel] = await readFile(full, 'utf-8')
  }
  return files
}

// ── write surfaces ───────────────────────────────────────────────────────

async function writeFileMk(path, content) {
  await mkdir(dirname(path), { recursive: true })
  await writeFile(path, content)
}

async function buildSkillFiles() {
  const files = { 'SKILL.md': buildSkillMd(), ...(await readGuideFiles()) }
  for (const p of pages) files[`reference/${refFile(p)}`] = rewriteLinks(p.markdown, 'skill')
  return files
}

async function readDirTree(dir) {
  const out = {}
  if (!existsSync(dir)) return out
  for (const ent of await readdir(dir, { withFileTypes: true, recursive: true })) {
    if (ent.isFile()) {
      const full = join(ent.parentPath ?? ent.path, ent.name)
      out[relative(dir, full)] = await readFile(full, 'utf-8')
    }
  }
  return out
}

async function main() {
  const skillFiles = await buildSkillFiles()

  if (CHECK) {
    const onDisk = await readDirTree(SKILL_DIR)
    const want = new Map(Object.entries(skillFiles))
    const have = new Map(Object.entries(onDisk))
    const stale = []
    for (const [k, v] of want) if (have.get(k) !== v) stale.push(k)
    for (const k of have.keys()) if (!want.has(k)) stale.push(`${k} (orphaned)`)
    if (stale.length) {
      console.error(`skills/${SKILL_NAME} is stale vs. pages. Run \`pnpm gen:llms\`. Files:`)
      for (const f of stale) console.error(`  - ${f}`)
      process.exit(1)
    }
    console.log(`skills/${SKILL_NAME} is up to date.`)
    return
  }

  await rm(SKILL_DIR, { recursive: true, force: true })
  for (const [rel, content] of Object.entries(skillFiles)) {
    await writeFileMk(join(SKILL_DIR, rel), content)
  }
  console.log(`✓ skill   skills/${SKILL_NAME} (${Object.keys(skillFiles).length} files)`)

  if (!existsSync(DIST_DIR)) {
    console.log('• dist/client absent — skipping web artifacts (run after `vike prerender`).')
    return
  }

  for (const p of pages) await writeFileMk(join(DIST_DIR, mdFile(p.path)), rewriteLinks(p.markdown, 'web'))
  console.log(`✓ pages   ${pages.length} .md files in dist/client`)

  await writeFile(join(DIST_DIR, 'llms.txt'), buildLlmsTxt())
  await writeFile(join(DIST_DIR, 'llms-full.txt'), buildLlmsFullTxt())
  // scripts/deploy.mjs reads this to see which commit is live.
  const { version } = JSON.parse(await readFile(join(DOCS_DIR, 'package.json'), 'utf8'))
  const revision = process.env.COMMIT_REF || execFileSync('git', ['rev-parse', 'HEAD'], { cwd: DOCS_DIR, encoding: 'utf8' }).trim()
  await writeFile(join(DIST_DIR, 'release.json'), JSON.stringify({ version, revision, pages: pages.length }) + '\n')
  console.log('✓ index   llms.txt, llms-full.txt')

  const zipPath = join(DIST_DIR, 'skills', `${SKILL_NAME}.zip`)
  await mkdir(dirname(zipPath), { recursive: true })
  // Python's standard library avoids depending on an optional system zip binary.
  // Fixed timestamps/order make archives reproducible across clean builds.
  execFileSync('python3', ['-c', `
import pathlib, sys, zipfile
output, source, name = sys.argv[1:]
root = pathlib.Path(source)
with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(root.rglob('*')):
        if path.is_file():
            info = zipfile.ZipInfo(name + '/' + path.relative_to(root).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
`, zipPath, SKILL_DIR, SKILL_NAME])
  console.log(`✓ zip     dist/client/skills/${SKILL_NAME}.zip`)

}

async function loadSiteConfig() {
  const src = await readFile(join(DOCS_DIR, 'site.config.ts'), 'utf-8')
  const pick = (k) => src.match(new RegExp(`${k}:\\s*\\n?\\s*['"]([\\s\\S]*?)['"]`))?.[1] ?? ''
  const brand = pick('brand')
  // Origin: Netlify injects URL at build; fall back to site.config `url`.
  const url = (process.env.URL || process.env.DEPLOY_PRIME_URL || pick('url')).replace(/\/$/, '')
  const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
  return {
    brand,
    url,
    summary: pick('summary'),
    // Explicit `skill` field wins; else derive from brand + subtitle.
    skill: pick('skill') || slug(`${brand} ${pick('subtitle')}`.trim()) || slug(brand),
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main()
