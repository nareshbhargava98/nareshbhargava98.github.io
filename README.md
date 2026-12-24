# Naresh Vallakati | Research portfolio

I work in clinical research and hold an MS in Pharmacology and Toxicology. My independent
projects explore a practical question: can an assistant tell a reviewer what is
missing without inventing an answer?

[![Clinical eligibility: 1,781 of 5,000 simulated records](assets/clinical-review.gif)](assets/showcase/clinical-trial-protocol-ai.mp4)

[Portfolio](index.html) · [Ten examples](showcase.html) · [Sample result](assets/showcase/clinical-trial-protocol-ai.html#output) · [Resume](assets/naresh-vallakati-resume.pdf)

Each example has a project data snapshot, a local calculation, a prompt for Claude or
ChatGPT and an answer checker. The ZIP files contain the small, offline examples,
not the full project repositories. The 3D illustrations are conceptual, not research data.

## Technology

A static site with no build step for readers:

- HTML5 and `journal.css` with light and dark themes,
- a small vanilla script (`theme.js`) for the theme toggle, persisted in `localStorage` and
  falling back to `prefers-color-scheme`,
- an inline-authored SVG favicon,
- system font stacks only — there are **no external requests of any kind**, so every page
  renders fully offline.

All internal links are relative, so the site works both when opened directly from disk
(`index.html`) and when served from a GitHub Pages project or user root.

## Structure

```
index.html                     Profile, projects, journal reviews, essays and contact
showcase.html                  Synthetic agent examples and conceptual 3D workflow videos
resume.html                    Education timeline, research interests, toolkit
writing/index.html             Article index
writing/<slug>.html            Technical articles
journal.css                    Portfolio layout and typography
theme.js                       Theme toggle
assets/favicon.svg             Favicon
assets/speaker.webp            Portrait cropped from a poster presentation
assets/tridax-review.svg       Original botanical review illustration
assets/botox-review.svg        Original clinical review illustration
assets/naresh-vallakati-resume.pdf  Downloadable resume
assets/showcase/               Posters, silent MP4s, JSON, skills, prompts and ZIPs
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

For maintainers only: with the ten sibling repositories present, run
`python tools/publish_reports.py` to refresh the source snapshots, gallery cards, README introductions,
skills and example downloads. This replaces generated content in the sibling
checkouts. Review local changes first. To regenerate the artwork, use
`python tools/motion.py` on Windows with Arial, Georgia, Pillow, NumPy,
OpenCV and imageio-ffmpeg installed. The gallery introduction is maintained separately.

## Deploy

Pushing to `main` triggers `.github/workflows/deploy.yml`, which uploads the repository root
as a Pages artifact and deploys it. In the repository settings, set **Pages → Build and
deployment → Source** to **GitHub Actions**. The site can equally be served by pointing Pages
at the `main` branch root; `.nojekyll` keeps files untouched either way.

## Licence

Source code in this repository is released under the [MIT Licence](LICENSE).

The written content — the articles, biography and all other prose on the site — is the
author's own work and is not covered by the MIT Licence; please ask before reproducing it.
The portrait and resume PDF are also not covered by the MIT Licence.
The technical notes are personal articles, not peer-reviewed publications, and are not
clinical, regulatory or safety guidance.
