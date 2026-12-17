# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A personal, bilingual (Dutch/English) Hugo site using the [hugo-coder](https://github.com/luizdepra/hugo-coder) theme. There is no application code, test suite or linter: checking a change means building the site and reading the output.

## Commands

```sh
git submodule update --init --recursive    # after cloning: the theme is a submodule
hugo server                                 # local preview with live reload (-D includes drafts)
hugo --gc --minify                          # production build into public/ (what CI runs)
hugo new content posts/<name>.md            # new post from archetypes/default.md (draft = true)
```

Tool requirements:
- **Hugo 0.158 or newer.** The config uses `locale` and `label`, and the header override uses `.Language.Label`, all added in 0.158. CI pins the exact version in the workflow's `env`.
- **Dart Sass 1.x on PATH.** Since Hugo 0.170, `toCSS` compiles SCSS with Dart Sass only, because LibSass and the "extended" edition are gone. CI pins 1.x, and Dart Sass 2.x is untested with the theme.

To check a change, build into a scratch directory with `hugo --minify --destination <tmp> --logLevel info`. Then look for `WARN`/`ERROR` lines that don't come from Dart Sass. The theme's SCSS always produces Dart Sass deprecation warnings (`@import`, global built-ins), and those are expected.

## How the site fits together

- **Languages:** `nl-nl` is the default and is served at the site root; `en-us` is served under `/en-us/`. Translations are paired by filename suffix, for example `about.nl-nl.md` and `about.en-us.md`. A file without a suffix, such as `content/posts/test.md`, is Dutch.
- **No English posts:** so the English "Blog" menu entry (`pageRef = "/posts"`) falls back to `/en-us/`.
- **Menus:** each language defines its own menu in `hugo.toml`. Entries must use `pageRef`, not `url`, or the theme can't highlight the current page's item (`active`/`ancestor` classes).
- **Language labels:** in `hugo.toml` these contain raw `<img>` flag HTML, styled by `.language-flag` in `assets/custom.css`.
- **Theme overrides:** never edit files under `themes/hugo-coder`, because it is a submodule. Override them from the project root instead:
  - `assets/scss/_variables.scss` replaces the theme's SCSS variables: fonts, colours, and the link colour `#ef483d`.
  - `assets/custom.css` is loaded through `params.customCSS`.
  - `layouts/_partials/header.html` is a copy of the theme's header with one changed line: `{{ .Language.Label | safeHTML | emojify }}`. Since Hugo 0.169, `emojify` escapes plain strings, which would print the flag `<img>` as text. When the theme submodule is updated, copy the theme's new `layouts/_partials/header.html` over this file and reapply that line, so upstream header changes aren't hidden.
- **Leftovers:** `themes/lepus` is committed but not used. The `pt-br` taxonomy files and `content/authors/hugo-authors` came from the theme's example site, and `pt-br` is not a configured language.
- **Avatar:** `params.avatarURL` points to a dated image in `static/images/` (`marceldehaas_YYYYMMDD.png`) that gets replaced for the season.
- **Analytics:** Cloudflare Web Analytics and Umami are both set up in `hugo.toml` under `[params]`.

## Build and deploy

- **The live site:** `.github/workflows/hugo.yaml` builds on every push to `main` (and on manual dispatch) and deploys to GitHub Pages. DNS for marceldehaas.com points to GitHub Pages.
- **Site address:** CI overrides `baseURL` with the address reported by `actions/configure-pages`, not the one in `hugo.toml`. While "Enforce HTTPS" is off in the Pages settings, that address and every canonical URL start with `http://`.
- **Pushing workflow changes:** a push that touches `.github/workflows/` needs a Git credential with the `workflow` scope.
- **Cloudflare (not live):** `build.sh` and `wrangler.jsonc` are a prepared Cloudflare Workers build that doesn't serve the domain. Its tool versions (Hugo 0.167.0 extended, Dart Sass 1.105.0, `TZ=Europe/Oslo`) differ from the workflow's.
- **Dependabot:** `.github/dependabot.yml` opens monthly pull requests for the GitHub Actions and the theme submodule. A theme bump can change `header.html`, so see the override note above.
- **Build output:** `public/` and `resources/_gen/` are gitignored. A few old `resources/_gen/` files are still tracked.

## Keeping this file current

Update this file in the same change whenever you change something it describes: tool versions in the workflow or `build.sh`, languages or menus in `hugo.toml`, theme overrides, the theme submodule, or the deploy setup. Delete anything that is no longer true.

A `PostToolUse` hook enforces this. It is set up in `.claude/settings.json` and runs `.claude/hooks/claude_md_reminder.py`, which adds a reminder to the context after any Edit or Write of a file this document describes, and after a Bash command that writes to one. If this document starts covering other files, add them to `WATCHED` in that script.
