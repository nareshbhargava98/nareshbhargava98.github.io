"""Build original synthetic agent examples and a static portfolio gallery."""

from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont


SITE = Path(__file__).resolve().parents[1]
TOOLS = SITE / "tools"
CATALOG = TOOLS / "showcase_catalog.json"
TEMPLATES = TOOLS / "templates"
ASSETS = SITE / "assets" / "showcase"
DISCLAIMER = "Synthetic example. Metadata completeness only; not scientific or clinical evidence."


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path, data):
    write_text(path, json.dumps(data, indent=2, ensure_ascii=True) + "\n")


def font(size, bold=False):
    names = ("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def frame(item, result, number, total):
    width, height = 800, 450
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        draw.line((0, y, width, y), fill=(12 + y // 60, 26 + y // 45, 37 + y // 45))
    color = tuple(int(item["accent"][i:i + 2], 16) for i in (1, 3, 5))
    draw.rounded_rectangle((24, 24, 776, 426), radius=20, outline=(73, 100, 103), width=2)
    draw.text((48, 47), "VALLORA  /  AGENT EXAMPLES", fill=color, font=font(16, True))
    y = 90
    for line in textwrap.wrap(item["title"], width=19):
        draw.text((48, y), line, fill=(244, 249, 246), font=font(31, True))
        y += 39
    draw.text((48, y + 22), "Synthetic evidence handoff", fill=(186, 206, 204), font=font(19))
    draw.text((48, y + 55), f'{result["records_reviewed"]} records reviewed', fill=(235, 243, 240), font=font(20, True))
    draw.text(
        (48, y + 84),
        f'{result["records_with_missing_metadata"]} metadata gap for human review',
        fill=(235, 243, 240),
        font=font(17),
    )
    draw.text((48, 364), "ILLUSTRATIVE 3D AGENT DIAGRAM", fill=color, font=font(14, True))
    draw.text((48, 387), "Not a molecular model or scientific result", fill=(186, 206, 204), font=font(14))

    angle = 2 * math.pi * number / total
    center_x, center_y = 600, 215
    points = []
    for x, y, z, label in [
        (-1.0, -0.5, 0.0, "INPUT"),
        (0.0, 0.1, 0.55, "CHECK"),
        (1.0, 0.55, 0.0, "REVIEW"),
    ]:
        xr = x * math.cos(angle) + z * math.sin(angle)
        zr = z * math.cos(angle) - x * math.sin(angle)
        scale = 1.0 / (1.0 + zr * 0.17)
        points.append((center_x + xr * 125 * scale, center_y + y * 100 * scale, scale, zr, label))
    draw.ellipse((469, 85, 731, 345), outline=(46, 75, 79), width=2)
    draw.ellipse((493, 116, 707, 314), outline=(37, 63, 67), width=2)
    for a, b in ((0, 1), (1, 2), (0, 2)):
        draw.line((points[a][0], points[a][1], points[b][0], points[b][1]), fill=(85, 135, 130), width=3)
    for x, y, scale, _, label in sorted(points, key=lambda point: point[3], reverse=True):
        radius = max(11, int(22 * scale))
        draw.ellipse((x - radius - 7, y - radius - 7, x + radius + 7, y + radius + 7), fill=(32, 71, 69))
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)
        draw.ellipse((x - radius * .55, y - radius * .65, x - radius * .10, y - radius * .20), fill=(241, 252, 248))
        bounds = draw.textbbox((0, 0), label, font=font(13, True))
        draw.text((x - (bounds[2] - bounds[0]) / 2, y + radius + 12), label, fill=(224, 240, 233), font=font(13, True))
    return image


def render_media(item, result, video, poster):
    total, fps = 48, 12
    video.parent.mkdir(parents=True, exist_ok=True)
    frame(item, result, 0, total).save(poster, format="PNG", optimize=True)
    command = [
        "ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "800x450", "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "26", "-movflags", "+faststart",
        "-pix_fmt", "yuv420p", "-y", str(video),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for number in range(total):
            process.stdin.write(frame(item, result, number, total).tobytes())
        process.stdin.close()
        errors = process.stderr.read().decode("utf-8", errors="replace")
        if process.wait() != 0:
            raise RuntimeError(f"Video encoding failed: {errors}")
    except Exception:
        if process.poll() is None:
            process.kill()
            process.wait()
        raise


def build_case(item):
    gap = item["gap"]
    return {
        "schema_version": 1,
        "synthetic": True,
        "project": item["slug"],
        "question": item["description"],
        "required_fields": ["source", "review_note", gap],
        "records": [
            {"id": "SYN-01", "metadata": {
                "source": "Fabricated training record", "review_note": "Illustrative example",
                gap: "Documented in the example",
            }},
            {"id": "SYN-02", "metadata": {
                "source": "Fabricated training record", "review_note": "Illustrative example",
                gap: None,
            }},
        ],
    }


def showcase_markdown(item, result):
    return f"""# Agent showcase: {item["title"]}

{item["description"]} This is an invented metadata example, not a scientific result.

![Illustrative 3D diagram of an input, a review agent, and a human reviewer](media/showcase-poster.png)

[Watch the silent conceptual 3D animation](media/showcase.mp4). It depicts a workflow diagram, not a molecular structure or scientific simulation.

## Reproduce the outcome

```powershell
python -m agents.showcase_agent
```

The local deterministic agent checks the two bundled synthetic records in
[`examples/evidence_case.json`](examples/evidence_case.json). Its
[saved output](examples/evidence_result.json) records {result["records_reviewed"]} reviewed records and
{result["records_with_missing_metadata"]} record needing human review for a missing `{item["gap"]}` field.
It does not call a model, access the network, perform a scientific calculation,
or make a clinical or regulatory decision.

See [AGENTS.md](AGENTS.md) for the existing operating contract and
[SKILLS.md](SKILLS.md) for the existing and new skill playbooks. {DISCLAIMER}
"""


def build_project(item, project):
    agent = project / "agents" / "showcase_agent.py"
    agent.parent.mkdir(parents=True, exist_ok=True)
    write_text(project / "agents" / "__init__.py", '"""Offline synthetic agent examples."""\n')
    shutil.copyfile(TEMPLATES / "showcase_agent.py", agent)
    shutil.copyfile(TEMPLATES / "test_showcase_agent.py", project / "tests" / "test_showcase_agent.py")
    manifest = {
        "schema_version": 1,
        "name": item["role"],
        "project": item["slug"],
        "mode": "deterministic_local",
        "input": "examples/evidence_case.json",
        "skill": "skills/evidence-handoff-review.md",
        "requires_human_review": True,
    }
    write_json(project / "agents" / "showcase_agent.json", manifest)
    write_json(project / "examples" / "evidence_case.json", build_case(item))
    run = subprocess.run(
        [sys.executable, str(agent)], cwd=project, check=True, capture_output=True,
        text=True, encoding="utf-8", timeout=15,
    )
    result = json.loads(run.stdout)
    if result["project"] != item["slug"] or result["dataset"] != "Bundled synthetic example":
        raise ValueError(f'Unexpected agent output for {item["slug"]}.')
    write_json(project / "examples" / "evidence_result.json", result)
    write_text(project / "skills" / "evidence-handoff-review.md", """# Evidence handoff review

Run `python -m agents.showcase_agent` to check the bundled synthetic records for
missing metadata. Inspect `examples/evidence_case.json` and compare the output
with `examples/evidence_result.json`. A flagged field is a documentation gap,
not a scientific conclusion. Hand the result to a human reviewer.

This deterministic demonstration uses no model, external service, real
patient data, or laboratory control. It does not execute the other skills.
""")
    skill_files = sorted((project / "skills").glob("*.md"), key=lambda path: path.name)
    skill_lines = "\n".join(f"- [{p.stem.replace('-', ' ').title()}](skills/{p.name})" for p in skill_files)
    write_text(project / "SKILLS.md", f"""# Skill index

The existing [AGENTS.md](AGENTS.md) defines the operating contract. These
playbooks are documentation for a human or compatible assistant; their
presence does not mean an autonomous runtime is running.

{skill_lines}

The evidence-handoff example is a deterministic, offline metadata check.
Bundled examples are synthetic and not validated for clinical or regulatory use.
""")
    video = ASSETS / f'{item["slug"]}.mp4'
    poster = ASSETS / f'{item["slug"]}.png'
    render_media(item, result, video, poster)
    media = project / "media"
    media.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(video, media / "showcase.mp4")
    shutil.copyfile(poster, media / "showcase-poster.png")
    write_text(project / "SHOWCASE.md", showcase_markdown(item, result))
    write_json(ASSETS / f'{item["slug"]}.json', result)
    readme = project / "README.md"
    marker = b"<!-- agent-showcase -->"
    if marker not in readme.read_bytes():
        with readme.open("ab") as stream:
            stream.write(
                b"\n\n<!-- agent-showcase -->\n## Synthetic agent showcase\n\n"
                b"See [SHOWCASE.md](SHOWCASE.md) for the reproducible metadata-review example, "
                b"conceptual animation, and [SKILLS.md](SKILLS.md) index. "
                b"The example is synthetic and not validated for clinical or regulatory use.\n"
            )
    return result


def gallery(catalog, results):
    cards = []
    for item in catalog:
        slug = html.escape(item["slug"], quote=True)
        title = html.escape(item["title"])
        role = html.escape(item["role"])
        description = html.escape(item["description"])
        gap = html.escape(item["gap"])
        result = results[item["slug"]]
        cards.append(f"""        <li class="card showcase-card" id="{slug}">
          <p class="eyebrow">Synthetic example · {role}</p>
          <h2>{title}</h2>
          <p>{description}</p>
          <figure>
            <video controls preload="none" width="800" height="450" poster="assets/showcase/{slug}.png" aria-label="{title}: conceptual agent workflow animation">
              <source src="assets/showcase/{slug}.mp4" type="video/mp4">
              <a href="assets/showcase/{slug}.mp4">Download the silent animation</a>
            </video>
            <figcaption>Silent 3D workflow illustration: synthetic input → metadata check → human review. Not a molecular model.</figcaption>
          </figure>
          <p><strong>Example outcome:</strong> {result["records_reviewed"]} synthetic records checked;
            {result["records_with_missing_metadata"]} needs review for missing <code>{gap}</code>.</p>
          <p><a href="assets/showcase/{slug}.json">View generated output (JSON)</a> ·
            <a href="https://github.com/nareshbhargava98/{slug}">Project repository</a></p>
        </li>""")
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Agent examples — Naresh Vallakati</title>
  <meta name="description" content="Synthetic agent and evidence-review examples from Naresh Vallakati's research software projects.">
  <meta name="color-scheme" content="light dark">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="styles.css">
  <script src="theme.js"></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header"><div class="container">
    <a class="brand" href="index.html">Naresh Vallakati</a>
    <nav class="nav" aria-label="Primary">
      <ul><li><a href="index.html#work">Work</a></li><li><a href="showcase.html" aria-current="page">Examples</a></li><li><a href="resume.html">Resume</a></li></ul>
      <button class="theme-toggle" type="button" data-theme-toggle hidden aria-label="Switch colour theme" aria-pressed="false">◐</button>
    </nav>
  </div></header>
  <main id="main" tabindex="-1">
    <section class="section"><div class="container">
      <div class="section-head">
        <p class="eyebrow">Research software · local prototypes</p>
        <h1>Agent examples</h1>
        <p>Ten reproducible, offline metadata-review examples show how an agent can flag a documentation gap for human review. Each uses invented data; none is a scientific finding or a clinical decision.</p>
        <p>The silent 3D animations are conceptual workflow illustrations, not molecular visualizations. The agents are deterministic programs, not autonomous language models. Repository links may not resolve until the projects are published.</p>
      </div>
      <ul class="grid showcase-grid" aria-label="Synthetic agent examples">
""" + "\n".join(cards) + """
      </ul>
    </div></section>
  </main>
  <footer class="site-footer"><div class="container"><p>© 2026 Naresh Vallakati</p><p><a href="index.html">Home</a> · <a href="resume.html">Resume</a></p></div></footer>
</body>
</html>
"""


def expected_paths(catalog, projects):
    paths = [SITE / "showcase.html"]
    for item in catalog:
        slug = item["slug"]
        project = projects / slug
        paths.extend(project.joinpath(*parts) for parts in (
            ("agents", "__init__.py"), ("agents", "showcase_agent.py"), ("agents", "showcase_agent.json"),
            ("examples", "evidence_case.json"), ("examples", "evidence_result.json"),
            ("skills", "evidence-handoff-review.md"), ("SKILLS.md",), ("SHOWCASE.md",),
            ("tests", "test_showcase_agent.py"), ("media", "showcase.mp4"), ("media", "showcase-poster.png"),
        ))
        paths.extend(ASSETS / f"{slug}{suffix}" for suffix in (".mp4", ".png", ".json"))
    return paths


def main():
    if (SITE / "journal.css").exists():
        raise SystemExit("Legacy layout only. Use tools/review_cards.py and tools/motion.py for the current portfolio.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projects", type=Path, default=SITE.parent, help="Directory containing the ten project checkouts.")
    parser.add_argument("--force", action="store_true", help="Replace previously generated showcase files.")
    args = parser.parse_args()
    projects = args.projects.resolve()
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    if len(catalog) != 10 or len({item["slug"] for item in catalog}) != 10:
        raise ValueError("The catalog must list ten distinct projects.")
    for item in catalog:
        slug = item["slug"]
        if not slug.replace("-", "").isalnum() or not (projects / slug / ".git").exists():
            raise ValueError(f"Expected a local Git checkout for {slug}.")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required to build the optional videos.")
    existing = [path for path in expected_paths(catalog, projects) if path.exists()]
    if existing and not args.force:
        raise FileExistsError(f"Generated file exists: {existing[0]}. Use --force only to replace generated files.")
    results = {}
    for item in catalog:
        results[item["slug"]] = build_project(item, projects / item["slug"])
        print(f'{item["slug"]}: synthetic agent, skills, result, image and video generated', flush=True)
    write_text(SITE / "showcase.html", gallery(catalog, results))
    print("Portfolio gallery generated.")


if __name__ == "__main__":
    main()
