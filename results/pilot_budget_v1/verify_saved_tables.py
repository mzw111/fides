"""Independent saved-table audit and non-destructive provenance supplements."""
import argparse
import collections
import csv
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone

import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def close(actual, expected):
    assert abs(float(actual)-expected) < 1e-12, (actual,expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--outputs",type=Path,nargs="+",required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    test_command = [sys.executable,"-m","unittest","discover","-s","tests","-p","test_selection_benchmark.py","-v"]
    test_result = subprocess.run(test_command,cwd=root,text=True,capture_output=True)
    assert test_result.returncode == 0, test_result.stderr
    test_record = {"utc":datetime.now(timezone.utc).isoformat(),"command":test_command,
                   "cwd":str(root),"returncode":test_result.returncode,"stdout":test_result.stdout,
                   "stderr":test_result.stderr,
                   "development_history":"First development test invocation failed an overstrict test-only expectation that each policy's coverage vary under label permutation. A randomly selected single file necessarily always represents one label. Corrected assertion to require variation for at least one multi-file policy; all eight final tests pass. No data-run policy parameter changed."}
    for target in args.outputs:
        target = target if target.is_absolute() else root/target
        config = json.loads((target/"run_config.json").read_text(encoding="utf-8"))
        expected_hashes = read_csv(target/"artifact_hashes.csv")
        for row in expected_hashes:
            path = target/row["path"]
            assert path.stat().st_size == int(row["bytes"])
            assert digest(path) == row["sha256"], path
        assert digest(root/"research/selection_benchmark.py") == config["script_sha256"]
        assert digest(root/"tests/test_selection_benchmark.py") == config["test_sha256"]
        inputs = {r["filename"]:r for r in read_csv(target/"input_manifest.csv")}
        labels = collections.Counter(r["scientific_name"] for r in inputs.values())
        names = sorted(inputs)
        indices = {name:i for i,name in enumerate(names)}
        similarity = np.load(target/"similarity.npy",allow_pickle=False)
        metrics = {r["run_id"]:r for r in read_csv(target/"metrics.csv")}
        species = {(r["run_id"],r["scientific_name"]):r for r in read_csv(target/"per_species_retention.csv")}
        selection_rows = read_csv(target/"selections.csv")
        checked = 0
        for run_id, group in itertools.groupby(selection_rows,key=lambda r:r["run_id"]):
            group = list(group)
            assert len(group) == len(inputs)
            assert {r["filename"] for r in group} == set(inputs)
            selected = [r for r in group if r["selected"] == "1"]
            assert sorted(int(r["selection_rank"]) for r in selected) == list(range(1,len(selected)+1))
            for row in group:
                assert row["file_size_bytes"] == inputs[row["filename"]]["file_size_bytes"]
                assert row["selected"] in {"0","1"}
                assert row["selected"] == "1" or row["selection_rank"] == ""
            row = metrics[run_id]
            selected_bytes = sum(int(inputs[r["filename"]]["file_size_bytes"]) for r in selected)
            assert selected_bytes == int(row["selected_bytes"]) <= int(row["budget_bytes"])
            assert len(selected) == int(row["selected_files"])
            retained = collections.Counter(inputs[r["filename"]]["scientific_name"] for r in selected)
            assert len(retained) == int(row["species_represented"])
            close(row["species_coverage"],len(retained)/len(labels))
            close(row["macro_species_recording_retention"],sum(retained[label]/count for label,count in labels.items())/len(labels))
            close(row["micro_recording_retention"],len(selected)/len(inputs))
            selected_indices = [indices[r["filename"]] for r in selected]
            objective = np.max(similarity[:,selected_indices],axis=1).mean() if selected else 0
            close(row["acoustic_facility_objective"],objective)
            for label,count in labels.items():
                detail = species[(run_id,label)]
                assert int(detail["candidate_recordings"]) == count
                assert int(detail["selected_recordings"]) == retained[label]
                close(detail["recording_retention"],retained[label]/count)
            checked += 1
        assert checked == len(metrics) == 927
        diagnostics = read_csv(target/"equal_file_count_metrics.csv")
        for row in diagnostics:
            selected = json.loads(row["selected_filenames_json"])
            assert len(selected) == len(set(selected)) == int(row["matched_file_count"])
            assert set(selected) <= set(inputs)
            assert sum(int(inputs[name]["file_size_bytes"]) for name in selected) == int(row["selected_bytes"])
            retained = collections.Counter(inputs[name]["scientific_name"] for name in selected)
            close(row["species_coverage"],len(retained)/len(labels))
            close(row["macro_species_recording_retention"],sum(retained[label]/count for label,count in labels.items())/len(labels))
        assert len(diagnostics) == 2700
        for source,name,expected in ((root/"research/selection_benchmark.py","executed_selection_benchmark.py",config["script_sha256"]),
                                    (root/"tests/test_selection_benchmark.py","executed_test_selection_benchmark.py",config["test_sha256"]),
                                    (root/"research/PROTOCOL_V1.md","executed_protocol.md",config["protocol_sha256"])):
            assert not (target/name).exists()
            shutil.copyfile(source,target/name)
            assert digest(target/name) == expected
        (target/"TEST_EXECUTION.json").write_text(json.dumps(test_record,indent=2)+"\n",encoding="utf-8")
        fresh = target.with_name(target.name+"_reproduction")
        command = [sys.executable,str(target/"executed_selection_benchmark.py"),"--root",str(root),
                   "--manifest",config["input_manifest_path"],"--audio-dir",config["audio_dir"],
                   "--metadata-csv",config["metadata_path"],"--experiment-id",config["experiment_id"],
                   "--output-dir",str(fresh)]
        quoted = "& "+" ".join('"'+item.replace('"','`"')+'"' for item in command)
        (target/"REPRODUCE.md").write_text("# Exact cohort reproduction\n\nThis supplements the original REPORT.md. Its generic reproduction example defaults to the 150-file cohort; for the reserved 225-file cohort use this exact command instead. Original generated report and hash inventory are preserved.\n\n```powershell\n"+quoted+"\n```\n\nThe preserved executed source is byte-identical to run_config.json script_sha256. Use the recorded Python/NumPy/SciPy/soundfile versions. The script refuses to overwrite an existing output directory. All manifest audio hashes and metadata labels are rechecked. Each cohort fits its own unlabeled transductive scaling/RBF bandwidth; frozen feature and policy hyperparameters remain unchanged.\n",encoding="utf-8")
        result = {"status":"verified from saved artifacts by independent table reconstruction",
                  "utc":datetime.now(timezone.utc).isoformat(),"verification_script_sha256":digest(Path(__file__)),
                  "original_artifact_hashes_verified":len(expected_hashes),"selected_file_rows_checked":len(selection_rows),
                  "policy_runs_reconstructed":checked,"equal_count_diagnostic_runs_reconstructed":len(diagnostics),
                  "source_snapshot_matches_executed_hash":True,"tests_passed":8,"errors":[]}
        (target/"SAVED_TABLE_VERIFICATION.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        original_names = {row["path"] for row in expected_hashes}|{"artifact_hashes.csv"}
        supplemental = [p for p in sorted(target.iterdir()) if p.is_file() and p.name not in original_names and p.name!="supplemental_artifact_hashes.csv"]
        with (target/"supplemental_artifact_hashes.csv").open("w",encoding="utf-8",newline="") as stream:
            writer = csv.DictWriter(stream,fieldnames=["path","bytes","sha256"])
            writer.writeheader()
            for path in supplemental:
                writer.writerow({"path":path.name,"bytes":path.stat().st_size,"sha256":digest(path)})
        print(target.name,json.dumps(result),flush=True)


if __name__ == "__main__":
    main()
