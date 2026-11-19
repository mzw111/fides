"""Independent policy, byte and queue reconstruction for FOG-SIM-5-v1."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def close(a: float, b: float) -> bool:
    return bool(np.isclose(a, b, rtol=1e-11, atol=1e-9))


def expected_selection(events: list[dict[str, str]], eligible: list[int], policy: str,
                       seed: int, cap: int, confidence: np.ndarray,
                       novelty: np.ndarray, profiles: np.ndarray) -> list[int]:
    size = np.array([int(e["original_ogg_bytes"]) for e in events], dtype=np.int64)
    names = [e["observation_id"] for e in events]
    if policy == "full_transmission":
        return eligible if int(size[eligible].sum()) <= cap else []
    if policy == "random":
        order = list(np.random.default_rng(seed).permutation(eligible))
    elif policy == "smallest_first":
        order = sorted(eligible, key=lambda i: (size[i], names[i]))
    elif policy == "confidence_first":
        order = sorted(eligible, key=lambda i: (-confidence[i], names[i]))
    elif policy == "afc":
        value = (0.65 * confidence + 0.35 * novelty) / size
        order = sorted(eligible, key=lambda i: (-value[i], names[i]))
    elif policy == "predicted_label_coverage":
        chosen = []
        remaining = set(eligible)
        covered = np.zeros(profiles.shape[1])
        available = cap
        while remaining:
            feasible = sorted((i for i in remaining if size[i] <= available), key=lambda i: names[i])
            if not feasible:
                break
            gains = np.maximum(profiles[feasible] - covered, 0).sum(axis=1) / size[feasible]
            winner = feasible[int(np.argmax(gains))]
            chosen.append(winner)
            remaining.remove(winner)
            available -= int(size[winner])
            covered = np.maximum(covered, profiles[winner])
        return chosen
    else:
        raise AssertionError(f"Unknown policy {policy}")
    chosen = []
    available = cap
    for i in order:
        if size[i] <= available:
            chosen.append(i)
            available -= int(size[i])
    return chosen


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results/fog_sim_5_v1")
    args = parser.parse_args()
    output = args.results_dir / "verification.json"
    if output.exists():
        raise FileExistsError(output)
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    inputs = {"protocol": ROOT / "research/FOG_SIM_5_PROTOCOL_V1.md",
              "script": ROOT / "research/fog_sim_5_v1.py",
              "manifest": ROOT / "dataset_manifest.csv",
              "integrated_trace": ROOT / "results/fides_integrated_150_v1/stage_trace.csv",
              "score_provenance": ROOT / "results/birdnet_scores_150_v1/provenance.json",
              "similarity": ROOT / "results/pilot_budget_v1/similarity.npy"}
    for key, path in inputs.items():
        if sha(path) != provenance["input_sha256"][key]:
            raise AssertionError(f"Input hash mismatch: {key}")
    for name, expected in provenance["output_sha256"].items():
        if sha(args.results_dir / name) != expected:
            raise AssertionError(f"Output hash mismatch: {name}")
    config = json.loads((args.results_dir / "simulation_config.json").read_text(encoding="utf-8"))
    if (config["sensor_count"] != 5 or config["packet_loss_probability"] != 0
            or config["near_strc"] != "disabled after failed validation"):
        raise AssertionError("Unexpected simulation assumptions")
    events = csv_rows(args.results_dir / "synthetic_observations.csv")
    manifest = sorted(csv_rows(inputs["manifest"]), key=lambda r: r["filename"])
    trace = {r["filename"]: r for r in csv_rows(inputs["integrated_trace"])}
    if len(events) != 21 or len({e["observation_id"] for e in events}) != 21:
        raise AssertionError("Event count/identity")
    for i, event in enumerate(events):
        source = manifest[0] if i == 20 else manifest[i]
        if (event["audio_filename"] != source["filename"]
                or event["source_recording_id"] != source["xc_recording_id"]
                or event["sha256"] != source["sha256"]
                or int(event["original_ogg_bytes"]) != int(source["file_size_bytes"])
                or event["metadata_primary_species"] != source["scientific_name"]):
            raise AssertionError(f"Event source mismatch: {i}")
        expected_sensor = "S2" if i == 20 else f"S{i % 5 + 1}"
        capture = 15.0 if i == 20 else float(i * 30)
        if (event["synthetic_sensor_id"] != expected_sensor
                or not close(float(event["synthetic_capture_s"]), capture)
                or not close(float(event["fog_arrival_s"]), capture + config["sensor_to_fog_s"])):
            raise AssertionError(f"Synthetic timing/identity mismatch: {i}")
    if (events[0]["sha256"] != events[20]["sha256"]
            or len({e["source_recording_id"] for e in events}) != 20):
        raise AssertionError("Exact-repeat lineage mismatch")
    labels_by_file = defaultdict(dict)
    for row in csv_rows(ROOT / "results/birdnet_scores_150_v1/segment_predictions.csv"):
        name = Path(row["input"]).name
        label = row["species_name"]
        value = float(row["confidence"])
        labels_by_file[name][label] = max(labels_by_file[name].get(label, 0.0), value)
    vocabulary = sorted({label for e in events for label in labels_by_file[e["audio_filename"]]})
    profiles = np.array([[labels_by_file[e["audio_filename"]].get(label, 0)
                          for label in vocabulary] for e in events])
    confidence = np.array([float(trace[e["audio_filename"]]["birdnet_max_confidence"])
                           for e in events])
    novelty = np.array([float(trace[e["audio_filename"]]["sns_acoustic_difference_normalized"])
                        for e in events])
    decisions = csv_rows(args.results_dir / "decisions.csv")
    timelines = csv_rows(args.results_dir / "timeline.csv")
    metrics = csv_rows(args.results_dir / "metrics.csv")
    if len(metrics) != 30 or len(decisions) != 30 * 21:
        raise AssertionError("Run/decision count mismatch")
    if len({r["run_id"] for r in metrics}) != len(metrics):
        raise AssertionError("Duplicate run ID")
    total = sum(int(e["original_ogg_bytes"]) for e in events)
    batch_close = max(float(e["fog_arrival_s"]) for e in events) + config["batch_close_delay_s"]
    decision_cursor = 0
    timeline_cursor = 0
    for metric in metrics:
        run_id = metric["run_id"]
        gate = metric["strc_exact_enabled"] == "True"
        eligible = list(range(20)) if gate else list(range(21))
        policy = metric["policy"]
        seed = int(metric["random_seed"])
        pct = int(metric["byte_cap_percent"])
        if pct != (100 if policy == "full_transmission" else 50):
            raise AssertionError("Unexpected cap")
        cap = total * pct // 100
        chosen = expected_selection(events, eligible, policy, seed, cap,
                                    confidence, novelty, profiles)
        chosen_rank = {i: rank for rank, i in enumerate(chosen, start=1)}
        for i, event in enumerate(events):
            row = decisions[decision_cursor]
            action = ("strc_exact_removed" if i not in eligible else
                      "upload" if i in chosen_rank else "budget_held")
            if (row["run_id"] != run_id or row["observation_id"] != event["observation_id"]
                    or row["decision"] != action
                    or row["selection_rank"] != (str(chosen_rank[i]) if i in chosen_rank else "")
                    or int(row["original_ogg_bytes"]) != int(event["original_ogg_bytes"])):
                raise AssertionError(f"Decision mismatch: {run_id}, {i}")
            decision_cursor += 1
        finish_previous = batch_close
        latencies = []
        for rank, i in enumerate(chosen, start=1):
            if timeline_cursor >= len(timelines):
                raise AssertionError("Missing timeline")
            row = timelines[timeline_cursor]
            event = events[i]
            finish = finish_previous + int(event["original_ogg_bytes"]) * 8 / config["fog_to_cloud_link_bits_per_s"]
            received = finish + config["fog_to_cloud_propagation_s"]
            fixed = {"run_id": run_id, "selection_rank": str(rank),
                     "observation_id": event["observation_id"],
                     "synthetic_sensor_id": event["synthetic_sensor_id"],
                     "original_ogg_bytes": event["original_ogg_bytes"]}
            if any(row[key] != str(value) for key, value in fixed.items()):
                raise AssertionError(f"Timeline identity mismatch: {run_id}, {rank}")
            for key, expected in (("synthetic_capture_s", float(event["synthetic_capture_s"])),
                                  ("fog_arrival_s", float(event["fog_arrival_s"])),
                                  ("fog_batch_close_s", batch_close),
                                  ("upload_start_s", finish_previous),
                                  ("upload_finish_s", finish),
                                  ("cloud_received_s", received)):
                if not close(float(row[key]), expected):
                    raise AssertionError(f"Timeline time mismatch: {run_id}, {key}")
            latencies.append(received - float(event["synthetic_capture_s"]))
            finish_previous = finish
            timeline_cursor += 1
        sent = sum(int(events[i]["original_ogg_bytes"]) for i in chosen)
        expected_int = {"byte_cap": cap, "input_observations": 21, "input_ogg_bytes": total,
                        "post_strc_observations": len(eligible),
                        "strc_exact_removed_observations": 21 - len(eligible),
                        "selected_observations": len(chosen),
                        "modeled_cloud_upload_bytes": sent,
                        "unique_source_recordings_delivered": len({events[i]["source_recording_id"] for i in chosen}),
                        "metadata_species_represented": len({events[i]["metadata_primary_species"] for i in chosen})}
        if any(int(metric[key]) != value for key, value in expected_int.items()):
            raise AssertionError(f"Metric count mismatch: {run_id}")
        expected_float = {"modeled_byte_reduction_fraction": 1 - sent / total,
                          "modeled_mean_capture_to_receive_s": float(np.mean(latencies)) if latencies else 0.0,
                          "modeled_p95_capture_to_receive_s": float(np.percentile(latencies, 95)) if latencies else 0.0}
        if any(not close(float(metric[key]), value) for key, value in expected_float.items()):
            raise AssertionError(f"Metric float mismatch: {run_id}")
    if decision_cursor != len(decisions) or timeline_cursor != len(timelines):
        raise AssertionError("Extra decision/timeline rows")
    report = {"status": "passed", "experiment_id": config["experiment_id"],
              "synthetic_observations_reconstructed": len(events),
              "policy_runs_reconstructed": len(metrics),
              "decisions_reconstructed": len(decisions),
              "timeline_rows_reconstructed": len(timelines),
              "verifier_sha256": sha(Path(__file__))}
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
