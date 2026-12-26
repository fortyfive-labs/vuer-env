# Vuer Lab documentation

The production site at https://vuer-lab.dreamlake.ai lives here. Edit the MDX pages under `pages/`. The adjacent `../docs/` contains the earlier MkDocs guides. The site builds without a Rigs checkout or DreamLake credentials.

Use Node 22 and the pnpm version pinned in package.json. From this directory run

```sh
corepack pnpm install --frozen-lockfile
corepack pnpm dev
```

For Netlify, set the base directory to `docs-site`, build with `pnpm run build` and publish `dist/client`. Run `pnpm run check:llms` after building. The build retains the old skill download URL for existing clients.

The optional import scripts can overwrite pages. Review any generated diff before publishing. To regenerate the historical API reference, set RIGS_SRC to the legacy checkout’s packages/rigs/src/rigs directory. Normal builds use the checked-in pages.
