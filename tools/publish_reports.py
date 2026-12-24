"""Refresh project reports and downloads from the ten local checkouts."""
import json
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from case_data import CATALOG, SITE, extract
from report_template import summarize

ASSETS = SITE / "assets/showcase"


def write(path, text):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def publish(item, number):
    data = extract(item)
    slug = item["slug"]
    project = SITE.parent / slug
    result = summarize(data)
    domain, title = data["domain"], data["title"]
    labels = f"{data['baseline']}: {data['total']:,} · {data['observed']}: {data['value']:,}"
    if "percent" in result:
        metric = f"{result['percent']:g}%"
        calculation = f"{data['value']:,} ÷ {data['total']:,} × 100 = {metric}"
    else:
        metric = "Below tolerance" if result["below_tolerance"] else "Check tolerance"
        calculation = f"{data['value']} mg compared with a limit of {data['total']} mg"
    source = ", ".join(data["sources"])
    skill = "skills/check-report/SKILL.md"
    base = f"assets/showcase/{slug}"
    write(project / "examples/report-input.json", json.dumps(data, indent=2))
    write(project / "examples/report-result.json", json.dumps(result, indent=2))
    shutil.copyfile(SITE / "tools/report_template.py", project / "agents/report.py")
    prompt = subprocess.check_output([sys.executable, "-m", "agents.report", "prompt"], cwd=project, text=True)
    write(project / "examples/report-prompt.txt", prompt)
    write(project / skill, f"""---
name: check-report
description: Reconcile the aggregate figures in the {domain.lower()} example and verify a proposed JSON summary.
---

# {title}

1. Use `examples/report-input.json` only. The figures are a snapshot from {source}.
2. {data['method']} Keep the units and source references together.
3. Run `python -m agents.report` and compare with `examples/report-result.json`.
4. To evaluate a model answer, pass its raw JSON to `python -m agents.report check` on standard input.
   Reject mismatched values, missing sources and changed review status.
5. Explain this limit: {data['limitation']} Leave approval to a human.
""")
    doc = f"""# {domain}: {title}

{data['method']}

**Source:** {source} in `{slug}`. The download includes the aggregate snapshot,
not the underlying dataset. These are synthetic project examples or software checks.

| Measure | Value |
| --- | ---: |
| {data['baseline']} | {data['total']:,} |
| {data['observed']} | {data['value']:,} |

**Calculation:** {calculation}

{data['interpretation']} **Limit:** {data['limitation']}

## Reproduce the calculation

From the extracted folder or repository root, use Python 3.11 or later. No dependencies or API keys are needed.

```console
python -m agents.report
python -m agents.report prompt
```

The first command calculates the [result](examples/report-result.json) from the
[source snapshot](examples/report-input.json). It does not rerun the underlying study.
The second prints the [model prompt](examples/report-prompt.txt) locally.

## Check a Claude or ChatGPT answer

Optionally paste only the supplied prompt into a new chat. Save the JSON reply without
Markdown fences as `reply.json`. Use `Get-Content -Raw reply.json | python -m agents.report check`
in PowerShell or `python -m agents.report check < reply.json` in a POSIX shell.
Try removing a source in a copy: the checker should reject it. No data is sent automatically.
Agreement checks arithmetic and provenance, not scientific validity.

[Review skill]({skill}) · Research and education only. Human review required.
"""
    write(project / "SHOWCASE.md", doc)
    for name in ("AGENTS.md", "SKILLS.md"):
        path = project / name
        original = path.read_text(encoding="utf8").split("<!-- report-review -->")[0].rstrip()
        original = original.replace("[Run the example](SHOWCASE.md)", "[Metadata exercise](examples/evidence_case.json)")
        write(path, original + f"\n\n<!-- report-review -->\n## Report review\n\n[{title}](SHOWCASE.md) · [Skill]({skill}) · [Offline reviewer](agents/report.py)\n\n{data['limitation']}")
    header = f"""# {domain} | {title}

{data['method']}

[![{labels}](media/review.gif)](media/showcase.mp4)

**{calculation}** · {labels}

{data['interpretation']} {data['limitation']}

[See the calculation](SHOWCASE.md) · [Source figures](examples/report-input.json) · [Result](examples/report-result.json) · [HD video](media/showcase.mp4) · [Still image](media/showcase-poster.png)

Run `python -m agents.report` locally or [check an answer from Claude or ChatGPT](SHOWCASE.md#check-a-claude-or-chatgpt-answer).
[Agents](AGENTS.md) · [Skill library](SKILLS.md) · [Report skill]({skill})

Synthetic project example or software check. The 3D artwork is illustrative. Research and education only.

## Original toolkit: {slug}
<!-- review-end -->"""
    path = project / "README.md"
    tail = path.read_text(encoding="utf8").split("<!-- review-end -->", 1)[1]
    tail = tail.replace("reproducible metadata-review example, conceptual animation", "source-linked report, animated walkthrough")
    write(path, header + tail)
    files = {"-input.json": "examples/report-input.json", ".json": "examples/report-result.json",
             "-prompt.txt": "examples/report-prompt.txt", "-skill.md": skill}
    with ZipFile(SITE / (base + ".zip"), "w", ZIP_DEFLATED) as z:
        for suffix, name in files.items():
            shutil.copyfile(project / name, SITE / (base + suffix))
            z.write(project / name, f"{slug}/{name}")
        for name in ("agents/__init__.py", "agents/report.py", "LICENSE"):
            z.write(project / name, f"{slug}/{name}")
        z.writestr(f"{slug}/README.md", doc)
    report = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Naresh Vallakati</title><link rel="stylesheet" href="../../journal.css"></head>
