# nareshbhargava98.github.io

Personal research portfolio and writing site for **Naresh Vallakati** — computational
pharmacologist working at the intersection of molecular pharmacology, in-silico toxicology
and applied AI.

The site covers:

- a short introduction and contact links,
- **PharmaTwin-OS**, a drug-discovery and physiological digital-twin platform in development,
- an open-source computational pharmacology suite,
- long-form technical notes on the methods behind that work,
- a resume page with education, research interests and the computational toolkit.

## Technology

A hand-written static site with no build step and no dependencies:

- HTML5, one stylesheet (`styles.css`) using CSS custom properties for the light and dark themes,
- a small vanilla script (`theme.js`) for the theme toggle, persisted in `localStorage` and
  falling back to `prefers-color-scheme`,
- an inline-authored SVG favicon,
- system font stacks only — there are **no external requests of any kind**, so every page
  renders fully offline.

All internal links are relative, so the site works both when opened directly from disk
(`index.html`) and when served from a GitHub Pages project or user root.

## Structure

```
index.html                     Home: intro, PharmaTwin-OS, open-source suite, writing, contact
resume.html                    Education timeline, research interests, toolkit
writing/index.html             Article index
writing/<slug>.html            Technical articles
styles.css                     Single stylesheet
theme.js                       Theme toggle
assets/favicon.svg             Favicon
404.html                       Not-found page
.nojekyll                      Serve files as-is on GitHub Pages
.github/workflows/deploy.yml   GitHub Pages deployment workflow
```

## Run locally

Open `index.html` in a browser, or serve the folder to exercise directory URLs such as
`/writing/`:

```bash
python -m http.server 8000
```

Then visit <http://localhost:8000>. Stop the server with `Ctrl+C`.

## Deploy

Pushing to `main` triggers `.github/workflows/deploy.yml`, which uploads the repository root
as a Pages artifact and deploys it. In the repository settings, set **Pages → Build and
deployment → Source** to **GitHub Actions**. The site can equally be served by pointing Pages
at the `main` branch root; `.nojekyll` keeps files untouched either way.

## Licence

Source code in this repository is released under the [MIT Licence](LICENSE).

The written content — the articles, biography and all other prose on the site — is the
author's own work and is not covered by the MIT Licence; please ask before reproducing it.
The technical notes are personal articles, not peer-reviewed publications, and are not
clinical, regulatory or safety guidance.
