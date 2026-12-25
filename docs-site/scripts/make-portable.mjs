// Make the static build work under any URL sub-path (for example when a host
// serves the site at /some/prefix/ instead of /). Run it last in `build`,
// after pagefind.
//
// Dockit and Vike emit root-absolute URLs ("/assets/...", "/guide/reset").
// This script changes the build in place:
//
//   1. HTML: each root-absolute href/src becomes relative to the page folder.
//      A first inline script sets <base href> to the page folder (also when
//      the URL has no trailing slash) and computes the site root as
//      window.__DOCS_BASE__.
//   2. Navigation: the same script handles same-origin link clicks before
//      the Vike client router, and loads the target as a full page under the
//      site root. The Navigation API (where available) also moves any
//      root-absolute navigation, such as a search result, under the root.
//      Same-origin fetch() calls outside the site root move under it.
//   3. JS: the Vite preload helper and the pagefind import use
//      window.__DOCS_BASE__ instead of "/".
//
// Pagefind finds its index from its own script URL, so search results come
// back with the correct prefix.
//
// Usage: node scripts/make-portable.mjs [dist/client]

import { readFile, writeFile, readdir, rename } from 'node:fs/promises'
import { join, relative, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

const DIST = process.argv[2] ?? join(fileURLToPath(new URL('..', import.meta.url)), 'dist', 'client')
const MARK = 'data-docs-portable'

async function walk(dir) {
  const out = []
  for (const ent of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, ent.name)
    if (ent.isDirectory()) out.push(...(await walk(full)))
    else out.push(full)
  }
  return out
}

// `depth` = number of folders between the site root and the page folder.
function headScript(depth) {
  const up = '../'.repeat(depth) || './'
  return `<script ${MARK}>(function(){
var p=location.pathname,d=p.replace(/[^/]*\\.html$/,'');if(d.slice(-1)!=='/')d+='/';
document.write('<base href="'+d.replace(/"/g,'%22')+'">');
var B=new URL(${JSON.stringify(up)},location.origin+d).pathname;window.__DOCS_BASE__=B;
window.__docsStrip=function(h){try{var u=new URL(h);if(B!=='/'&&u.pathname.indexOf(B)===0)return u.origin+'/'+u.pathname.slice(B.length)+u.search+u.hash}catch(_){}return h};
function under(u){return u.pathname.indexOf(B)===0?u:new URL(B+u.pathname.slice(1)+u.search+u.hash,u.origin)}
if(B!=='/'&&window.fetch){var F=window.fetch;window.fetch=function(i,o){try{if(typeof i==='string'||i instanceof URL){var u=new URL(String(i),location.href);if(u.origin===location.origin&&u.pathname.indexOf(B)!==0)i=under(u).href}}catch(_){}return F.call(this,i,o)}}
addEventListener('click',function(e){
if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
var a=e.target&&e.target.closest&&e.target.closest('a[href]');if(!a||a.target&&a.target!=='_self'||a.hasAttribute('download'))return;
var h=a.getAttribute('href');if(!h)return;
if(h.charAt(0)==='#'){if(d===p)return;e.preventDefault();e.stopImmediatePropagation();
var t=document.getElementById(decodeURIComponent(h.slice(1)));if(t)t.scrollIntoView();history.pushState(null,'',h);return}
var u=new URL(h.charAt(0)==='/'&&h.charAt(1)!=='/'?location.origin+B+h.slice(1):a.href);
if(u.origin!==location.origin)return;
if(u.pathname===location.pathname&&u.search===location.search&&u.hash)return;
e.preventDefault();e.stopImmediatePropagation();location.assign(under(u).href)},true);
if(B!=='/'&&window.navigation)navigation.addEventListener('navigate',function(e){
if(!e.cancelable||e.hashChange||e.downloadRequest)return;
var u=new URL(e.destination.url);if(u.origin!==location.origin||u.pathname.indexOf(B)===0)return;
e.preventDefault();location.assign(under(u).href)});
})()</script>`.replace(/\n/g, '')
}

