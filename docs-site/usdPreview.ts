import type { Plugin } from 'vite'

// Inject before MDX compilation so generated reference pages keep their previews on sync.
export function usdPreview(): Plugin {
  return {
    name: 'vuer-usd-preview',
    enforce: 'pre',
    transform(source, id) {
      if (id.charCodeAt(0) === 0 || !id.endsWith('/+Page.mdx')) return
      const body = source.replace(/^---[\s\S]*?\n---\n/, '')
      if (!/\b(?:openusd|usd[acz]?)\b/i.test(body)) return
      const weld = /\/composition\/(weld-a-tool|modal-build)\//.test(id)
      const box = /\/simulation\/usd-(six-examples|to-mujoco)\//.test(id)
      const modal = id.endsWith('/modal-build/+Page.mdx')
      const url = box ? '/examples/box-layer.html' : modal ? '/examples/composition-viewer/?embed=1' : '/examples/rizon/'
      const title = box ? 'USD box placement' : modal ? 'Tool and wrist joint' : 'Rizon 4S with V2 hand'
      const panel = [
        '<div className="usd-preview">',
        '<iframe title="' + title + '" src="' + url + '" loading="lazy" height="' + (box ? 270 : 410) + '" />',
        '</div>',
      ].join('\n')
      // Keep a passing reference from displacing the page's primary content.
      const primary = weld || box || /\/(guide\/convert|simulation\/(composition-design|scene-interop)|composition\/scene-api)\//.test(id)
      if (!primary) return source + '\n\n<details>\n<summary>Preview a USD fixed joint</summary>\n\n' + panel + '\n\n</details>\n'
      const anchor = weld && !modal ? /^# .+$/m : modal ? /^.*\[Open the 3D viewer\].*$/m : box ? /^## (1\. Sublayers|Verified first slice).*$/m : /^# .+$/m
      return source.replace(anchor, '$&\n\n' + panel)
    }
  }
}
