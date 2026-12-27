# steamhead.space

The source of [steamhead.space](https://steamhead.space), the website of
SteamHead, a nonprofit for maker education. It replaced the old WordPress site
in 2026.

**This repository is public. Merging or pushing to `main` publishes to the live
site immediately**, with no staging step. Work on a branch and open a pull
request.

## Change something

| I want to… | Go to |
|---|---|
| Edit pages or posts without code | [steamhead.space/admin/](https://steamhead.space/admin/) (sign in with GitHub; saving publishes) |
| Add or edit a blog post | `src/content/blog/`: the filename is the URL |
| Edit a team or resident profile | `src/content/people/` |
| Edit a course or guide | `src/content/courses/`, `src/content/mfedu/`, `src/content/guides/`, `src/pages/courses/` |
| Edit any other page | `src/pages/` |
| Change colours, type or spacing | the tokens at the top of `src/styles/global.css` |
| Edit the Field Record books | [SteamHead/Field-Record](https://github.com/SteamHead/Field-Record), not here |
| Edit the launch globe | [SteamHead/earth-launches](https://github.com/SteamHead/earth-launches), not here: its copy in `public/projects/` is overwritten automatically |

## Rules that catch people out

- **AI-drafted posts are pull requests**, with `author: Blake`, and a person
  merges them.
- **Unknown or missing post fields fail the build.** The schema is
  `src/content.config.ts`; keep `public/admin/config.yml` in step with it.
- **Photos of people need clearance from James.** Remove GPS data before
  committing: `node scripts/strip-gps.mjs public`.
- **Never commit** tokens, the WordPress export, or anything from the feedback
  form.

## Run it

Needs Node 22.12 or newer.

```bash
npm install
npm run dev
```

`npm run build` builds the site. `npm run preview` builds it and serves it as
Cloudflare will.

It is an Astro site on a Cloudflare Worker named `steamhead`, edited through
Sveltia CMS. Large downloads are at `files.steamhead.space`, not in this repo.

## Documents

| File | What it covers |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Full working notes: deploys, content schema, images, feedback, new-machine setup. Read it before changing how the site works |
| [TODO.md](TODO.md) | Open work, and who it waits on |
| [CMS-SETUP.md](CMS-SETUP.md) | How the `/admin/` editor and its login are set up |
| [tokenreview.md](tokenreview.md) | How to run a design review of the site |
| [MIGRATION.md](MIGRATION.md) | Decisions from the WordPress move |

## Licence

Code is MIT ([LICENSE](LICENSE)). Writing and curriculum are CC BY-SA 4.0
([LICENSE-DOCS](LICENSE-DOCS)), unless a page says otherwise. Photographs and
video of identifiable people are all rights reserved
([LICENSE-MEDIA](LICENSE-MEDIA)). The SteamHead name and logo are trademarks.
In plain words: [steamhead.space/license](https://steamhead.space/license/).
