"""Build a pre-rendered mentor notebook and HTML from verified FIDES fusion tables."""

from __future__ import annotations

import base64
import csv
import hashlib
import json
from pathlib import Path

import nbformat as nbf
from nbconvert import HTMLExporter


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks/FIDES_STRC_AFC_PAPER_RESULTS_2026-11-24.ipynb"
HTML = ROOT / "results/mentor_review_2026-11-24/FIDES_STRC_AFC_PAPER_RESULTS.html"
FIGURE = ROOT / "paper/figures/fides_four_field_curves_v1.png"
COHORTS = (
    ("High Sierras", "HSN", 21, ROOT / "results/hsn_external_v1", None),
    ("Central European Birds", "CEB", 58, ROOT / "results/ceb_external_v1", None),
    ("WABAD 2024", "WABAD2024", 33, ROOT / "results/wabad2024_external_v1", "ALL60"),
    ("WABAD new sites", "WABAD2023", 60, ROOT / "results/wabad2023_fusion_v1", "ALL180"),
)
FUSION = ROOT / "results/fides_strc_afc_fusion_v1"
HYBRID = "fides_hybrid_semantic_acoustic_50_50_per_byte"
SITE = "site_proportional_hybrid_50_50_per_byte"


def md(value):
    return nbf.v4.new_markdown_cell(value.strip())


def code(value, output=None):
    cell = nbf.v4.new_code_cell(value.strip())
    cell.execution_count = None
    if output is not None:
        cell.outputs = [nbf.v4.new_output("display_data", data={"text/markdown": output})]
    return cell


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verified_table(directory):
    record = json.loads((directory / "verification.json").read_text(encoding="utf-8"))
    if record["status"] != "passed" or record["metrics_sha256"] != sha(directory / "metrics.csv"):
        raise RuntimeError(f"Unverified source table: {directory}")
    return rows(directory / "metrics.csv")


def one(table, policy, cap, pool=None, cohort=None):
    match = [r for r in table if r["policy"] == policy and int(r["budget_percent"]) == cap
             and (pool is None or r.get("pool") == pool)
             and (cohort is None or r.get("cohort") == cohort)
             and (not r.get("seed") or r["seed"] == "0")]
    if len(match) != 1:
        raise RuntimeError(f"Missing/duplicate result: {policy}/{cap}/{pool}/{cohort}")
    return match[0]


