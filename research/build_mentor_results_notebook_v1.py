"""Build a pre-rendered, read-only mentor notebook from verified saved FIDES results."""

from __future__ import annotations

import base64
import csv
import hashlib
import json
from pathlib import Path

import nbformat as nbf
from nbconvert import HTMLExporter


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "notebooks/FIDES_MENTOR_RESULTS_2026-11-20.ipynb"
HTML_OUTPUT = ROOT / "results/mentor_review_2026-11-20/FIDES_MENTOR_RESULTS.html"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def markdown_output(body: str):
    return nbf.v4.new_output("display_data", data={"text/markdown": body})


def saved_outputs():
    field = [
        ("High Sierras", "hsn_external_v1", 21, None),
        ("Central European Birds", "ceb_external_v1", 58, None),
        ("WABAD 2024, two sites", "wabad2024_external_v1", 33, "ALL60"),
    ]
    source: dict[str, list[dict[str, str]]] = {}
    checks = ["| Collection | Files | Expert species | Independent check |",
              "|---|---:|---:|---|"]
    for name, folder, denom, pool in field:
        base = ROOT / "results" / folder
        metric_path = base / "metrics.csv"
        record = json.loads((base / "verification.json").read_text(encoding="utf-8"))
        digest = hashlib.sha256(metric_path.read_bytes()).hexdigest()
        assert record["status"] == "passed" and digest == record["metrics_sha256"]
        selected = [r for r in rows(metric_path) if pool is None or r["pool"] == pool]
        assert all(int(r["named_species_denominator"]) == denom for r in selected)
        source[name] = selected
        checks.append(f"| {name} | {selected[0]['candidate_files']} | {denom} | passed; metrics hash matches |")

    policies = ["predicted_species_coverage_per_byte", "smallest_first",
                "confidence_first", "acoustic_facility_per_byte"]
    result = ["| Collection | Cap | Coverage | Smallest | Confidence | Acoustic | Random mean* |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name, _, denom, _ in field:
        source_rows = source[name]
        for cap in (5, 10):
            counts = []
            for policy in policies:
                match = [r for r in source_rows if r["policy"] == policy
                         and int(r["budget_percent"]) == cap]
                assert len(match) == 1
                counts.append(f"{match[0]['named_species_represented']}/{denom}")
            random = [r for r in source_rows if r["policy"] == "random"
                      and int(r["budget_percent"]) == cap]
            assert len(random) == 100
            mean = sum(int(r["named_species_represented"]) for r in random) / 100
            result.append(f"| {name} | {cap}% | " + " | ".join(counts)
                          + f" | {mean:.2f}/{denom} |")
    result.append("\n*Random mean comes from 100 fixed file orders on the same recordings. It is not a confidence interval for new field sites.*")

    figure_outputs = []
    for caption, relative in [
        ("High Sierras: 100 FLAC files, 21 expert species", "results/hsn_external_v1/hsn_budget_low.png"),
        ("Central European Birds: 147 FLAC files, 58 expert species", "results/ceb_external_v1/ceb_budget_low.png"),
        ("WABAD 2024: 60 WAV files, 33 expert species across two sites", "results/wabad2024_external_v1/wabad_budget_low.png"),
    ]:
        image = ROOT / relative
        assert image.is_file()
        figure_outputs.append(markdown_output("### " + caption))
        figure_outputs.append(nbf.v4.new_output(
            "display_data", data={"image/png": base64.b64encode(image.read_bytes()).decode("ascii")}))

    integrated_dir = ROOT / "results/fides_integrated_150_v1"
    assert json.loads((integrated_dir / "verification.json").read_text(encoding="utf-8"))["status"] == "passed"
    integrated = rows(integrated_dir / "metrics.csv")
    curated = rows(ROOT / "results/birdnet_budget_150_v1/metrics.csv")
    curated += rows(ROOT / "results/pilot_budget_v1/metrics.csv")
    curated_table = ["| 150-file OGG cap | Original AFC | Predicted-label coverage | Smallest-first | Exact hash removals |",
                     "|---|---:|---:|---:|---:|"]
    for cap in (5, 10):
        afc = next(r for r in integrated if int(r["budget_percent"]) == cap)
        def count(policy: str) -> str:
            match = [r for r in curated if r["policy"] == policy
                     and int(r["budget_percent"]) == cap]
            assert len(match) == 1
            return match[0]["species_represented"]
        curated_table.append(
            f"| {cap}% | {afc['metadata_species_represented']}/14 | "
            f"{count('predicted_species_coverage_per_byte')}/14 | "
            f"{count('smallest_first')}/14 | {afc['strc_exact_removed']}/150 |")

    sim_dir = ROOT / "results/fog_sim_5_v1"
    assert json.loads((sim_dir / "verification.json").read_text(encoding="utf-8"))["status"] == "passed"
    full = [r for r in rows(sim_dir / "metrics.csv") if r["policy"] == "full_transmission"
            and int(r["byte_cap_percent"]) == 100]
    assert len(full) == 2
    off = next(r for r in full if r["strc_exact_enabled"] == "False")
    on = next(r for r in full if r["strc_exact_enabled"] == "True")
    reduction = int(off["modeled_cloud_upload_bytes"]) - int(on["modeled_cloud_upload_bytes"])
    sim_text = (
        f"**Synthetic illustration only:** 21 constructed observations from 20 source recordings; "
        f"modeled upload is {int(off['modeled_cloud_upload_bytes']):,} bytes without exact hashing "
        f"and {int(on['modeled_cloud_upload_bytes']):,} bytes with it. "
        f"That is {reduction:,} fewer **modeled** bytes. Both retain "
        f"{on['unique_source_recordings_delivered']} source recordings and "
        f"{on['metadata_species_represented']} metadata species. No real network was measured."
    )
    assert reduction == 190268
    return [
        [markdown_output("\n".join(checks))],
        [markdown_output("\n".join(result))],
        figure_outputs,
        [markdown_output("\n".join(curated_table))],
        [markdown_output(sim_text)],
    ]


def main() -> None:
    cells = [
        md("""
# FIDES: results you can show your mentor

**Read-only review notebook, 20 November 2026.** This opens with saved output already visible. **Run All** only reads versioned result tables and figures; it does not download audio, run BirdNET, change notebooks, or create a new experiment. All numbers below come from independently verified saved experiments. Present the three field collections **separately**.

**One-sentence message:** We tested which complete bird recordings to upload when only a small number of original audio bytes can be sent, and counted how many expert-documented species remained in the chosen files.
"""),
        md("""
## 1. What was the original FIDES idea?

The first idea was a whole **Edge → Fog → Cloud** system. Sensors record audio; a fog computer checks for repeats (**STRC**), runs pretrained bird recognition (**BirdNET**), scores acoustic difference (**SNS**), and chooses files under a byte limit (**AFC**). The cloud receives the chosen audio.

We built and checked an **offline** version of the stage sequence on 150 recordings. We also built a small **synthetic** five-sensor queue illustration. We have **not** measured a deployed fog network. The old presentation's 161-example STRC accuracy and 50-sensor claims are not reproducible from the supplied artifacts, so they are not paper results.

**What changed:** The paper now asks one question we can score against independent expert labels: **which complete recordings preserve the most documented bird species under the same byte allowance?**
"""),
        md("""
## 2. First check the evidence

These checks compare each saved metric file with its independent verifier record. A **passed** status means the saved selections and expert-label counts were independently reconstructed. It does **not** mean a real network was tested.
"""),
        code("""
import csv, hashlib, json
from pathlib import Path
from IPython.display import Markdown, Image, display

ROOT = Path.cwd()
if not (ROOT / 'results').is_dir():
    ROOT = ROOT.parent
assert (ROOT / 'results').is_dir(), 'Open this notebook from the FIDES repository.'

FIELD = [
    ('High Sierras', 'hsn_external_v1', 21, None),
    ('Central European Birds', 'ceb_external_v1', 58, None),
    ('WABAD 2024, two sites', 'wabad2024_external_v1', 33, 'ALL60'),
]
saved = {}
check_lines = ['| Collection | Files | Expert species | Independent check |',
               '|---|---:|---:|---|']
for name, folder, denominator, pool in FIELD:
    base = ROOT / 'results' / folder
    metric_path = base / 'metrics.csv'
    record = json.loads((base / 'verification.json').read_text(encoding='utf-8'))
    digest = hashlib.sha256(metric_path.read_bytes()).hexdigest()
    assert record['status'] == 'passed' and digest == record['metrics_sha256'], name
    with metric_path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    pool_rows = [r for r in rows if pool is None or r['pool'] == pool]
    files = int(pool_rows[0]['candidate_files'])
    assert all(int(r['named_species_denominator']) == denominator for r in pool_rows)
    saved[name] = pool_rows
    check_lines.append(f'| {name} | {files} | {denominator} | passed; metrics hash matches |')
display(Markdown('\\n'.join(check_lines)))
"""),
        md("""
## 3. What does “5% byte budget” mean?

Imagine the original files would require 100 MB to upload. A **5% cap** lets every method choose whole files totaling **at most 5 MB**. This is a limit on upload size, not a claim that we compressed the files or measured a real wireless link. Different methods may use slightly different amounts below the limit because the next whole file may not fit.

We compare four easy-to-understand choices:

- **Smallest-first:** upload small files first.
- **Confidence-first:** upload files with the strongest BirdNET score first.
- **Acoustic facility:** favor files that represent different sound patterns; this uses no expert species labels.
- **Predicted-label coverage:** favor files that add new BirdNET-predicted labels, divided by file bytes. BirdNET predictions guide the choice; **expert annotations judge the result afterward**.

The original FIDES confidence-plus-SNS heuristic is also in the saved full comparison; the table below highlights the clearest mentor-facing baselines.
"""),
        md("""
## 4. Main results: expert species retained

Each entry is **number of expert-documented species still present in the uploaded files**. The denominator is the total expert-documented species in that collection. We do **not** add species across collections because the files, formats and annotations differ.
"""),
        code("""
POLICIES = [
    ('predicted_species_coverage_per_byte', 'Coverage'),
    ('smallest_first', 'Smallest'),
    ('confidence_first', 'Confidence'),
    ('acoustic_facility_per_byte', 'Acoustic'),
]
lines = ['| Collection | Cap | Coverage | Smallest | Confidence | Acoustic | Random mean* |',
         '|---|---:|---:|---:|---:|---:|---:|']
for name, _, denominator, _ in FIELD:
    rows = saved[name]
    for cap in (5, 10):
        entries = []
        for policy, _ in POLICIES:
            matches = [r for r in rows if r['policy'] == policy and int(r['budget_percent']) == cap]
            assert len(matches) == 1
            entries.append(f"{matches[0]['named_species_represented']}/{denominator}")
        random_rows = [r for r in rows if r['policy'] == 'random' and int(r['budget_percent']) == cap]
        assert len(random_rows) == 100
        random_mean = sum(int(r['named_species_represented']) for r in random_rows) / 100
        lines.append(f"| {name} | {cap}% | " + ' | '.join(entries) +
                     f' | {random_mean:.2f}/{denominator} |')
display(Markdown('\\n'.join(lines)))
display(Markdown('*Random mean comes from 100 fixed file orders on the same recordings. It is not a confidence interval for new field sites.*'))
"""),
        md("""
**What to say aloud:** “At 5% of the original audio bytes, our coverage rule kept 12 of 21 known species in High Sierras, while choosing the smallest files kept 5. On Central European Birds it kept 29 of 58 versus 11 for smallest-first, **but** confidence-first kept 31. On the 2024 WABAD recordings, an acoustic rule did best: 14 of 33 versus 12 for coverage. So the best rule depends on the collection and byte limit.”

**Important WABAD detail:** All 60 WAV files have exactly the same byte size. “Smallest-first” then becomes filename order, and filenames group sites. Compare with confidence, acoustic and random as well. At 10%, coverage kept 16/33 while confidence kept 18/33 and acoustic kept 19/33. We keep this negative result in the paper.
"""),
        md("""
## 5. Show the saved figures

These figures come from the saved verified metric tables. The dashed random band is from fixed random file orders, not uncertainty about future locations. Point to the 5% and 10% columns first.
"""),
        code("""
for caption, relative in [
    ('High Sierras: 100 FLAC files, 21 expert species', 'results/hsn_external_v1/hsn_budget_low.png'),
    ('Central European Birds: 147 FLAC files, 58 expert species', 'results/ceb_external_v1/ceb_budget_low.png'),
    ('WABAD 2024: 60 WAV files, 33 expert species across two sites', 'results/wabad2024_external_v1/wabad_budget_low.png'),
]:
    image_path = ROOT / relative
    assert image_path.is_file(), image_path
    display(Markdown('### ' + caption))
    display(Image(filename=str(image_path)))
"""),
        md("""
## 6. How this connects to the original STRC → BirdNET → SNS → AFC slides

The old slides described **the system components**. We reconstructed an offline sequence on the separate **150-file OGG subset**: SHA-256 exact-file check → pinned pretrained BirdNET → acoustic SNS score → the original fixed AFC score per byte. All 150 files passed validation; exact hashing found **zero** duplicate originals. The near-similarity STRC threshold was **disabled** after separate grouped tests failed its predeclared safety/recall checks. SNS is a measure of sound difference, **not proof that a species is rare**.

At a 5% original OGG byte cap, the original AFC rule kept 11 of 14 **metadata primary species**. The newer predicted-label coverage rule kept 13/14, and smallest-first kept 12/14. This supports an arithmetic implementation of the original stages, but it is **not** the three field-collection paper endpoint or a deployed fog result.
"""),
        code("""
integrated_dir = ROOT / 'results/fides_integrated_150_v1'
assert json.loads((integrated_dir / 'verification.json').read_text(encoding='utf-8'))['status'] == 'passed'
with (integrated_dir / 'metrics.csv').open(encoding='utf-8-sig', newline='') as stream:
    integrated = list(csv.DictReader(stream))
with (ROOT / 'results/birdnet_budget_150_v1/metrics.csv').open(encoding='utf-8-sig', newline='') as stream:
    curated = list(csv.DictReader(stream))
with (ROOT / 'results/pilot_budget_v1/metrics.csv').open(encoding='utf-8-sig', newline='') as stream:
    curated += list(csv.DictReader(stream))
lines = ['| 150-file OGG cap | Original AFC | Predicted-label coverage | Smallest-first | Exact hash removals |',
         '|---|---:|---:|---:|---:|']
for cap in (5, 10):
    afc = next(r for r in integrated if int(r['budget_percent']) == cap)
    def count(policy):
        matches = [r for r in curated if r['policy'] == policy and int(r['budget_percent']) == cap]
        assert len(matches) == 1
        return matches[0]['species_represented']
    lines.append(f"| {cap}% | {afc['metadata_species_represented']}/14 | "
                 f"{count('predicted_species_coverage_per_byte')}/14 | {count('smallest_first')}/14 | "
                 f"{afc['strc_exact_removed']}/150 |")
display(Markdown('\\n'.join(lines)))
"""),
        md("""
## 7. Is simulation required for this paper?

**For the paper we are writing now: no full network or Unity simulation is required.** The current question is “Which already-recorded files should we upload under the same byte limit?” We answer it by selecting files in Python and checking what expert-labeled species those files contain. The source audio, byte sizes, choices and expert annotations are enough to test **that** question.

A simulation answers **different** questions: how long uploads take, what happens if a link drops packets, how much energy a fog device uses, or whether 50 sensors can send data at once. We cannot turn the offline species results into those network claims. We do have a tiny deterministic Python queue illustration with **five invented sensor IDs and one constructed exact repeat**. It demonstrates accounting, not a measured forest deployment. Unity can display a saved run later, but visuals cannot make the numbers more valid.

**If the mentor asks for a full fog-system paper**, then we would need real fog compute/runtime measurements, real or well-defined network conditions, and true same-event multi-sensor labels. That is a larger future study.
"""),
        code("""
sim_dir = ROOT / 'results/fog_sim_5_v1'
assert json.loads((sim_dir / 'verification.json').read_text(encoding='utf-8'))['status'] == 'passed'
with (sim_dir / 'metrics.csv').open(encoding='utf-8-sig', newline='') as stream:
    sim = list(csv.DictReader(stream))
full = [r for r in sim if r['policy'] == 'full_transmission' and int(r['byte_cap_percent']) == 100]
assert len(full) == 2
off = next(r for r in full if r['strc_exact_enabled'] == 'False')
on = next(r for r in full if r['strc_exact_enabled'] == 'True')
saved_bytes = int(off['modeled_cloud_upload_bytes']) - int(on['modeled_cloud_upload_bytes'])
display(Markdown(
    f"**Synthetic illustration only:** 21 constructed observations from 20 source recordings; "
    f"modeled upload is {int(off['modeled_cloud_upload_bytes']):,} bytes without exact hashing "
    f"and {int(on['modeled_cloud_upload_bytes']):,} bytes with it. "
    f"That is {saved_bytes:,} fewer **modeled** bytes. Both retain "
    f"{on['unique_source_recordings_delivered']} source recordings and "
    f"{on['metadata_species_represented']} metadata species. No real network was measured."
))
"""),
        md("""
## 8. The honest publication message and next steps

**What is promising:** On High Sierras and CEB at tight caps, coverage can keep more expert-documented species than simply choosing small files. The exact byte-budget comparison and independent expert scoring are the paper's strongest evidence.

**What we must report:** Confidence-first wins on CEB at 5% and some larger caps. Acoustic facility wins on WABAD at 5% and 10%. BirdNET's scientific-name list exactly matches only 18/33 WABAD reference names as strings; this may matter, but it is not a proven explanation. No two-site result proves broad geographic generalization. We did not validate biological SNS novelty, real cross-sensor STRC, real fog performance or a 50-node network.

**What to do next if time is short:** (1) choose a conference that accepts an empirical ecoacoustic/edge-selection paper, (2) finalize authors, figures, citations and source licenses, (3) check the paper from a fresh clone, and only then (4) consider one preregistered vocabulary or site sensitivity analysis. A full simulation is useful only if we change the claim to a measured **system** study.

**Suggested final sentence to the mentor:** “We now have a verified offline comparison of upload policies on three annotated field collections. It shows both where predicted-label coverage helps and where it fails. We propose a paper about species information retained per byte; the broader fog network and Unity demonstration remain future engineering work.”

Full evidence: `paper/MANUSCRIPT_DRAFT_V3.md`, `paper/ALL_CAP_RESULTS_V1.md`, and the three field folders in `results/`. The historical slide claims remain separately audited in `RESULTS_AUDIT.md`.
"""),
    ]

    for index, cell in enumerate(cells):
        cell.id = f"fides-mentor-{index:02d}"
    notebook = nbf.v4.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
            "fides": {
                "purpose": "mentor review of already verified saved evidence",
                "source": "results/*/metrics.csv and verification.json",
                "built_by": "research/build_mentor_results_notebook_v1.py",
            },
        },
    )
    outputs = saved_outputs()
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    assert len(code_cells) == len(outputs)
    for cell, result in zip(code_cells, outputs):
        cell.execution_count = None
        cell.outputs = result
    nbf.validate(notebook)
    OUTPUT.write_bytes((nbf.writes(notebook, version=4) + "\n").encode("utf-8"))
    HTML_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    html, _ = HTMLExporter(exclude_input=True).from_notebook_node(notebook)
    HTML_OUTPUT.write_bytes(html.encode("utf-8"))
    print(f"Wrote pre-rendered mentor notebook from verified tables: {OUTPUT}")
    print(f"Wrote browser-ready mentor report: {HTML_OUTPUT}")


if __name__ == "__main__":
    main()