let htmlCount = 0
const files = await walk(DIST)
for (const file of files.filter(f => f.endsWith('.html'))) {
  let html = await readFile(file, 'utf-8')
  if (html.includes(MARK)) continue // already portable
  const dir = relative(DIST, join(file, '..'))
  const depth = dir === '' ? 0 : dir.split(sep).length
  const up = '../'.repeat(depth)
  // Root-absolute attribute URLs -> relative to the page folder (the <base>).
  html = html.replace(/\b(href|src|poster)="\/(?!\/)([^"]*)"/g, (_, attr, rest) => `${attr}="${up}${rest || ''}"`.replace(`${attr}=""`, `${attr}="./"`))
  html = html.replace(/<head>/, `<head>${headScript(depth)}`)
  if (!html.includes(MARK)) throw new Error(`no <head> in ${file}`)
  await writeFile(file, html)
  htmlCount++
}

// JS patches. Each pattern must match; a Dockit/Vite upgrade that changes
// them must fail the build, not ship a broken site.
const patches = [
  { name: 'vite preload base', re: /return"\/"\+([a-zA-Z_$][\w$]*)\}/g, to: (_, v) => `return(window.__DOCS_BASE__||"/")+${v}}` },
  // Vike's current-URL helper: Vike derives urlPathname (active tab, sidebar,
  // TOC) from it, so it must see the route without the sub-path.
  { name: 'vike current url', re: /function ([\w$]+)\(([\w$]+)\)\{return ([\w$]+)\(window\.location\.href,\2\)\}/g, to: (_, f, a, n) => `function ${f}(${a}){return ${n}((window.__docsStrip||String)(window.location.href),${a})}` },
  { name: 'pagefind import', re: /import\(`\/\$\{\["pagefind","pagefind\.js"\]\.join\("\/"\)\}`\)/g, to: () => 'import(`${window.__DOCS_BASE__||"/"}${["pagefind","pagefind.js"].join("/")}`)' },
]
const hits = Object.fromEntries(patches.map(p => [p.name, 0]))
for (const file of files.filter(f => f.endsWith('.js') && f.includes(`${sep}assets${sep}`))) {
  let js = await readFile(file, 'utf-8')
  let changed = false
  for (const p of patches) {
    js = js.replace(p.re, (...m) => { hits[p.name]++; changed = true; return p.to(...m) })
  }
  if (changed) await writeFile(file, js)
}
// Pagefind's binary index files have extensions (.pf_fragment, .pf_index,
// .pf_meta, .pagefind) that some static hosts do not serve, among them
// claude.ai Artifacts. Rename them to <name>.wasm (a binary type every host
// serves) and point pagefind.js and its worker at the new names.
const PF_EXT = /\.(pf_fragment|pf_index|pf_meta|pagefind)$/
let pfRenamed = 0
for (const file of files.filter(f => f.includes(`${sep}pagefind${sep}`) && PF_EXT.test(f))) {
  await rename(file, `${file}.wasm`)
  pfRenamed++
}
let pfPatched = 0
for (const name of ['pagefind.js', 'pagefind-worker.js']) {
  const file = join(DIST, 'pagefind', name)
  if (!files.includes(file)) continue
  let js = await readFile(file, 'utf-8')
  js = js.replace(/\.(pf_fragment|pf_index|pf_meta|pagefind)`/g, (_, ext) => { pfPatched++; return `.${ext}.wasm\`` })
  await writeFile(file, js)
}
if (pfRenamed && pfPatched < 5) throw new Error(`make-portable: pagefind file names not patched (${pfPatched})`)

const already = files.length && htmlCount === 0
for (const [name, n] of Object.entries(hits)) {
  if (n === 0 && !already) throw new Error(`make-portable: pattern "${name}" not found in the build`)
}
console.log(`✓ portable ${htmlCount} HTML pages; JS patches: ${JSON.stringify(hits)}; pagefind files renamed: ${pfRenamed}`)
