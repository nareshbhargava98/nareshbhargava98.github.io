"""Extract aggregate counts from project files and recorded demo reports."""
import ast
import csv
import json
import re
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
CATALOG = json.loads((SITE / "tools/showcase_catalog.json").read_text(encoding="utf8"))


def extract(item):
    slug = item["slug"]
    root = SITE.parent / slug
    readme = (root / "README.md").read_text(encoding="utf8").split("## Demo output", 1)[1]
    sources = []

    def source(path):
        name = path.relative_to(root).as_posix()
        if name not in sources:
            sources.append(name)
        return path.read_text(encoding="utf-8-sig")

    def captured(pattern):
        sources.append("README.md · Demo output")
        return tuple(map(int, re.search(pattern, readme).groups()))

    def rows(name):
        return list(csv.DictReader(source(next(root.rglob(name))).splitlines()))

    if slug == "agentic-cancer-therapeutics":
        cohort = rows("cohort.csv")
        assert {r["event"] for r in cohort} == {"0", "1"}
        numbers = len(cohort), sum(r["event"] == "0" for r in cohort)
        text = ("Oncology", "Who was still under observation?", "Cohort records", "Censored records",
                "Count records with event = 0 in the simulated cohort.",
                "Censored observations still contribute follow-up time. Counting them as observed events would change the question.",
                "Censoring does not mean a participant remained event-free after follow-up.")
    elif slug == "clinical-trial-protocol-ai":
        numbers = captured(r"Source population \(synthetic\):\s*(\d+)\s+Eligible after all criteria:\s*(\d+)")
        assert len(rows("synthetic_population.csv")) == numbers[0]
        text = ("Clinical research", "How many met the criteria?", "Screening records", "Eligible records",
                "Compare the recorded eligibility count with the full screening file.",
                "The remaining records did not pass every check. A reviewer still needs to distinguish exclusions from missing information.",
                "Eligibility in a simulation is not a forecast of enrollment.")
    elif slug == "hts-lab-robotics-interface":
        def keys(name):
            return [(r["plate_id"], r["well"]) for r in rows(name)]
        left, right = keys("plate_map.csv"), keys("plate_readings.csv")
        assert len(left) == len(set(left)) and len(right) == len(set(right))
        numbers = len(left), len(set(left) & set(right))
        text = ("Lab informatics", "Can the two exports be joined?", "Map entries", "Matching keys",
                "Check for duplicate identifiers, then compare plate and well keys across files.",
                "The two files agree on identifiers. This removes one source of ambiguity before someone reads the report.",
                "A matching key does not establish measurement quality.")
    elif slug == "insilico-admet-screening":
        tree = ast.parse(source(root / "tests/test_metrics.py"))
        tests = [n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
        numbers = len(tests), sum(name.startswith("test_roc_") for name in tests)
        text = ("Drug discovery", "What do the metric tests cover?", "Metric test functions", "ROC test functions",
                "Count test functions with the test_roc_ prefix in the metrics module.",
                "The ROC tests cover ties, constant scores and inverted rankings. Separate checks address calibration error and invalid inputs.",
                "This describes the test inventory, not model accuracy or code coverage.")
    elif slug == "metabolic-diabetic-biotwin":
        numbers = captured(r"subjects=(\d+)\s+horizon=10 years[\s\S]*?among those crossing it: [^\n]*?\(n=(\d+)\)")
        text = ("Systems pharmacology", "Whose median is reported?", "Virtual subjects", "Threshold crossings",
                "Compare the subgroup behind the reported median with the full virtual cohort.",
                "The 8.2-year median describes only the subgroup crossing the model threshold within ten years.",
                "It is not the median time for the full cohort or a patient prognosis.")
    elif slug == "multiomics-biomarker-engine":
        total, kept = captured(r"Samples: (\d+)[\s\S]*?assignment \((\d+) subjects, model fit on 120\)")
        assert len(rows("synthetic_clinical.csv")) == total and total - kept == 120
        numbers = total, kept
        text = ("Molecular biology", "Which samples were held out?", "Simulated samples", "Held-out samples",
                "Reconcile the evaluation subset with the 120 samples used for fitting.",
                "The held-out subset is distinct from the fitting count. Reporting both makes the evaluation easier to interpret.",
                "A split within simulated data is not independent clinical validation.")
    elif slug == "neuro-target-discovery":
        counts = [len(json.loads(source(next(root.rglob(f"synthetic_{name}.json"))))[key])
                  for name, key in [("compounds", "compounds"), ("peptides", "peptides"), ("target_evidence", "targets")]]
        numbers = sum(counts), counts[2]
        text = ("Neuroscience", "Are all records the same kind?", "Entries across files", "Evidence entries",
                "Count entries by file rather than treating every row as an independent study.",
                f"The other files contain {counts[0]} compound entries and {counts[1]} peptide entries. These collections use different units.",
                "The inventory is not a count of independent studies or validated targets.")
    elif slug == "pharmacovigilance-safety-agent":
        analyzed, = captured(r"reports analysed\s*:\s*(\d+)")
        total = len(rows("case_reports.csv"))
        numbers = total, total - analyzed
        text = ("Drug safety", "Where did the report count change?", "Submitted rows", "Rows removed",
                f"Compare the original file with the {analyzed:,} reports in the deduplicated summary.",
                "The difference is a reconciliation check. A reviewer would inspect which reports were merged and why.",
                "Removed rows are not confirmed duplicates. Reporting counts cannot establish causality.")
    elif slug == "pkpd-pbpk-orchestrator":
        error = re.search(r"mass balance error\s*:\s*([\de.-]+) mg", readme)[1]
        limit = re.search(r"error < ([\de.-]+) mg", readme)[1]
        sources.append("README.md · Demo output and mass balance test specification")
        numbers = float(limit), float(error)
        text = ("Pharmacometrics", "Does the simulation balance?", "Tolerance (mg)", "Absolute error (mg)",
                "Compare the recorded mass balance error with the repository’s numerical tolerance.",
                "The reported discrepancy falls below the numerical tolerance. This checks the accounting in one simulation.",
                "A numerical check cannot establish predictive accuracy or guide dosing.")
    elif slug == "renal-toxicology-simulator":
        kept, total = captured(r"Significant genes: (\d+)/(\d+) after Benjamini-Hochberg correction")
        numbers = total, kept
        text = ("Toxicology", "What was the testing denominator?", "Tests reported", "After correction",
                "Read the corrected count alongside the number of comparisons in the report.",
                "The report gives a count after multiple-testing correction. Keeping the denominator visible prevents a raw count from standing alone.",
                "Statistical significance in synthetic data is not evidence of toxicity.")
    else:
        raise ValueError(slug)
    domain, title, base, part, method, interpretation, limit = text
    return dict(project=slug, domain=domain, title=title, baseline=base, observed=part,
                total=numbers[0], value=numbers[1], method=method, interpretation=interpretation,
                limitation=limit, sources=sources, dataset="Synthetic project data or software checks")
