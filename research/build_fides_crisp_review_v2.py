"""Build a concise FIDES panel deck in the original capstone visual style.

Reads verified saved result tables. Does not change final_ppt_1st.pptx or
latest1.pptx. Requires python-pptx 1.0.2 (research/requirements_presentation.txt).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OLD = Path(r"C:\Users\mzwad\OneDrive\Desktop\capstone\final_ppt_1st.pptx")
OUT = ROOT / "latest1_revised_crisp_2026-11-25.pptx"
LOGO = ROOT / "paper/presentation_assets/pes_logo_from_original.jpeg"
EXTRACT = ROOT / "results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv"
A2O = ROOT / "results/a2o_fusion_v1/metrics.csv"
BLACK = RGBColor(20, 20, 25)
INK = RGBColor(39, 37, 37)
ACCENT = RGBColor(75, 82, 178)
TEAL = RGBColor(20, 120, 115)
LAVENDER = RGBColor(221, 221, 244)
PALE = RGBColor(245, 245, 252)
WHITE = RGBColor(255, 255, 255)
GREY = RGBColor(100, 105, 116)
RED = RGBColor(157, 46, 24)

prs = Presentation(str(OLD))
# Retain the original masters, theme and 20 x 11.25 inch slide size, not its
# unverified content. Removing slide relationships leaves original untouched.
for sld_id in list(prs.slides._sldIdLst):
    prs.part.drop_rel(sld_id.rId)
    prs.slides._sldIdLst.remove(sld_id)
blank = next((layout for layout in prs.slide_layouts if layout.name.lower() == "blank"), prs.slide_layouts[6])


def add_text(slide, content, x, y, w, h, size=24, bold=False, color=INK,
             align=PP_ALIGN.LEFT, font="Inter"):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(.02)
    tf.margin_top = tf.margin_bottom = Inches(.02)
    for n, line in enumerate(content.split("\n")):
        p = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.space_after = Pt(7)
    return shape


def new_slide(title, source="", note=""):
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    add_text(s, title, 1.0, .56, 16.8, 1.06, 42, True, BLACK)
    s.shapes.add_picture(str(LOGO), Inches(18.43), Inches(.18), height=Inches(1.16))
    if source:
        add_text(s, source, 1.0, 10.67, 17.9, .36, 13, False, GREY)
    if note:
        try:
            s.notes_slide.notes_text_frame.text = note
        except (AttributeError, ValueError):
            pass
    return s


def panel(s, x, y, w, h, heading, body, fill=LAVENDER):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    add_text(s, heading, x + .28, y + .22, w - .56, .56, 26, True, BLACK)
    add_text(s, body, x + .28, y + .98, w - .56, h - 1.14, 21, False, INK)


def bullets(s, lines, x=1.1, y=2.02, size=25, step=1.1, width=17.7):
    for i, line in enumerate(lines):
        add_text(s, "• " + line, x, y + i * step, width, step - .08, size)


def table(s, rows, widths, y=2.05, row_h=.82, size=21, x=1.0):
    sh = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                            Inches(sum(widths)), Inches(row_h * len(rows)))
    for col, width in zip(sh.table.columns, widths): col.width = Inches(width)
    for i, row in enumerate(rows):
        sh.table.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = sh.table.cell(i,j); cell.text = str(val)
            cell.fill.solid(); cell.fill.fore_color.rgb = LAVENDER if i == 0 else (WHITE if i % 2 else PALE)
            cell.margin_left = cell.margin_right = Inches(.13)
            cell.margin_top = cell.margin_bottom = Inches(.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.font.name = "Inter"
                p.font.size = Pt(size if i else size + 1)
                p.font.bold = i == 0
                p.font.color.rgb = BLACK
    return sh


def linkline(s, label, url, x, y, w=8.6, size=18):
    sh = add_text(s, label, x, y, w, .43, size, False, ACCENT)
    for p in sh.text_frame.paragraphs:
        for run in p.runs: run.hyperlink.address = url


with EXTRACT.open(newline="", encoding="utf-8") as f:
    result = list(csv.DictReader(f))
assert len(result) == 50
policy_ids = ["fides_hybrid_semantic_acoustic_50_50_per_byte",
              "predicted_species_coverage_per_byte", "acoustic_facility_per_byte",
              "confidence_first", "smallest_first"]
pool_names = ["High Sierras", "CEB test", "WABAD 2024", "WABAD new sites", "A2O Australia"]
by = {(r["pool"], int(r["budget_percent"]), r["policy"]): r for r in result}
assert len(by) == 50
for p in ["hsn_external_v1", "ceb_external_v1", "wabad2024_external_v1",
          "fides_strc_afc_fusion_v1", "wabad2023_fusion_v1", "a2o_fusion_v1"]:
    assert json.loads((ROOT / "results" / p / "verification.json").read_text())["status"] == "passed"
with A2O.open(newline="", encoding="utf-8") as f: a2o = list(csv.DictReader(f))


# 1 — Cover, matching the original: left-aligned Inter title and PES logo.
s = prs.slides.add_slide(blank)
s.background.fill.solid(); s.background.fill.fore_color.rgb = WHITE
s.shapes.add_picture(str(LOGO), Inches(18.3), Inches(.15), height=Inches(1.28))
add_text(s, "Bird Soundscape Selection Under Upload Byte Budgets", 1.08, 2.13, 17.2, 1.12, 47, True, BLACK)
add_text(s, "Species Retention Across Four Field Datasets", 1.08, 3.43, 17.2, 1.08, 44, True, BLACK)
add_text(s, "FIDES capstone research review • Five field pools from four released sources", 1.1, 5.16, 17.0, .58, 24, False, INK)
add_text(s, "Guide: Dr. Prafullata Kiran Auradkar", 1.1, 7.33, 16.6, .55, 23)
add_text(s, "Mohammad Zaid Wadood  •  Sagar Singh  •  Shubham Kumar  •  Shaurya Pratap Rana", 1.1, 8.05, 17.4, .63, 21)
add_text(s, "PES University  |  Project PW26_PKA_01", 1.1, 9.56, 16.8, .42, 18, False, GREY)

# 2 — Motivation and research question.
s = new_slide("Problem and research question", note="The byte cap limits how much original audio we can upload. The scientific question is which choice retains the most expert-documented species under that same cap.")
add_text(s,"Remote recorders collect more soundscape audio than a constrained uplink can send.",1.08,2.0,17.5,1.05,32,True,BLACK)
panel(s,1.04,3.58,8.58,4.07,"Cost constraint","Every policy receives the same maximum allowance of original compressed-file bytes within a field pool.")
panel(s,10.05,3.58,8.58,4.07,"Scientific endpoint","After file choice, independent expert annotations tell us how many documented species remain in the chosen complete recordings.")
add_text(s,"The cap creates the byte reduction; the policy determines what information is retained.",1.1,8.55,17.0,.72,27,True,ACCENT)

# 3 — Applications as requested, all explicitly potential.
s = new_slide("Where this research can be used", source="Application is proposed; no fog hardware or wireless link is measured in this study.")
panel(s,1.05,2.04,5.63,5.54,"Remote reserves","A field station with limited internet can prioritize which original recordings to send for later listening and analysis.")
panel(s,7.16,2.04,5.63,5.54,"Research stations","A fog computer can rank a batch before an overnight or intermittent upload window.")
panel(s,13.27,2.04,5.63,5.54,"Scientist review","A compact upload set can preserve a wider set of documented bird species for follow-up review.")
add_text(s,"Use case: upload original audio for later analysis—not a claim of real-time deployment or a biodiversity census.",1.12,8.5,17.6,.86,24,True,ACCENT)

# 4 — Continuity with the first presentation.
s = new_slide("From original FIDES vision to this paper", source="Historical 161-example / 43-of-56 slide claims are unreproduced; see RESULTS_AUDIT.md.")
panel(s,1.05,2.04,8.6,5.4,"Original architecture","Edge → Fog → Cloud with STRC, pretrained BirdNET, sound novelty scoring (SNS), adaptive file control (AFC), and a future Unity testbed.")
panel(s,10.0,2.04,8.9,5.4,"Tested question","Which complete real field recordings should a fog decision computer choose under an identical original-byte cap to retain expert-documented species?")
add_text(s,"Why narrow the claim? Near-duplicate deletion lacked safe held-out evidence; the old headline counts could not be tied to reproducible inputs and outputs.",1.1,8.48,17.7,1.16,22,True,ACCENT)

# 5 — Dataset slide, sources kept separate.
s = new_slide("Datasets and expert reference", source="Zenodo records: High Sierras 7525805; CEB 21821133; WABAD 20513304; A2O 23108062.")
table(s,[["Evaluation pool","Audio files","Original bytes","Expert species"],
         ["High Sierras","100 FLAC","1,419,134,791","21"],
         ["Central European Birds test","147 FLAC","493,367,331","58"],
         ["WABAD 2024 sites","60 WAV","317,546,280","33"],
         ["WABAD new sites","180 WAV","921,814,236","60"],
         ["A2O Australia","156 FLAC","972,609,810","157"]],
      [6.65,3.6,4.8,2.95],y=2.0,row_h=1.02,size=22)
add_text(s,"Four released datasets; five pools because WABAD contributes two separate site cohorts. Do not pool their denominators.",1.07,8.76,17.8,.65,22,True,ACCENT)

# 6 — Detailed architecture, but no invented deployment metrics.
s = new_slide("System architecture and evidence boundary", source="The workstation evaluated the fixed fog decision stage; the field network and cloud path are deployment interpretation.")
architecture=[("Edge audio","Released original\nfield recordings",1.0),
              ("STRC gate","Exact SHA-256\ncopy check",4.43),
              ("Fog scoring","BirdNET 2.4 +\nacoustic profile",7.86),
              ("AFC","Choose whole files\nunder byte cap",11.29),
              ("Cloud archive","Proposed storage\nof selected audio",14.72)]
for head,body,x in architecture:
    panel(s,x,2.8,3.0,3.47,head,body,PALE if x in (1.0,14.72) else LAVENDER)
for x in (4.05,7.48,10.91,14.34): add_text(s,"→",x,4.03,.42,.56,31,True,ACCENT)
add_text(s,"Expert annotation files",4.2,7.55,5.0,.54,24,True,BLACK)
add_text(s,"↓  evaluation only, after all selections are saved",4.35,8.22,12.8,.59,22,False,ACCENT)
add_text(s,"Selection uses model outputs, unlabeled acoustic features and file bytes—not expert labels.",1.08,9.28,17.5,.66,24,True,BLACK)

# 7 — Keep STRC/SNS brief; no standalone algorithm lecture.
s = new_slide("What each component actually contributes", source="Sources: FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md; A2O findings and source audits.")
table(s,[["Stage","Operational input/output","Verified status in this study"],
         ["STRC","SHA-256 of original bytes","Zero exact repeats in all five field pools"],
         ["BirdNET","Pinned pretrained predictions","Used to rank files; expert labels are separate"],
         ["Acoustic profile","64D log-mel resemblance","Used for representation, not biological rarity"],
         ["AFC","Marginal benefit per original byte","Compared with simple policies at equal caps"]],
      [3.0,6.1,8.9],y=2.11,row_h=1.26,size=21)
add_text(s,"Automatic deletion of near-similar recordings is disabled because held-out proxy safety/recall checks failed.",1.1,8.87,17.6,.75,22,True,ACCENT)

# 8 — Actual selection algorithm, defined without claiming a theorem.
s = new_slide("Algorithm used for upload selection", source="Mathematical note: research/FIDES_FUSION_MATHEMATICAL_NOTE_V1.md; 0.5/0.5 is a fixed design choice.")
panel(s,1.03,2.07,8.64,3.03,"Predicted-label coverage C(S)","Rewards a selected file when it adds BirdNET labels that the chosen set does not yet cover.")
panel(s,10.05,2.07,8.65,3.03,"Acoustic facility A(S)","Rewards a selected file when it represents sounds in the candidate pool that are not yet well represented.")
add_text(s,"Hybrid objective:  H(S) = 0.5 C(S) + 0.5 A(S)",1.1,5.55,17.5,.83,31,True,ACCENT)
add_text(s,"Greedy rule: repeatedly take the fitting whole file with the largest new H score divided by its original bytes.",1.1,6.69,17.6,1.0,25,True,BLACK)
add_text(s,"The same experiment also tests each component alone and simple baselines; no optimality guarantee is claimed for this greedy implementation.",1.1,8.48,17.6,.92,21,False,INK)

# 9 — Evaluation protocol.
s = new_slide("Experimental protocol and fair baselines", source="Policies, seeds and nine caps are frozen in the versioned protocols; saved metrics and verifiers are in results/.")
bullets(s,["Same original candidate files and same within-pool byte cap for every policy.",
           "Caps: 0, 1, 2, 5, 10, 25, 50, 75 and 100% of original bytes.",
           "Baselines: predicted coverage, acoustic-only, confidence-first, smallest-first, old AFC, and 100 random orders.",
           "Save selected file IDs and actual bytes first; evaluate with expert species labels afterward.",
           "Independently replay all choices and per-species outcomes."],1.1,2.0,25,1.38,17.7)


def result_slide(cap):
    s=new_slide(f"Results at the {cap}% original-byte cap",
                source="Source: verified saved metric tables and 50-row panel extract; each row has its own expert-species denominator.")
    rows=[["Pool","Hybrid","Predicted","Acoustic","Confidence","Smallest"]]
    for pool in pool_names:
        rows.append([pool]+[f"{by[(pool,cap,p)]['expert_species_retained']}/{by[(pool,cap,p)]['expert_species_total']}" for p in policy_ids])
    table(s,rows,[5.0,2.55,2.75,2.55,2.55,2.6],y=2.0,row_h=1.08,size=21)
    add_text(s,"A shared allowance does not imply identical actual bytes: whole files may leave space unused.",1.08,9.2,17.7,.64,22,True,ACCENT)
    return s


result_slide(5)
result_slide(10)

# 12 — The strongest independent-source case, large editable native chart.
s = new_slide("Independent A2O test: the best policy changes with budget", source="Source: results/a2o_fusion_v1/metrics.csv and verification.json; expert endpoint 157 species.")
caps=[0,1,2,5,10,25]
curve_data=CategoryChartData(); curve_data.categories=[f"{c}%" for c in caps]
for pol,label in [(policy_ids[0],"Hybrid AFC"),(policy_ids[1],"Predicted coverage"),
                  (policy_ids[3],"Confidence first"),(policy_ids[4],"Smallest first")]:
    vals=[]
    for cap in caps:
        m=[r for r in a2o if r["pool"]=="ALL156" and r["policy"]==pol and int(r["budget_percent"])==cap and r.get("seed","0") in ("","0")]
        assert len(m)==1,(pol,cap,len(m)); vals.append(int(m[0]["named_species_represented"]))
    curve_data.add_series(label,vals)
chart=s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS,Inches(1.2),Inches(2.15),Inches(12.1),Inches(6.7),curve_data).chart
chart.has_legend=True;chart.legend.position=XL_LEGEND_POSITION.BOTTOM;chart.legend.include_in_layout=False
chart.legend.font.name="Inter";chart.legend.font.size=Pt(18)
chart.value_axis.minimum_scale=0;chart.value_axis.maximum_scale=160;chart.value_axis.has_major_gridlines=True
chart.value_axis.tick_labels.font.size=Pt(18);chart.category_axis.tick_labels.font.size=Pt(18)
for series,color in zip(chart.series,[ACCENT,TEAL,RGBColor(180,103,34),GREY]):
    series.format.line.color.rgb=color;series.format.line.width=Pt(2.8)
    series.marker.style=XL_MARKER_STYLE.CIRCLE;series.marker.size=8
panel(s,13.72,2.2,5.05,3.0,"5% cap","Predicted coverage: 64/157\nHybrid AFC: 62/157")
panel(s,13.72,5.55,5.05,3.0,"10% cap","Hybrid AFC: 83/157\nPredicted coverage: 75/157")
add_text(s,"At 10%, hybrid uses 97,042,930 of 97,260,981 allowed bytes.",1.3,9.4,17.3,.57,22,True,BLACK)

# 13 — Balanced results, including losses.
s = new_slide("What the results establish", source="Full nine-cap curves and actual selected bytes are in the saved metrics and mentor notebook.")
panel(s,1.04,2.02,5.65,5.17,"Repeated pattern","Predicted coverage beats smallest-first at 5% and 10% in all five field pools.")
panel(s,7.18,2.02,5.65,5.17,"A2O crossover","At 5% prediction alone retains 64/157 versus hybrid 62/157; at 10% hybrid retains 83/157 versus 75/157.")
panel(s,13.32,2.02,5.65,5.17,"Important failure","On WABAD 2024 at 5%, acoustic-only retains 14/33 versus hybrid 11/33.")
add_text(s,"No policy wins on every source and cap. Exact STRC found no repeated original field files.",1.12,8.21,17.6,.88,25,True,ACCENT)

# 14 — Cite related work as motivation, not performance comparison.
s = new_slide("What prior work supports—and what is ours", source="Full bibliography and links: paper/PANEL_EVIDENCE_INDEX_2026-11-25.md.")
table(s,[["Prior work","Support for this paper","FIDES contribution remains separate"],
         ["Kahl et al. (2021): BirdNET","Pretrained bird-audio predictions","Upload choices and expert retention"],
         ["Krause & Guestrin (2007)","Cost-aware observation selection","Our exact byte-budget experiment"],
         ["Lin & Bilmes (2011)","Coverage + representativeness","Our fixed acoustic/semantic test"],
         ["Höchst et al. (2022): Bird@Edge","Edge recognition context","No matched head-to-head comparison"]],
      [5.05,6.3,6.65],y=2.1,row_h=1.32,size=21)
add_text(s,"Novelty is empirical: four released sources, expert endpoints, matched original-byte caps, frozen follow-ups and honest transfer failures.",1.1,9.22,17.8,.79,22,True,ACCENT)

# 15 — Scope, simulator question, no speculative measurements.
s = new_slide("Limits and why a simulation is not required", source="The paper makes no latency, energy, delivery, streaming or 50-node scaling claim.")
panel(s,1.05,2.06,8.63,5.08,"What is measured","Original file bytes, saved file choices, BirdNET/acoustic inputs, and species documented by independent expert annotations.")
panel(s,10.03,2.06,8.63,5.08,"What is not measured","Fog-board compute cost, wireless packet delivery, latency, energy, online arrivals, biological rarity or same-event cross-sensor duplication.")
add_text(s,"Unity cannot validate the expert-species endpoint. It would be relevant for a separate network or visualization study.",1.1,8.19,17.6,1.02,24,True,ACCENT)

# 16 — References usable in a standalone PPTX.
s = new_slide("Sources and citations", source="These links support data provenance and method context; FIDES outcomes come from the verified saved result files.")
add_text(s,"Released field data",1.06,1.91,8.3,.63,27,True,BLACK)
linkline(s,"High Sierras — Zenodo 7525805","https://zenodo.org/records/7525805",1.09,2.75,8.6,21)
linkline(s,"Central European Birds — Zenodo 21821133","https://zenodo.org/records/21821133",1.09,3.42,8.6,21)
linkline(s,"WABAD v4 — Zenodo 20513304","https://zenodo.org/records/20513304",1.09,4.09,8.6,21)
linkline(s,"A2O — Zenodo 23108062","https://zenodo.org/records/23108062",1.09,4.76,8.6,21)
add_text(s,"Methods and related work",10.01,1.91,8.6,.63,27,True,BLACK)
linkline(s,"Kahl et al. 2021 — BirdNET (DOI: 10.1016/j.ecoinf.2021.101236)","https://doi.org/10.1016/j.ecoinf.2021.101236",10.04,2.75,8.85,18)
linkline(s,"Krause & Guestrin 2007 — observation selection","https://las.inf.ethz.ch/files/krause07nectar.pdf",10.04,3.42,8.85,18)
linkline(s,"Lin & Bilmes 2011 — submodular summarization","https://aclanthology.org/P11-1052/",10.04,4.09,8.85,18)
linkline(s,"Höchst et al. 2022 — Bird@Edge","https://jonashoechst.de/assets/papers/hoechst2022birdedge.pdf",10.04,4.76,8.85,18)
add_text(s,"Exact result files: results/hsn_external_v1/, ceb_external_v1/, wabad2024_external_v1/, wabad2023_fusion_v1/, a2o_fusion_v1/",1.1,6.65,17.7,1.09,20,False,INK)
add_text(s,"Each pool's verification.json reports passed; 50 displayed result cells were checked against the saved panel CSV.",1.1,8.1,17.7,.79,21,True,ACCENT)

# 17 — Close.
s = new_slide("Conclusion", note="Conclude with the bounded research question. The study is complete for offline upload selection. The broader deployed FIDES system remains future work.")
add_text(s,"Under the same upload allowance, the chosen policy changes how many documented species remain.",1.11,2.28,17.7,1.34,34,True,BLACK)
add_text(s,"The best policy depends on source and budget.",1.11,4.32,17.7,1.08,33,True,ACCENT)
add_text(s,"This is a verified field-audio selection study, not a measured fog-network deployment.",1.11,6.43,17.5,1.03,27,False,INK)
add_text(s,"Thank you — questions",1.11,8.75,17.4,.69,28,True,BLACK)

assert len(prs.slides) == 17
prs.save(str(OUT))
print(OUT)
