"""Synthetic five-sensor batch/queue model consuming saved FIDES audio outputs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from birdnet_budget_compare import load_inputs, select_model
from selection_benchmark import select_indices


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "research/FOG_SIM_5_PROTOCOL_V1.md"
LINK_BITS_PER_SECOND = 256000
PROPAGATION_SECONDS = 0.1
SENSOR_TO_FOG_SECONDS = 0.1
BATCH_CLOSE_DELAY_SECONDS = 1.0


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def construct_events(rows: list[dict[str, str]]) -> list[dict]:
    selected = rows[:20]
    events = []
    for i, row in enumerate(selected):
        capture = float(i * 30)
        events.append({"observation_id": f"OBS{i:03d}",
                       "synthetic_sensor_id": f"S{i % 5 + 1}",
                       "synthetic_capture_s": capture,
                       "fog_arrival_s": capture + SENSOR_TO_FOG_SECONDS,
                       "source_recording_id": row["xc_recording_id"],
                       "audio_filename": row["filename"], "sha256": row["sha256"],
                       "original_ogg_bytes": int(row["file_size_bytes"]),
                       "metadata_primary_species": row["scientific_name"],
                       "synthetic_provenance": "one_observation_of_real_source"})
    first = selected[0]
    events.append({"observation_id": "OBS020", "synthetic_sensor_id": "S2",
                   "synthetic_capture_s": 15.0,
                   "fog_arrival_s": 15.0 + SENSOR_TO_FOG_SECONDS,
                   "source_recording_id": first["xc_recording_id"],
                   "audio_filename": first["filename"], "sha256": first["sha256"],
                   "original_ogg_bytes": int(first["file_size_bytes"]),
                   "metadata_primary_species": first["scientific_name"],
                   "synthetic_provenance": "declared_exact_repeat_of_OBS000"})
    if len(events) != 21 or events[0]["sha256"] != events[-1]["sha256"]:
        raise AssertionError("Synthetic exact-repeat construction failed")
    return events


def eligible_indices(events: list[dict], strc_exact: bool) -> list[int]:
    if not strc_exact:
        return list(range(len(events)))
    seen = set()
    kept = []
    for i in sorted(range(len(events)), key=lambda j: (events[j]["fog_arrival_s"], events[j]["observation_id"])):
        if events[i]["sha256"] not in seen:
            kept.append(i)
            seen.add(events[i]["sha256"])
    return sorted(kept)


def select_policy(events: list[dict], eligible: list[int], cap: int, policy: str,
                  confidence: np.ndarray, novelty: np.ndarray, profiles: np.ndarray,
                  seed: int) -> list[int]:
    names = [events[i]["observation_id"] for i in eligible]
    costs = np.array([events[i]["original_ogg_bytes"] for i in eligible], dtype=np.int64)
    if policy == "full_transmission":
        local = list(range(len(eligible))) if int(costs.sum()) <= cap else []
    elif policy in ("smallest_first", "random"):
        local = select_indices(names, costs, cap, policy, seed=seed)
    else:
        model_policy = {"confidence_first": "confidence_first",
                        "afc": "fides_inspired_confidence_novelty_per_byte",
                        "predicted_label_coverage": "predicted_species_coverage_per_byte"}[policy]
        local = select_model(names, costs, cap, model_policy,
                             confidence[eligible], novelty[eligible], profiles[eligible])
    chosen = [eligible[i] for i in local]
    if len(set(chosen)) != len(chosen) or sum(events[i]["original_ogg_bytes"] for i in chosen) > cap:
        raise AssertionError("Duplicate selection or cap excess")
    return chosen


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/fog_sim_5_v1")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest = ROOT / "dataset_manifest.csv"
    baseline = ROOT / "results/pilot_budget_v1"
    scores = ROOT / "results/birdnet_scores_150_v1"
    integration = ROOT / "results/fides_integrated_150_v1"
    if not PROTOCOL.is_file():
        raise FileNotFoundError(PROTOCOL)
    if json.loads((integration / "verification.json").read_text(encoding="utf-8"))["status"] != "passed":
        raise AssertionError("Integrated stage trace not independently verified")
    (rows, names, costs, labels, similarity, confidence, novelty, profiles,
     score_rows, score_provenance) = load_inputs(
         manifest, baseline, scores, ROOT / "research/BIRDNET_PROTOCOL_V1.md")
    trace = csv_rows(integration / "stage_trace.csv")
    if [r["filename"] for r in trace] != names:
        raise AssertionError("Integrated trace identity mismatch")
    if any(not np.isclose(float(trace[i]["birdnet_max_confidence"]), confidence[i])
           or not np.isclose(float(trace[i]["sns_acoustic_difference_normalized"]), novelty[i])
           for i in range(150)):
        raise AssertionError("Integrated score mismatch")
    events = construct_events(rows)
    source_index = {name: i for i, name in enumerate(names)}
    confidence_event = np.array([confidence[source_index[e["audio_filename"]]] for e in events])
    novelty_event = np.array([novelty[source_index[e["audio_filename"]]] for e in events])
    profiles_event = np.stack([profiles[source_index[e["audio_filename"]]] for e in events])
    total_input_bytes = sum(e["original_ogg_bytes"] for e in events)
    close_s = max(e["fog_arrival_s"] for e in events) + BATCH_CLOSE_DELAY_SECONDS
    event_fields = list(events[0])
    decisions = []
    timeline = []
    metrics = []
    for gate in (False, True):
        eligible = eligible_indices(events, gate)
        if len(eligible) != (20 if gate else 21):
            raise AssertionError("Exact gate did not remove exactly one synthetic repeat")
        for policy, cap_pct, seeds in (
                ("full_transmission", 100, (0,)),
                ("smallest_first", 50, (0,)),
                ("confidence_first", 50, (0,)),
                ("afc", 50, (0,)),
                ("predicted_label_coverage", 50, (0,)),
                ("random", 50, tuple(range(10)))):
            for seed in seeds:
                cap = total_input_bytes * cap_pct // 100
                chosen = select_policy(events, eligible, cap, policy, confidence_event,
                                       novelty_event, profiles_event, seed)
                run_id = f"strc{int(gate)}_{policy}_s{seed:02d}_b{cap_pct:03d}"
                selected_rank = {idx: rank for rank, idx in enumerate(chosen, start=1)}
                for i, event in enumerate(events):
                    decision = ("strc_exact_removed" if i not in eligible else
                                "upload" if i in selected_rank else "budget_held")
                    decisions.append({"run_id": run_id, "observation_id": event["observation_id"],
                                      "decision": decision,
                                      "selection_rank": selected_rank.get(i, ""),
                                      "original_ogg_bytes": event["original_ogg_bytes"]})
                ready = close_s
                receipts = []
                for rank, i in enumerate(chosen, start=1):
                    event = events[i]
                    start = ready
                    finish = start + event["original_ogg_bytes"] * 8 / LINK_BITS_PER_SECOND
                    received = finish + PROPAGATION_SECONDS
                    timeline.append({"run_id": run_id, "selection_rank": rank,
                                     "observation_id": event["observation_id"],
                                     "synthetic_sensor_id": event["synthetic_sensor_id"],
                                     "synthetic_capture_s": event["synthetic_capture_s"],
                                     "fog_arrival_s": event["fog_arrival_s"],
                                     "fog_batch_close_s": close_s,
                                     "upload_start_s": start, "upload_finish_s": finish,
                                     "cloud_received_s": received,
                                     "original_ogg_bytes": event["original_ogg_bytes"]})
                    if received < finish or start < close_s:
                        raise AssertionError("Invalid modeled queue timeline")
                    ready = finish
                    receipts.append(received - event["synthetic_capture_s"])
                selected_bytes = sum(events[i]["original_ogg_bytes"] for i in chosen)
                unique_sources = {events[i]["source_recording_id"] for i in chosen}
                species_retained = {events[i]["metadata_primary_species"] for i in chosen}
                metrics.append({"run_id": run_id, "strc_exact_enabled": gate,
                                "policy": policy, "random_seed": seed,
                                "byte_cap_percent": cap_pct, "byte_cap": cap,
                                "input_observations": len(events),
                                "input_ogg_bytes": total_input_bytes,
                                "post_strc_observations": len(eligible),
                                "strc_exact_removed_observations": len(events) - len(eligible),
                                "selected_observations": len(chosen),
                                "modeled_cloud_upload_bytes": selected_bytes,
                                "modeled_byte_reduction_fraction": 1 - selected_bytes / total_input_bytes,
                                "unique_source_recordings_delivered": len(unique_sources),
                                "metadata_species_represented": len(species_retained),
                                "modeled_mean_capture_to_receive_s": float(np.mean(receipts)) if receipts else 0.0,
                                "modeled_p95_capture_to_receive_s": float(np.percentile(receipts, 95)) if receipts else 0.0})
    full_off = next(r for r in metrics if r["policy"] == "full_transmission" and not r["strc_exact_enabled"])
    full_on = next(r for r in metrics if r["policy"] == "full_transmission" and r["strc_exact_enabled"])
    if (full_off["selected_observations"] != 21 or full_on["selected_observations"] != 20
            or full_off["unique_source_recordings_delivered"] != 20
            or full_on["unique_source_recordings_delivered"] != 20
            or full_off["modeled_cloud_upload_bytes"] - full_on["modeled_cloud_upload_bytes"]
            != events[-1]["original_ogg_bytes"]):
        raise AssertionError("Full-budget exact-copy accounting")
    args.output_dir.mkdir(parents=True)
    write_csv(args.output_dir / "synthetic_observations.csv", events, event_fields)
    write_csv(args.output_dir / "decisions.csv", decisions,
              ["run_id", "observation_id", "decision", "selection_rank", "original_ogg_bytes"])
    write_csv(args.output_dir / "timeline.csv", timeline,
              ["run_id", "selection_rank", "observation_id", "synthetic_sensor_id",
               "synthetic_capture_s", "fog_arrival_s", "fog_batch_close_s",
               "upload_start_s", "upload_finish_s", "cloud_received_s", "original_ogg_bytes"])
    write_csv(args.output_dir / "metrics.csv", metrics, list(metrics[0]))
    config = {"experiment_id": "FOG-SIM-5-v1", "simulation_only": True,
              "sensor_count": 5, "fog_nodes": 1, "cloud_receivers": 1,
              "sensor_to_fog_s": SENSOR_TO_FOG_SECONDS,
              "batch_close_delay_s": BATCH_CLOSE_DELAY_SECONDS,
              "fog_to_cloud_link_bits_per_s": LINK_BITS_PER_SECOND,
              "fog_to_cloud_propagation_s": PROPAGATION_SECONDS,
              "packet_loss_probability": 0, "network_overhead_bytes": 0,
              "model_inference": "cached, not timed", "sns": "acoustic difference, not biological rarity",
              "near_strc": "disabled after failed validation",
              "input_observations": len(events), "unique_real_source_recordings": 20,
              "synthetic_exact_repeat_observations": 1,
              "input_ogg_bytes": total_input_bytes,
              "fog_batch_close_s": close_s}
    (args.output_dir / "simulation_config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    provenance = {"created_utc": datetime.now(timezone.utc).isoformat(),
                  "python": sys.version, "model_version": score_provenance["model_version"],
                  "input_sha256": {"protocol": sha(PROTOCOL), "script": sha(Path(__file__)),
                                   "manifest": sha(manifest),
                                   "integrated_trace": sha(integration / "stage_trace.csv"),
                                   "score_provenance": sha(scores / "provenance.json"),
                                   "similarity": sha(baseline / "similarity.npy")},
                  "output_sha256": {name: sha(args.output_dir / name) for name in
                                    ("synthetic_observations.csv", "decisions.csv", "timeline.csv",
                                     "metrics.csv", "simulation_config.json")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"run_count": len(metrics), "input_observations": len(events),
                      "input_bytes": total_input_bytes,
                      "full_no_strc_bytes": full_off["modeled_cloud_upload_bytes"],
                      "full_exact_strc_bytes": full_on["modeled_cloud_upload_bytes"],
                      "full_unique_sources_both": 20}, indent=2))


if __name__ == "__main__":
    main()
