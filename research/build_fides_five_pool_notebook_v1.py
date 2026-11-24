"""Build a mentor-facing notebook and HTML from independently checked FIDES tables."""

from __future__ import annotations

import base64
import csv
import hashlib
import json
from pathlib import Path

import nbformat as nbf
from nbconvert import HTMLExporter


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks/FIDES_FIVE_POOL_PAPER_RESULTS_2026-11-25.ipynb"
HTML = ROOT / "results/mentor_review_2026-11-25/FIDES_FIVE_POOL_PAPER_RESULTS.html"
FIGURE = ROOT / "paper/figures/fides_five_field_curves_v1.png"
FUSION = ROOT / "results/fides_strc_afc_fusion_v1"
COHORTS = (
    ("High Sierras", "HSN", 100, 21, ROOT / "results/hsn_external_v1", None),
    ("Central European Birds", "CEB", 147, 58, ROOT / "results/ceb_external_v1", None),
    ("WABAD 2024", "WABAD2024", 60, 33, ROOT / "results/wabad2024_external_v1", "ALL60"),
    ("WABAD new sites", "WABAD2023", 180, 60, ROOT / "results/wabad2023_fusion_v1", "ALL180"),
    ("A2O Australia", "A2O", 156, 157, ROOT / "results/a2o_fusion_v1", "ALL156"),
)
HYBRID = "fides_hybrid_semantic_acoustic_50_50_per_byte"
PREDICTED = "predicted_species_coverage_per_byte"
SMALLEST = "smallest_first"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verified(directory: Path) -> list[dict[str, str]]:
    check = json.loads((directory / "verification.json").read_text(encoding="utf-8"))
    if check["status"] != "passed" or check["metrics_sha256"] != sha(directory / "metrics.csv"):
        raise RuntimeError(f"Unverified result table: {directory}")
    return read(directory / "metrics.csv")


def one(rows: list[dict[str, str]], policy: str, cap: int,
        pool: str | None = None, cohort: str | None = None) -> dict[str, str]:
    found = [r for r in rows if r["policy"] == policy and int(r["budget_percent"]) == cap
             and (pool is None or r.get("pool") == pool)
             and (cohort is None or r.get("cohort") == cohort)
             and (not r.get("seed") or r["seed"] == "0")]
    if len(found) != 1:
        raise RuntimeError(f"Missing/duplicate metric: {policy}/{cap}/{pool}/{cohort}")
    return found[0]


def md(source: str):
    return nbf.v4.new_markdown_cell(source.strip())


def code(source: str, markdown_output: str):
    cell = nbf.v4.new_code_cell(source.strip())
    cell.execution_count = None
    cell.outputs = [nbf.v4.new_output("display_data", data={"text/markdown": markdown_output})]
    return cell