def main():
    fusion = verified_table(FUSION)
    tables = {name: verified_table(path) for name, _, _, path, _ in COHORTS}
    check_lines = ["| Field pool | Files | Expert species | Verification |",
                   "|---|---:|---:|---|"]
    for name, _, denom, path, pool in COHORTS:
        values = [r for r in tables[name] if pool is None or r.get("pool") == pool]
        if not values or any(int(r["named_species_denominator"]) != denom for r in values):
            raise RuntimeError(f"Denominator differs: {name}")
        check_lines.append(f"| {name} | {values[0]['candidate_files']} | {denom} | passed; metric hash checked |")
    checks = "\n".join(check_lines)

    comparison = ["| Pool | Cap | Hybrid AFC | Predicted coverage | Acoustic | Confidence | Smallest | Site AFC* |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, cohort, denom, _, pool in COHORTS:
        baseline = tables[name]
        for cap in (5, 10):
            values = []
            for policy in (HYBRID, "predicted_species_coverage_per_byte",
                           "acoustic_facility_per_byte", "confidence_first", "smallest_first"):
                source = baseline if cohort == "WABAD2023" or policy != HYBRID else fusion
                result = one(source, policy, cap, pool=pool if cohort.startswith("WABAD") else None,
                             cohort=cohort if source is fusion else None)
                values.append(f"{result['named_species_represented']}/{denom}")
            site_value = (f"{one(baseline, SITE, cap, pool='ALL180')['named_species_represented']}/{denom}"
                          if cohort == "WABAD2023" else "—")
            comparison.append(f"| {name} | {cap}% | " + " | ".join(values) + f" | {site_value} |")
    comparison.append("\n*Site AFC is a prespecified secondary policy on the combined 180-file WABAD pool only. All values are expert species retained under the same within-pool original-byte cap; actual selected bytes can differ.*")
    comparison_text = "\n".join(comparison)

    new = tables["WABAD new sites"]
    full = ["| Cap | Hybrid | Site AFC | Predicted coverage | Acoustic | Confidence | Smallest |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    for cap in (0, 1, 2, 5, 10, 25, 50, 75, 100):
        values = [one(new, p, cap, pool="ALL180")["named_species_represented"] for p in
                  (HYBRID, SITE, "predicted_species_coverage_per_byte",
                   "acoustic_facility_per_byte", "confidence_first", "smallest_first")]
        full.append(f"| {cap}% | " + " | ".join(values) + " |")
    full_text = "\n".join(full)

    audits = rows(ROOT / "results/wabad2023_fusion_v1/strc_audit.csv")
    if len(audits) != 4 or any(r["exact_removed_files"] != "0" for r in audits):
        raise RuntimeError("New-site exact-hash audit differs")
    old_audits = rows(FUSION / "strc_audit.csv")
    if len(old_audits) != 5 or any(r["exact_removed_files"] != "0" for r in old_audits):
        raise RuntimeError("Exploratory exact-hash audit differs")
    strc_text = ("**Exact STRC field finding:** 0/100 High Sierras, 0/147 CEB, 0/60 WABAD 2024, "
                 "and 0/180 new-site original files were byte-identical within their pools. "
                 "The exact gate therefore removed **zero field bytes**. It is a safe stage, "
                 "but the 5% or 10% upload reduction comes from the byte cap. The historical "
                 "161-example STRC headline remains unreproduced; near-similar recordings were not deleted.")

    cells = [
        md("""
# FIDES STRC + AFC: results for mentor review

**Pre-rendered from independently checked saved results, 24 November 2026.** Open this notebook or its HTML companion to show the current paper evidence. Running the code cells only reads the versioned result tables and figure; it does not download audio, run BirdNET, change original notebooks or simulate a network.

**One-sentence message:** We tested which whole bird soundscapes a fog-side decision rule should upload under the same byte limit, then counted how many bird species independently documented by experts remain in those files.
"""),
        md("""
## 1. How this connects to our previous slides

The previous presentation showed **Edge → Fog → Cloud**, with STRC to remove repeats, BirdNET to identify likely birds, SNS to score acoustic difference, and AFC to choose uploads. We kept that order in the evaluated offline path. STRC now deletes only exact byte copies because our near-duplicate tests were unsafe; BirdNET and unlabeled acoustic features supply AFC scores; AFC selects whole files under a fixed byte cap; expert annotations evaluate the chosen files **afterward**.

The old slide's 161-example accuracy and 43-of-56 upload result are still **unreproduced** and are not paper evidence. This notebook displays the new verified field results. It does not claim that a real fog network or 50 Unity sensors were measured.
"""),
        md("## 2. Evidence check: every displayed pool has a passed independent verifier"),
        code("""
import csv, hashlib, json
from pathlib import Path
from IPython.display import Markdown, Image, display
ROOT = Path.cwd()
if not (ROOT / 'results').is_dir(): ROOT = ROOT.parent
assert (ROOT / 'results').is_dir(), 'Open from the FIDES repository or its notebooks directory.'
items = [('High Sierras','hsn_external_v1',100,21),
         ('Central European Birds','ceb_external_v1',147,58),
         ('WABAD 2024','wabad2024_external_v1',60,33),
         ('WABAD new sites','wabad2023_fusion_v1',180,60)]
lines = ['| Pool | Files | Expert species | Check |','|---|---:|---:|---|']
for name,folder,files,species in items:
    base=ROOT/'results'/folder
    check=json.loads((base/'verification.json').read_text())
    assert check['status']=='passed' and check['metrics_sha256']==hashlib.sha256((base/'metrics.csv').read_bytes()).hexdigest()
    lines.append(f'| {name} | {files} | {species} | passed |')
display(Markdown('\\n'.join(lines)))
""", checks),
        md("""
## 3. Main result at equal 5% and 10% byte limits

Each row has **its own** original-byte total and expert-species denominator. The three first rows were inspected before we designed the new hybrid, so their hybrid values are exploratory. The 180-file WABAD new-site row is the frozen follow-up. A win on one row does not erase a loss on another.
"""),
        code("""
import runpy
builder=runpy.run_path(str(ROOT/'research/build_fides_fusion_mentor_notebook_v1.py'))
cohorts=builder['COHORTS']
read_verified=builder['verified_table']
get=builder['one']
hybrid=builder['HYBRID']
site=builder['SITE']
fusion=read_verified(builder['FUSION'])
tables={name:read_verified(path) for name,_,_,path,_ in cohorts}
lines=['| Pool | Cap | Hybrid AFC | Predicted coverage | Acoustic | Confidence | Smallest | Site AFC* |',
       '|---|---:|---:|---:|---:|---:|---:|---:|']
for name,cohort,denom,_,pool in cohorts:
    for cap in (5,10):
        values=[]
        for policy in (hybrid,'predicted_species_coverage_per_byte',
                       'acoustic_facility_per_byte','confidence_first','smallest_first'):
            source=tables[name] if cohort=='WABAD2023' or policy!=hybrid else fusion
            result=get(source,policy,cap,pool=pool if cohort.startswith('WABAD') else None,
                       cohort=cohort if source is fusion else None)
            values.append(f"{result['named_species_represented']}/{denom}")
        site_value=f"{get(tables[name],site,cap,pool='ALL180')['named_species_represented']}/{denom}" if cohort=='WABAD2023' else '—'
        lines.append(f'| {name} | {cap}% | '+' | '.join(values)+f' | {site_value} |')
display(Markdown('\\n'.join(lines)))
""", comparison_text),
        md("""
**How to read it:** At 5% on the new sites, predicted coverage kept **25/60** expert species, pooled hybrid **24/60**, site AFC **23/60**, and smallest-first **11/60**. At 10%, site AFC kept **34/60**, predicted coverage **33/60**, pooled hybrid **32/60**, and smallest-first **15/60**. The hybrid's earlier low-cap lead did not consistently carry over. At 5%, the cap is 46,090,711 bytes out of 921,814,236 original WAV bytes; it is the cap that permits roughly 95% fewer upload bytes.
"""),
        md("## 4. All nine byte caps: the new-site result is budget dependent"),
        code("""
with (ROOT/'results/wabad2023_fusion_v1/metrics.csv').open(encoding='utf-8-sig',newline='') as stream:
    data=list(csv.DictReader(stream))
policies=['fides_hybrid_semantic_acoustic_50_50_per_byte',
          'site_proportional_hybrid_50_50_per_byte',
          'predicted_species_coverage_per_byte','acoustic_facility_per_byte',
          'confidence_first','smallest_first']
lines=['| Cap | Hybrid | Site AFC | Predicted coverage | Acoustic | Confidence | Smallest |',
       '|---:|---:|---:|---:|---:|---:|---:|']
for cap in [0,1,2,5,10,25,50,75,100]:
    cells=[]
    for policy in policies:
        match=[r for r in data if r['pool']=='ALL180' and r['budget_percent']==str(cap)
               and r['policy']==policy]
        assert len(match)==1
        cells.append(match[0]['named_species_represented'])
    lines.append(f'| {cap}% | '+' | '.join(cells)+' |')
display(Markdown('\\n'.join(lines)))
""", full_text),
        md("""
At **1%**, the site AFC uploads nothing: each separate site allowance is too small for a complete WAV. At **25%**, predicted coverage wins on the combined new-site pool; at **50%**, site AFC wins. We show all caps so no one can mistake a single favorable number for a general rule. The [full results report](../research/WABAD_2023_FUSION_FINDINGS_V1.md) includes exact selected bytes and site views.
"""),
        md("## 5. The full four-pool picture"),
        code("""
display(Image(filename=str(ROOT/'paper/figures/fides_four_field_curves_v1.png')))
"""),
        md("""
The panels use separate species denominators: 21, 58, 33 and 60. WABAD 2024 and WABAD new sites come from **one** WABAD release, so these are four pools from **three source datasets**. The dashed site AFC exists only in the 180-file pool. The x-axis shows the maximum allowed percentage; actual selected bytes can be lower.
"""),
        md("## 6. What did STRC actually save in the original field audio?"),
        code("""
old=list(csv.DictReader(open(ROOT/'results/fides_strc_afc_fusion_v1/strc_audit.csv',newline='')))
new=list(csv.DictReader(open(ROOT/'results/wabad2023_fusion_v1/strc_audit.csv',newline='')))
assert all(r['exact_removed_files']=='0' for r in old+new)
display(Markdown('**Exact-hash STRC removed 0 original field files and 0 field bytes in every pool.**'))
""", strc_text),
        md("""
## 7. What should we say about publication and simulation?

The strongest paper contribution is a **checked comparison of which complete bird recordings preserve known species under the same upload-byte allowance**, including where a method loses. The fixed hybrid helped on previously inspected HSN/CEB, then trailed predicted coverage on the prospectively fixed WABAD sites at 5% and 10%. Site allocation helped at 10% but failed at 1%. This is a conditional empirical result, not a new optimization theorem or a universally best controller. The old 0.65-confidence/0.35-SNS AFC is weaker than predicted coverage on the new sites at those tight caps.

**A full Unity/network simulation is not required for this paper question.** The choice and expert-species outcome can be evaluated directly from real audio, byte sizes and independent annotations. A simulation would test *different* claims: fog runtime, packet delivery, delay, energy or many-sensor behavior. We do not make those claims. If the team later writes a systems paper, it will need real same-event multi-sensor labels and measured fog/link behavior.

**Suggested mentor pitch:** “We kept the FIDES stages from our previous slides but tested them against real expert bird annotations under fixed upload bytes. Exact-copy STRC was safe but found no repeated originals, so the upload cap supplies the large byte saving. BirdNET and acoustic scores guide AFC. Across three datasets and a new three-site follow-up, the best rule changes with data and budget. Our paper reports both the gains and failures, with every choice independently checked.”

See the [combined draft](../paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md), [full-cap figure](../paper/figures/fides_four_field_curves_v1.svg), [new-site findings](../research/WABAD_2023_FUSION_FINDINGS_V1.md), and [slide-to-paper map](../paper/FIDES_COMBINED_STORY_V1.md).
"""),
    ]
    image_cell = next(cell for cell in cells if cell.cell_type == "code" and "display(Image(" in cell.source)
    image_cell.outputs = [nbf.v4.new_output("display_data", data={
        "image/png": base64.b64encode(FIGURE.read_bytes()).decode("ascii")})]
    for index, cell in enumerate(cells):
        cell.id = f"fides-fusion-mentor-{index:02d}"
    notebook = nbf.v4.new_notebook(cells=cells, metadata={
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "fides": {"purpose": "pre-rendered mentor review of verified STRC/AFC results",
                  "built_by": "research/build_fides_fusion_mentor_notebook_v1.py",
                  "inputs": ["results/*/metrics.csv", "results/*/verification.json",
                             "paper/figures/fides_four_field_curves_v1.png"]},
    })
    nbf.validate(notebook)
    NOTEBOOK.write_bytes((nbf.writes(notebook, version=4) + "\n").encode("utf-8"))
    HTML.parent.mkdir(parents=True, exist_ok=True)
    html, _ = HTMLExporter(exclude_input=True).from_notebook_node(notebook)
    # The HTML lives one directory deeper than the notebook.
    html = html.replace('href="../paper/', 'href="../../paper/')
    html = html.replace('href="../research/', 'href="../../research/')
    HTML.write_text(html, encoding="utf-8", newline="\n")
    print(f"Wrote {NOTEBOOK}")
    print(f"Wrote {HTML}")


if __name__ == "__main__":
    main()
