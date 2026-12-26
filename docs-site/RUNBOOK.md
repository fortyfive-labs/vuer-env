# Publish the docs

The site is <https://vuer-lab.dreamlake.ai>. Publishing means pushing a branch: Netlify builds it. You need push access to this repository, and no Netlify key.

| Branch | Where it is served | Does it change? |
| --- | --- | --- |
| `main` | Nowhere | Yes. Merging does not publish |
| `netlify-production` | <https://vuer-lab.dreamlake.ai> | Yes, it moves forward with `main` |
| `v0.2.0` | <https://v0-2-0--dreamlake-vuer-env-docs.netlify.app> | Never |

The version menu in the top bar lists the versions in `public/versions.json`. Old versions read that list from the live site, so they also show newer versions.

## Fix or add a page

1. Merge the change to `main`.
2. Check out that commit, and in `docs-site/` run:

   ```sh
   pnpm install --frozen-lockfile
   pnpm run deploy
   ```

The command pushes the commit, waits until the live site serves it, and checks the menu. Pages of old versions stay as they were.

## Publish a new version

The docs have the version number of the `vuer-lab` package.

1. In the pull request that changes the package version, run this in `docs-site/` and commit the two files it changes:

   ```sh
   pnpm set-version 0.3.0
   ```

2. Merge it, and publish the package to PyPI first. The docs describe that version.
3. Check out the merged commit, and in `docs-site/` run:

   ```sh
   pnpm install --frozen-lockfile
   pnpm run release
   ```

This pushes the branch `v0.3.0`, waits for its own address, and then updates the live site. You can run it again if it stops halfway.

Write `pnpm run deploy`, not `pnpm deploy`, which is another command of pnpm.

## Check it

- Open <https://vuer-lab.dreamlake.ai>, open the menu next to **vuer-lab**, and choose an older version. The badge there shows the older number, and the menu still lists the newest.
- <https://vuer-lab.dreamlake.ai/release.json> shows the version and commit that are live.
- `pnpm check:versions` checks the files. It also runs on every pull request.

## Go back

Merge a revert to `main` and run `pnpm run deploy`. In an emergency, open the deploys of `dreamlake-vuer-env-docs` in Netlify, choose an earlier one and select **Publish deploy**. Then fix `main`, because the next deploy replaces it.

## Rules

- Never push to a `v…` branch again, and never delete one. Readers link to it.
- Never force-push `netlify-production`.

## Netlify settings

These are set once, on the site `dreamlake-vuer-env-docs` (ID `77e4aa8f-1168-436f-afe0-88bd9174cd0f`):

| Setting | Value |
| --- | --- |
| Repository | `fortyfive-labs/vuer-lab` |
| Production branch | `netlify-production` |
| Branch deploys | Only the branches `v*` |
| Base directory | `docs-site` |
| Build settings | From `docs-site/netlify.toml` |

Netlify keeps the newest deploy of each branch, so an old version stays online as long as its branch exists.

A push starts a build only if Netlify's GitHub app may read this repository. If a push starts nothing, an admin of `fortyfive-labs` adds `vuer-lab` under **Settings → GitHub Apps → Netlify → Configure → Repository access**. Until then, open the deploys of the site in Netlify and select **Trigger deploy**.