def main() -> None:
    fusion = verified(FUSION)
    tables = {name: verified(directory) for name, _, _, _, directory, _ in COHORTS}
    figure_record = json.loads((FIGURE.with_name("fides_five_field_curves_v1_provenance.json"))
                               .read_text(encoding="utf-8"))
    if figure_record["status"] != "derived_from_independently_verified_tables" or \
            figure_record["png_sha256"] != sha(FIGURE):
        raise RuntimeError("Five-pool figure provenance differs")
    paper_check = json.loads((ROOT / "paper/MANUSCRIPT_DRAFT_V5_TABLE_VERIFICATION.json")
                             .read_text(encoding="utf-8"))
    if paper_check["status"] != "passed" or paper_check["numeric_cells_checked"] != 54:
        raise RuntimeError("Paper headline table has not passed verification")

    check_lines = ["| Field pool | Files | Expert species | Independent check |",
                   "|---|---:|---:|---|"]
    for name, _, files, species, _, _ in COHORTS:
        check_lines.append(f"| {name} | {files} | {species} | passed; metric SHA-256 matched |")
    checks = "\n".join(check_lines)

    comparison = ["| Field pool | Byte cap | Fixed hybrid AFC | Predicted coverage | Smallest first |",
                  "|---|---:|---:|---:|---:|"]
    for name, cohort, _, species, _, pool in COHORTS:
        for cap in (5, 10):
            values = []
            for policy in (HYBRID, PREDICTED, SMALLEST):
                source = fusion if cohort in {"HSN", "CEB", "WABAD2024"} and policy == HYBRID else tables[name]
                row = one(source, policy, cap, pool=pool,
                          cohort=cohort if source is fusion else None)
                values.append(f"{row['named_species_represented']}/{species}")
            comparison.append(f"| {name} | {cap}% | " + " | ".join(values) + " |")
    comparison_text = "\n".join(comparison)

    a2o = tables["A2O Australia"]
    caps = [0, 1, 2, 5, 10, 25, 50, 75, 100]
    full = ["| Byte cap | Hybrid AFC | Predicted coverage | Acoustic | Confidence first | Smallest first | Site AFC |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    for cap in caps:
        values = [one(a2o, policy, cap, pool="ALL156")["named_species_represented"] for policy in
                  (HYBRID, PREDICTED, "acoustic_facility_per_byte", "confidence_first",
                   SMALLEST, "site_proportional_hybrid_50_50_per_byte")]
        full.append(f"| {cap}% | " + " | ".join(values) + " |")
    full_text = "\n".join(full)

    cells = [
        md("""
# FIDES: five-pool paper results for mentor review

**Saved, independently checked results; 25 November 2026.** The current paper studies which complete bird recordings to upload under the same byte allowance. This notebook reads saved result tables and the figure; it does not run BirdNET or change the original data. The five pools come from **four separately released sources** because both WABAD cohorts share one source.
"""),
        md("""
## 1. How this connects to the previous FIDES slides

The original slides proposed **Edge recorder → fog STRC → BirdNET/SNS → AFC → cloud**. In the tested offline part, exact SHA-256 STRC removes only identical original bytes, BirdNET predicts likely species, an unlabeled acoustic summary measures resemblance, and AFC ranks whole files within a compressed-byte cap. Expert annotations are read only after those files are chosen. The workstation stands in for the fog decision computer; no radio link or fog hardware is measured. The old slide's 161-example STRC and 43-of-56 AFC claims remain unreproduced.
"""),
        md("## 2. Evidence check"),
        code("""
import csv, hashlib, json
from pathlib import Path
from IPython.display import Markdown, Image, display
ROOT=Path.cwd()
if not (ROOT/'results').is_dir(): ROOT=ROOT.parent
assert (ROOT/'results').is_dir(), 'Open from the repository or notebooks directory.'
items=[('High Sierras','hsn_external_v1',100,21),('Central European Birds','ceb_external_v1',147,58),
       ('WABAD 2024','wabad2024_external_v1',60,33),('WABAD new sites','wabad2023_fusion_v1',180,60),
       ('A2O Australia','a2o_fusion_v1',156,157)]
lines=['| Field pool | Files | Expert species | Independent check |','|---|---:|---:|---|']
for name,folder,files,species in items:
    base=ROOT/'results'/folder
    check=json.loads((base/'verification.json').read_text())
    assert check['status']=='passed'
    assert check['metrics_sha256']==hashlib.sha256((base/'metrics.csv').read_bytes()).hexdigest()
    lines.append(f'| {name} | {files} | {species} | passed; metric SHA-256 matched |')
display(Markdown('\\n'.join(lines)))
""", checks),
        md("""
## 3. Main comparison at the same 5% and 10% byte caps

Each pool has its **own** original-byte and expert-species denominator. The High Sierras, CEB and WABAD 2024 hybrid results are exploratory because those sources had been inspected before the hybrid was fixed. The WABAD new-site test and A2O separate-source test used frozen rules. The cap restricts the most bytes that may be uploaded; it does not guarantee a selector will use every byte.
"""),
        code("""
import runpy
b=runpy.run_path(str(ROOT/'research/build_fides_five_pool_notebook_v1.py'))
fusion=b['verified'](b['FUSION'])
lines=['| Field pool | Byte cap | Fixed hybrid AFC | Predicted coverage | Smallest first |',
       '|---|---:|---:|---:|---:|']
for name,cohort,_,species,directory,pool in b['COHORTS']:
    table=b['verified'](directory)
    for cap in (5,10):
        values=[]
        for policy in (b['HYBRID'],b['PREDICTED'],b['SMALLEST']):
            source=fusion if cohort in {'HSN','CEB','WABAD2024'} and policy==b['HYBRID'] else table
            r=b['one'](source,policy,cap,pool=pool,cohort=cohort if source is fusion else None)
            values.append(f"{r['named_species_represented']}/{species}")
        lines.append(f'| {name} | {cap}% | '+' | '.join(values)+' |')
display(Markdown('\\n'.join(lines)))
""", comparison_text),
        md("""
**A2O example:** At 5%, prediction-only kept **64/157** expert species and the fixed hybrid **62/157**. At 10%, the hybrid kept **83/157** and prediction-only **75/157**. Both methods obeyed the same original-FLAC-byte cap. The older 0.65-confidence/0.35-SNS AFC kept only **12/157** and **19/157** at these caps. A2O exact-copy STRC removed **zero** original files; the large reduction in possible upload bytes comes from the cap.
"""),
        md("## 4. A2O across all nine planned caps"),
        code("""
rows=b['verified'](ROOT/'results/a2o_fusion_v1')
policies=[b['HYBRID'],b['PREDICTED'],'acoustic_facility_per_byte','confidence_first',
          b['SMALLEST'],'site_proportional_hybrid_50_50_per_byte']
lines=['| Byte cap | Hybrid AFC | Predicted coverage | Acoustic | Confidence first | Smallest first | Site AFC |',
       '|---:|---:|---:|---:|---:|---:|---:|']
for cap in [0,1,2,5,10,25,50,75,100]:
    values=[b['one'](rows,p,cap,pool='ALL156')['named_species_represented'] for p in policies]
    lines.append(f'| {cap}% | '+' | '.join(values)+' |')
display(Markdown('\\n'.join(lines)))
""", full_text),
        md("""
The ten-site allocation wastes much of the 5% cap because each site receives a separate small allowance and leftover bytes cannot move across sites. At 5% it used only 25.6 million of the permitted 48.6 million bytes and kept 7 species. This is a documented failure of that secondary rule, not a reason to hide it. The [full A2O findings](../research/A2O_INDEPENDENT_FINDINGS_V1.md) give actual bytes for every main policy.
"""),
        md("## 5. All five field pools"),
        nbf.v4.new_code_cell("display(Image(filename=str(ROOT/'paper/figures/fides_five_field_curves_v1.png')))"),
        md("""
## 6. Paper motive, contribution and limits

**Working title:** *FIDES: Auditing Fog-Side Bird Soundscape Selection Under Upload Byte Budgets*.

**Motive:** A field recorder may collect more original audio than a limited uplink can send. The fog computer must decide which complete files preserve the most expert-documented bird species within an upload allowance. We shifted from the original broad FIDES system claim because the 161-example and 43-of-56 slide results could not be reproduced, near-duplicate deletion failed held-out safety checks, acoustic SNS is not verified biological rarity, and no measured 50-sensor fog network exists. The paper tests the narrower question directly with real annotated recordings.

**Contribution:** A safe exact-copy audit and a fixed, reproducible AFC comparison across five pools/four released sources under equal original-byte caps, including budget-dependent wins and losses. It is an empirical result, not a new optimizer theorem or a universally best policy.

**Why no Unity/network simulation is required:** The paper's endpoint is expert-documented species retained in selected real files, and its cost is their actual compressed bytes. A simulation would be required for claims about radio delay, delivery, energy, online adaptation or many-sensor scale. This paper makes none of those claims. A2O's released source is independent of the other collections, but its 2019–2023 recordings are not proven absent from BirdNET's training audio.

See the [v5 draft](../paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md), [architecture/pivot note](../paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md), and [complete A2O audit](../research/A2O_INDEPENDENT_FINDINGS_V1.md).
"""),
    ]
    image_cell = next(c for c in cells if c.cell_type == "code" and "display(Image(" in c.source)
    image_cell.outputs = [nbf.v4.new_output("display_data", data={
        "image/png": base64.b64encode(FIGURE.read_bytes()).decode("ascii")})]
    image_cell.execution_count = None
    for index, cell in enumerate(cells):
        cell.id = f"fides-five-pool-{index:02d}"
    notebook = nbf.v4.new_notebook(cells=cells, metadata={
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "fides": {"purpose": "pre-rendered mentor review of five verified field pools",
                  "built_by": "research/build_fides_five_pool_notebook_v1.py",
                  "figure_sha256": sha(FIGURE), "paper_table_sha256": paper_check["manuscript_sha256"]},
    })
    nbf.validate(notebook)
    NOTEBOOK.write_bytes((nbf.writes(notebook, version=4) + "\n").encode("utf-8"))
    HTML.parent.mkdir(parents=True, exist_ok=True)
    html, _ = HTMLExporter(exclude_input=True).from_notebook_node(notebook)
    html = html.replace('href="../paper/', 'href="../../paper/')
    html = html.replace('href="../research/', 'href="../../research/')
    HTML.write_text(html, encoding="utf-8", newline="\n")
    print(f"Wrote {NOTEBOOK}")
    print(f"Wrote {HTML}")


if __name__ == "__main__":
    main()