<body><main class="wrap profile page"><p><a href="../../showcase.html#{slug}">← All project reports</a></p>
<p class="tag">{domain} / {number:02}</p><h1>{title}</h1>
<p>{data['method']}</p><img src="{slug}.png" alt="{labels}">
<section id="input"><h2>Source figures</h2><p>{labels}</p>
<p class="meta">Project: <code>{slug}</code><br>Source: {escape(source)}</p>
<p>These figures come from a repository snapshot. The example uses simulated data or software tests, not patient records.</p>
<a href="{slug}-input.json" download>Download input JSON</a></section>
<section id="output"><h2>{metric}</h2><p class="finding">{calculation}</p>
<p>{data['interpretation']}</p><p><strong>Limit:</strong> {data['limitation']}</p>
<a href="{slug}.json" download>Download result JSON</a></section>
<section><h2>Check the answer</h2><p>Extract the example and run <code>python -m agents.report</code> from its project folder. This recalculates the summary, not the original study.</p>
<p>To compare a model response, copy the supplied prompt into Claude or ChatGPT. Save the JSON reply as <code>reply.json</code>. In PowerShell, run <code>Get-Content -Raw reply.json | python -m agents.report check</code>. A match confirms the figures and sources, not the interpretation.</p>
<div class="links"><a href="{slug}.zip" download>Download example</a><a href="{slug}-prompt.txt">Model prompt</a><a href="{slug}-skill.md">Review skill</a></div></section></main></body></html>"""
    write(SITE / (base + ".html"), report)
    head = f'<article class="card case" id="{slug}">'
    caption = f'<div class="pad"><p class="tag">{number:02} &nbsp; / &nbsp; {domain}</p><h3>{title}</h3>'
    small = f'''{head}<a href="showcase.html#{slug}"><img loading="lazy" alt="{labels}" width="1280" height="720" src="{base}.png"></a>
{caption}<p>{data['method']}</p><a href="showcase.html#{slug}">Watch the example →</a></div></article>'''
    large = f'''{head}<video controls playsinline preload="none" aria-label="{domain}: {title}" poster="{base}.png"><source src="{base}.mp4" type="video/mp4"><a href="{base}.mp4">Open video</a></video>
{caption}<p>{data['method']}</p><div class="finding"><strong>{metric}</strong><br>{labels}</div>
<p>{data['interpretation']}</p><p class="meta">{data['limitation']}</p>
<div class="links"><a href="{base}.html#input">Source figures</a><a href="{base}.html#output">Result explained</a><a href="{base}-prompt.txt">Model prompt</a><a href="{base}-skill.md">Skill</a><a href="{base}.mp4">Video</a><a href="{base}.png">Still</a><a href="{base}.zip" download>Download example</a></div>
<details><summary>Machine-readable files</summary><div class="links"><a href="{base}-input.json" download>Input JSON</a><a href="{base}.json" download>Result JSON</a></div></details></div></article>'''
    return head, small, large


if __name__ == "__main__":
    pages = {name: (SITE / name).read_text(encoding="utf8") for name in ("index.html", "showcase.html")}
    for index, item in enumerate(CATALOG, 1):
        head, small, large = publish(item, index)
        for name, card in (("index.html", small), ("showcase.html", large)):
            pages[name] = re.sub(re.escape(head) + r".*?</article>", lambda _: card, pages[name], flags=re.S)
    for name, body in pages.items():
        write(SITE / name, body)
