# Build and deploy the documentation

Install `docs/requirements.txt` in an isolated Python environment, then run:

```sh
mkdocs build -f docs/mkdocs.yml --strict
```

The site is published from the `gh-pages` branch. The deployment step builds the checked-out source branch and updates only that version's output on `gh-pages`. Fetch the docs and deployment branches before releasing to preserve existing versions.

```sh
git switch main
mike deploy -F docs/mkdocs.yml -b gh-pages --push main
```

Keep each published version on its own source branch. For example, `docs/v0.1.3` starts from the `v0.1.3` code tag and tracks the docs for that API. To publish it and update the `stable` alias:

```sh
git switch docs/v0.1.3
mike deploy -F docs/mkdocs.yml -b gh-pages --push --update-aliases --alias-type redirect v0.1.3 stable
mike set-default -F docs/mkdocs.yml -b gh-pages --push stable
```

Use the rendered version selector or the direct URLs `/v0.1.3/` and `/main/` to check the deployed documentation. Use the production Netlify site's existing domain only after configuring its deploy branch and updating `site_url` for that host.
