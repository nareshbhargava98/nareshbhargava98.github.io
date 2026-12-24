from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
from zipfile import ZipFile
from tools.report_template import summarize


ROOT = Path(__file__).resolve().parents[1]


class GalleryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.videos = []
        self.sources = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "video":
            self.videos.append(attrs)
        elif tag == "source":
            self.sources.append(attrs)
        elif tag == "a":
            self.links.append(attrs.get("href", ""))


class ShowcaseTests(unittest.TestCase):
    def test_report_rejects_invalid_denominators_and_impossible_counts(self):
        data = {"project": "clinical-trial-protocol-ai", "sources": ["README.md"], "total": 5, "value": 3}
        for invalid in ({"total": 0}, {"value": 6}, {"value": False}, {"sources": []}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                summarize({**data, **invalid})

    def test_tolerance_is_a_strict_limit_not_a_percentage(self):
        data = {"project": "pkpd-pbpk-orchestrator", "sources": ["README.md"], "total": 1e-6, "value": 1e-6}
        result = summarize(data)
        self.assertFalse(result["below_tolerance"])
        self.assertNotIn("percent", result)

    def test_downloads_match_the_examples_readers_see(self):
        page = GalleryParser()
        page.feed((ROOT / "showcase.html").read_text(encoding="utf-8"))
        for source in page.sources:
            base = Path(source["src"]).with_suffix("")
            slug = base.name
            archive = base.with_suffix(".zip")
            self.assertIn(archive.as_posix(), page.links)
            with ZipFile(ROOT / archive) as package:
                for name, suffix in (("report-result.json", ".json"),
                                     ("report-input.json", "-input.json"),
                                     ("report-prompt.txt", "-prompt.txt")):
                    public = base.parent / (slug + suffix)
                    self.assertIn(public.as_posix(), page.links)
                    self.assertEqual(package.read(f"{slug}/examples/{name}"),
                                     (ROOT / public).read_bytes())
                self.assertIn(f"{slug}/agents/report.py", package.namelist())

    def test_gallery_media_and_results_are_local_and_traceable(self):
        catalog = json.loads((ROOT / "tools" / "showcase_catalog.json").read_text(encoding="utf-8"))
        page = GalleryParser()
        page.feed((ROOT / "showcase.html").read_text(encoding="utf-8"))
        self.assertEqual(len(page.videos), len(catalog))
        self.assertEqual(len(page.sources), len(catalog))
        for item, video, source in zip(catalog, page.videos, page.sources):
            with self.subTest(project=item["slug"]):
                slug = item["slug"]
                self.assertIn(slug, page.ids)
                self.assertIn("controls", video)
                self.assertNotIn("autoplay", video)
                self.assertEqual(video["preload"], "none")
                self.assertEqual(source["src"], f"assets/showcase/{slug}.mp4")
                self.assertEqual(video["poster"], f"assets/showcase/{slug}.png")
                self.assertEqual((ROOT / video["poster"]).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual((ROOT / source["src"]).read_bytes()[4:8], b"ftyp")
                result = json.loads((ROOT / "assets" / "showcase" / f"{slug}.json").read_text(encoding="utf-8"))
                self.assertEqual(result["project"], slug)
                data = json.loads((ROOT / f"assets/showcase/{slug}-input.json").read_text(encoding="utf-8"))
                self.assertEqual(result["sources"], data["sources"])
                self.assertTrue(result["sources"])
                self.assertEqual(result["status"], "Human review required")
                if slug == "pkpd-pbpk-orchestrator":
                    self.assertEqual(result["below_tolerance"], data["value"] < data["total"])
                else:
                    self.assertAlmostEqual(result["percent"], 100 * data["value"] / data["total"], places=2)
                for section in ("input", "output"):
                    self.assertIn(f"assets/showcase/{slug}.html#{section}", page.links)
                self.assertIn(f"assets/showcase/{slug}.json", page.links)

    def test_homepage_links_to_the_gallery(self):
        home = GalleryParser()
        home.feed((ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn("showcase.html", home.links)


if __name__ == "__main__":
    unittest.main()
