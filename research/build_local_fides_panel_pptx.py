"""Build a local PowerPoint fallback from frozen, verified FIDES results.

The Spaces copy cannot be opened in the current desktop account. This file
therefore creates a separate editable PPTX; it never touches the original deck.
"""

from __future__ import annotations

import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "FIDES_RESEARCH_REVIEW_2026-11-25.pptx"
LOGO = ROOT / "paper/presentation_assets/pes_logo_from_original.jpeg"
FIGURE = ROOT / "paper/figures/fides_five_field_curves_v1.png"
RESULTS = ROOT / "results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv"
NAVY = RGBColor(23, 37, 84)
TEAL = RGBColor(15, 118, 110)
RUST = RGBColor(165, 42, 10)
INK = RGBColor(51, 65, 85)
MUTED = RGBColor(100, 116, 139)
LIGHT = RGBColor(241, 245, 249)
WHITE = RGBColor(255, 255, 255)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def text(slide, value, x, y, w, h, size=22, color=INK, bold=False,
         align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for idx, line in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.font.name = "Arial"
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.space_after = Pt(4)
    return shape


def slide(title, footer="", notes=""):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    text(s, title, 0.72, 0.48, 11.3, 0.75, 31, NAVY, True)
    s.shapes.add_picture(str(LOGO), Inches(11.75), Inches(0.34), height=Inches(0.98))
    if footer:
        text(s, footer, 0.73, 7.13, 12.0, 0.24, 11, MUTED)
    if notes:
        try:
            s.notes_slide.notes_text_frame.text = notes
        except (AttributeError, ValueError):
            pass
    return s


def box(s, x, y, w, h, heading, body, color=TEAL):
    q = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    q.fill.solid()
    q.fill.fore_color.rgb = LIGHT
    q.line.color.rgb = color
    q.line.width = Pt(1.4)
    text(s, heading, x + .17, y + .13, w - .34, .37, 19, color, True)
    text(s, body, x + .17, y + .56, w - .34, h - .65, 16, INK)
    return q


def table(s, rows, widths, x=.75, y=1.65, row_h=.57, head_size=16, body_size=16):
    if abs(sum(widths) - 11.83) > .05:
        raise ValueError("Table widths must sum to 11.83 inches")
    sh = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                            Inches(sum(widths)), Inches(row_h * len(rows)))
    for col, width in zip(sh.table.columns, widths):
        col.width = Inches(width)
    for i, row in enumerate(rows):
        sh.table.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            cell = sh.table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (WHITE if i % 2 else LIGHT)
            cell.margin_left = cell.margin_right = Inches(.07)
            cell.margin_top = cell.margin_bottom = Inches(.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.font.name = "Arial"
                p.font.size = Pt(head_size if i == 0 else body_size)
                p.font.bold = i == 0
                p.font.color.rgb = WHITE if i == 0 else NAVY
    return sh


def bullet(s, items, y=1.7, size=21, line=.74):
    for i, item in enumerate(items):
        text(s, "• " + item, .82, y + i * line, 11.5, line - .08, size, INK)


with RESULTS.open(newline="", encoding="utf-8") as f:
    records = list(csv.DictReader(f))
assert len(records) == 50
policies = ["fides_hybrid_semantic_acoustic_50_50_per_byte",
            "predicted_species_coverage_per_byte", "acoustic_facility_per_byte",
            "confidence_first", "smallest_first"]
pools = ["High Sierras", "CEB test", "WABAD 2024", "WABAD new sites", "A2O Australia"]
by_key = {(r["pool"], int(r["budget_percent"]), r["policy"]): r for r in records}
assert len(by_key) == 50


# 1–3: question and pivot.
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid(); s.background.fill.fore_color.rgb = WHITE
s.shapes.add_picture(str(LOGO), Inches(11.55), Inches(.42), height=Inches(1.13))
text(s, "FIDES", .85, 1.52, 11.5, .88, 54, NAVY, True)
text(s, "Auditing Fog-Side Bird Soundscape Selection\nUnder Upload Byte Budgets", .85, 2.45, 11.6, 1.7, 34, NAVY, True)
text(s, "Verified offline field study • four released sources • five evaluation pools", .88, 5.3, 11.5, .48, 20, TEAL, True)
text(s, "PES University  |  PW26_PKA_01  |  Guide: Dr. Prafullata Kiran Auradkar", .88, 6.46, 11.6, .35, 15, MUTED)

s = slide("The research question", "Endpoint: expert-documented species retained among selected original files")
text(s, "A remote field recorder can collect more audio than its link can upload.", .85, 1.7, 11.7, 1.1, 30, NAVY, True)
box(s, .85, 3.05, 5.65, 2.45, "Same cost", "Give every selection method the same maximum original compressed-byte budget.")
box(s, 6.85, 3.05, 5.65, 2.45, "Independent outcome", "After selection, count the species documented by expert annotations in the chosen complete files.")

s = slide("Why the paper changed direction", "Historical slide claims are preserved as unreproduced, not used as field results")
box(s, .82, 1.75, 5.65, 3.25, "Original FIDES vision", "Edge → Fog → Cloud; near-duplicate STRC; BirdNET; SNS novelty; AFC upload control; Unity forest simulation.", NAVY)
box(s, 6.82, 1.75, 5.65, 3.25, "Question we could test", "For the same real-audio byte cap, which fixed upload rule keeps more independently annotated bird species?", TEAL)
text(s, "The 161-example and 43-of-56 historical headlines have no matching reproducible source/result trail.", .9, 5.65, 11.5, .7, 20, RUST, True)

# 4–7: tested architecture and algorithms.
s = slide("Architecture: tested decision stage and proposed deployment", "The experiment ran offline on a workstation as a fog-side decision proxy")
for x, heading, body in [(.6,"Field audio","Released real recordings"),(3.2,"STRC","Exact SHA-256 copy gate"),(5.8,"Fog scoring","Pinned BirdNET + acoustic features"),(8.4,"AFC","Whole-file choice under byte cap"),(11.0,"Cloud","Proposed archive")]:
    box(s,x,2.2,2.15,2.2,heading,body,TEAL if x in (3.2,5.8,8.4) else NAVY)
for x in (2.8,5.4,8.0,10.6): text(s,"→",x,2.9,.35,.5,26,TEAL,True)
text(s,"Expert labels evaluate saved choices afterward; they never enter the selection rule.",.9,5.2,11.7,.7,22,RUST,True)

s = slide("STRC: conservative exact-copy removal", "Source: FIDES field manifests and independently checked hash audits")
bullet(s,["Hash each original file with SHA-256; keep one only when bytes are identical.",
          "All five original field pools had unique hashes: 0 files and 0 bytes removed.",
          "Held-out near-duplicate checks failed safety/recall gates; acoustic deletion is disabled."],1.85,22,1.08)
text(s,"The 5% or 10% upload cap causes the large byte reduction—not STRC on these originals.",.85,5.75,11.65,.72,21,RUST,True)

s = slide("BirdNET and acoustic scores", "BirdNET: Kahl et al. (2021); fixed model/configuration in paper and score-cache provenance")
box(s,.85,1.75,5.65,3.65,"BirdNET: predicted labels","Pretrained BirdNET 2.4 FP32 scores nonoverlapping 3-second windows. A score is model confidence, not expert truth.")
box(s,6.85,1.75,5.65,3.65,"Acoustic profile","A 64-dimensional log-mel summary compares how files sound. It measures resemblance; it is not a validated rare-bird detector.")
text(s,"The original SNS outlier score and current acoustic representativeness are distinct policies.",.9,5.75,11.6,.7,20,RUST,True)

s = slide("AFC: choose complete files for the byte cap", "0.5/0.5 is our fixed design choice; not a weight prescribed by prior papers")
text(s,"C(S) = normalized coverage of BirdNET predicted labels",.85,1.7,11.5,.58,24,NAVY,True)
text(s,"A(S) = acoustic representativeness of the candidate pool",.85,2.45,11.5,.58,24,NAVY,True)
text(s,"H(S) = 0.5 C(S) + 0.5 A(S)",.85,3.35,11.5,.77,30,TEAL,True)
box(s,.85,4.55,11.65,1.52,"Greedy upload rule","Add the fitting whole file with the largest new H score per original byte; repeat until no complete file fits.")

# 8–9: sources and protocol.
s = slide("Five field pools from four released source collections", "Source records: Zenodo 7525805, 21821133, 20513304, 23108062")
table(s,[["Pool","Original audio","Original bytes","Expert species"],
         ["High Sierras","100 FLAC","1,419,134,791","21"],
         ["CEB test","147 FLAC","493,367,331","58"],
         ["WABAD 2024","60 WAV","317,546,280","33"],
         ["WABAD new sites","180 WAV","921,814,236","60"],
         ["A2O Australia","156 FLAC","972,609,810","157"]],
      [3.6,2.3,3.2,2.73],y=1.7,row_h=.68,body_size=17)
text(s,"The two WABAD pools share one released source. Each pool has its own byte and species denominator.",.8,6.15,11.7,.5,18,RUST,True)

s = slide("Fair comparison protocol", "Full tables: results/*/metrics.csv; independent verification.json per field pool")
bullet(s,["Freeze candidate pool, BirdNET model, acoustic features and exact-copy gate.",
          "Compare all policies at 0, 1, 2, 5, 10, 25, 50, 75 and 100% of original bytes.",
          "Baselines: predicted coverage, acoustic-only, confidence, smallest, old AFC and 100 random orders.",
          "Save whole-file choices and actual selected bytes before loading expert labels.",
          "Evaluate retained expert species; independently replay saved policy choices."],1.65,19,.89)


def result_slide(cap):
    s = slide(f"At {cap}% bytes, policy choice changes species retention",
              "Counts use each pool's own expert-species denominator; complete files may leave cap unused")
    rows = [["Pool","Hybrid","Predicted","Acoustic","Confidence","Smallest"]]
    for pool in pools:
        rows.append([pool] + [f"{by_key[(pool,cap,p)]['expert_species_retained']}/{by_key[(pool,cap,p)]['expert_species_total']}" for p in policies])
    table(s,rows,[3.2,1.73,1.73,1.73,1.73,1.71],y=1.75,row_h=.72,head_size=15,body_size=17)
    text(s,"Same cap within each row. Best policy changes with source and budget.",.85,6.4,11.5,.4,18,RUST,True)
    return s


result_slide(5)
result_slide(10)

s = slide("A2O crossover: report actual selected bytes", "Source: results/a2o_fusion_v1/metrics.csv and verification.json")
rows=[["Cap","Rule","Expert species","Actual bytes","Allowed bytes"]]
for cap in (5,10):
    for p,label in ((policies[0],"Hybrid AFC"),(policies[1],"Predicted coverage")):
        r=by_key[("A2O Australia",cap,p)]
        rows.append([f"{cap}%",label,f"{r['expert_species_retained']}/157",f"{int(r['selected_bytes']):,}",f"{int(r['budget_bytes']):,}"])
table(s,rows,[1.2,3.3,2.0,2.65,2.68],y=1.85,row_h=.78,head_size=15,body_size=18)
text(s,"At 5% predicted coverage wins 64–62; at 10% hybrid wins 83–75.",.85,6.18,11.7,.5,22,RUST,True)

s = slide("All nine caps across five field pools", "Figure: paper/figures/fides_five_field_curves_v1.png; derived from verified metrics")
s.shapes.add_picture(str(FIGURE),Inches(1.55),Inches(1.35),width=Inches(10.6))

s = slide("Negative results stay in the paper", "No AFC variant dominates every pool and budget")
bullet(s,["WABAD 2024 at 5%: acoustic-only retains 14/33; hybrid retains 11/33.",
          "A2O at 5%: predicted coverage retains 64/157; hybrid retains 62/157.",
          "Old confidence + SNS AFC on A2O: only 12/157 at 5% and 19/157 at 10%.",
          "Site-split AFC can waste its cap when no whole file fits a site sub-budget."],1.75,21,1.08)

s = slide("What the literature supports", "Full citations and claim boundaries: paper/PANEL_EVIDENCE_INDEX_2026-11-25.md")
table(s,[["Prior work","Appropriate role here","Does not establish"],
         ["Kahl et al. 2021\nBirdNET","Pretrained bird-audio scores","FIDES upload results"],
         ["Krause & Guestrin 2007","Cost-aware selection concept","Optimality of our greedy code"],
         ["Lin & Bilmes 2011","Coverage + representation","Our 0.5/0.5 weight"],
         ["Höchst et al. 2022\nBird@Edge","Edge recognition architecture","Matched species-retention win"]],
      [3.05,4.4,4.38],y=1.7,row_h=.88,head_size=16,body_size=16)

s = slide("Contribution: a controlled field evaluation", "Empirical contribution; no new classifier or optimization theorem is claimed")
bullet(s,["Original compressed-byte caps and complete-file upload decisions.",
          "Expert-labeled species retention on four separately released data sources.",
          "A fixed hybrid rule tested on new WABAD sites and a separate A2O source.",
          "Exact-copy STRC audit, simple baselines, random orders and independent replay.",
          "Budget-dependent wins and failures reported together."],1.75,21,.86)

s = slide("Limits: tested research versus future system", "A Unity or packet simulation would be needed for network/energy claims, not this endpoint")
box(s,.82,1.85,5.7,3.7,"Measured offline","Original file bytes; pinned model outputs; acoustic profiles; saved upload choices; retained expert-documented species.")
box(s,6.82,1.85,5.7,3.7,"Not measured","Fog board runtime; streaming arrivals; wireless latency, delivery or energy; 50-node scale; real same-event sensor duplication; biological rarity.",NAVY)
text(s,"BirdNET training overlap with individual field files is not ruled out.",.9,6.0,11.6,.5,20,RUST,True)

s = slide("Publication direction", "Research execution freeze: paper/RESEARCH_EXECUTION_FREEZE_2026-11-25.md")
bullet(s,["A bounded empirical ecoacoustic/edge data-selection paper is the target.",
          "The offline experiment, five-pool tables and independent verifiers are complete.",
          "Remaining: manuscript clarity, citation metadata, venue format, figures and author approval.",
          "A fresh-machine raw-audio rerun would strengthen reproducibility but is not claimed."],1.8,22,1.12)

s = slide("Open the saved result files during questions", "All paths below are relative to the GitHub repository root")
bullet(s,["notebooks/FIDES_FIVE_POOL_PAPER_RESULTS_2026-11-25.ipynb",
          "results/mentor_review_2026-11-25/FIDES_FIVE_POOL_PAPER_RESULTS.html",
          "results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv",
          "results/a2o_fusion_v1/metrics.csv and verification.json",
          "paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md",
          "paper/PANEL_EVIDENCE_INDEX_2026-11-25.md"],1.58,18,.76)

s = slide("Sources and citations", "Method papers motivate components; our saved FIDES tables establish our own results")
text(s,"Data records",.85,1.63,5.3,.48,24,TEAL,True)
text(s,"High Sierras • Zenodo 7525805\nCEB • Zenodo 21821133\nWABAD • Zenodo 20513304\nA2O • Zenodo 23108062",.85,2.35,5.35,2.45,21,INK)
text(s,"Methods and comparison",6.8,1.63,5.7,.48,24,NAVY,True)
text(s,"Kahl et al. (2021) • BirdNET\nKrause & Guestrin (2007) • selection\nLin & Bilmes (2011) • coverage\nHöchst et al. (2022) • Bird@Edge\nCarbonell & Goldstein (1998) • MMR",6.8,2.35,5.75,3.15,20,INK)
text(s,"Full DOI/URLs and exact claim mapping are in paper/PANEL_EVIDENCE_INDEX_2026-11-25.md",.86,6.15,11.8,.6,17,RUST,True)

s = slide("Discussion", "Thank you • Questions")
text(s,"Policy choice matters under a fixed upload cap.",.9,2.0,11.6,1.0,32,NAVY,True)
text(s,"The best rule depends on dataset and budget.",.9,3.2,11.6,1.0,32,TEAL,True)
text(s,"Our claim is verified offline species retention—not a measured fog network.",.9,5.05,11.6,.75,23,RUST,True)

# Backup evidence, kept separate from the five field pools.
s = slide("Backup: STRC safety test", "Source: research/STRC_EXTERNAL_225_FINDINGS_V1.md; passed independent verifier")
text(s,"Threshold fixed on 150 training originals; tested on 225 disjoint originals",.85,1.48,11.7,.65,23,TEAL,True)
table(s,[["Held-out proxy check","Observed result"],
         ["Exact same-source copies","225/225 detected (100%)"],
         ["Mild noise/gain variants","41/225 detected (18.22%)"],
         ["Strong noise/gain + shift","9/225 detected (4.00%)"],
         ["Distinct XC originals flagged","5/225 (2.22%); safety gate failed"]],
      [5.9,5.93],y=2.3,row_h=.75,head_size=18,body_size=18)
text(s,"Decision: disable acoustic near-duplicate deletion; use exact SHA-256 only.",.9,6.35,11.7,.55,20,RUST,True)

s = slide("Backup: SNS measures acoustic difference", "Source: research/SNS_AFC_REVIEW_RESULTS_V1.md; separate 150-OGG study")
text(s,"Raw SNS = 1 − similarity to the closest other file; then scale within this pool.",.85,1.43,11.75,.62,22,TEAL,True)
table(s,[["150-file OGG score description","Observed value"],
         ["Median raw acoustic novelty","0.0841"],
         ["Median scaled novelty","0.2591"],
         ["90th percentile scaled novelty","0.4967"],
         ["Highest relative score","XC432652.ogg = 1.0000"]],
      [6.5,5.33],y=2.25,row_h=.68,head_size=18,body_size=18)
text(s,"Old confidence + SNS AFC at 5%: 11/14 labels; smallest-first 12/14; coverage 13/14.",.85,6.06,11.8,.63,19,RUST,True)
text(s,"A high SNS score is acoustic difference, not verified biological rarity.",.85,6.66,11.75,.4,17,INK)

assert len(prs.slides) == 23
prs.save(OUTPUT)
print(OUTPUT)
