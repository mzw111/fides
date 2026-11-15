"""Reserve 250 author-distinct BirdCLEF recordings by the fixed v2 rule."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import unicodedata
import zipfile


SEED = "fides-third-v1"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def norm_author(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).split()).casefold()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata", type=Path, required=True)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--pilot-manifest", type=Path, required=True)
    p.add_argument("--reserved-manifest", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    prior = read_csv(args.pilot_manifest) + read_csv(args.reserved_manifest)
    used_ids = {r["xc_recording_id"] for r in prior}
    used_authors = {norm_author(r["author"]) for r in prior if norm_author(r["author"])}
    if not prior or not used_ids or not used_authors:
        raise ValueError("Prior manifests must contain IDs and authors")
    metadata = read_csv(args.metadata)
    basename_count = Counter(Path(r["filename"]).name for r in metadata)
    with zipfile.ZipFile(args.archive) as archive:
        archive_members = set(archive.namelist())
        candidates = defaultdict(list)
        failure_counts = Counter()
        for row in metadata:
            name = Path(row["filename"]).name
            xc_id = Path(name).stem
            author = norm_author(row["author"])
            member = "train_audio/" + row["filename"].replace("\\", "/")
            if xc_id in used_ids or author in used_authors:
                failure_counts["prior ID or author"] += 1
                continue
            if (basename_count[name] != 1 or member not in archive_members or
                not name.lower().endswith(".ogg") or
                not row["scientific_name"].strip() or not author or
                not row["license"].strip() or not row["url"].strip()):
                failure_counts["missing required identity, metadata or archive member"] += 1
                continue
            candidates[row["scientific_name"]].append((row, author, member))
        rank = sorted(candidates, key=lambda species: (-len({a for _, a, _ in candidates[species]}), species))
        selected = []
        chosen_authors = set()
        chosen_species = []
        for species in rank:
            ordered = sorted(candidates[species], key=lambda item:
                             hashlib.sha256(f"{SEED}|{species}|{item[1]}|{item[2]}".encode()).hexdigest())
            group = []
            local_authors = set()
            for row, author, member in ordered:
                if author in chosen_authors or author in local_authors:
                    continue
                group.append((row, author, member))
                local_authors.add(author)
                if len(group) == 10:
                    break
            if len(group) != 10:
                continue
            selected.extend(group)
            chosen_authors.update(local_authors)
            chosen_species.append(species)
            if len(chosen_species) == 25:
                break
        if len(selected) != 250 or len(chosen_species) != 25 or len(chosen_authors) != 250:
            raise RuntimeError(f"Fixed 25x10 design unavailable: {len(chosen_species)} species, {len(selected)} files")
        names = [Path(member).name for _, _, member in selected]
        if len(set(names)) != 250 or {Path(name).stem for name in names} & used_ids:
            raise AssertionError("Selected ID collision")
        output = args.output_dir
        audio_dir = output / "audio"
        audio_dir.mkdir(parents=True, exist_ok=False)
        extracted = []
        for index, (row, author, member) in enumerate(selected, 1):
            target = audio_dir / Path(member).name
            info = archive.getinfo(member)
            with archive.open(info, "r") as source, target.open("xb") as dest:
                shutil.copyfileobj(source, dest, 1024 * 1024)
            if target.stat().st_size != info.file_size:
                raise RuntimeError(f"Extracted size mismatch: {member}")
            extracted.append({"filename": target.name, "archive_member": member,
                              "normalized_author": author, "sha256": sha256(target),
                              "bytes": target.stat().st_size})
            if index % 50 == 0:
                print(f"Extracted and hashed {index}/250", flush=True)
    # Metadata is copied as source rows for inspection; validate_dataset.py
    # independently rejoins all extracted files to the original metadata CSV.
    selected_rows = [row for row, _, _ in selected]
    write_csv(output / "candidate_metadata.csv", selected_rows, list(metadata[0]))
    archive_digest = sha256(args.archive)
    (output / "archive_extraction.json").write_text(json.dumps({
        "archive_path": str(args.archive), "archive_bytes": args.archive.stat().st_size,
        "archive_sha256": archive_digest, "files": extracted}, indent=2) + "\n", encoding="utf-8")
    (output / "reservation.json").write_text(json.dumps({
        "rule": "research/THIRD_COHORT_PROTOCOL_V2.md", "seed": SEED,
        "recordings": len(selected), "species": len(chosen_species),
        "species_names": chosen_species, "authors": len(chosen_authors),
        "prior_pilot_manifest_sha256": sha256(args.pilot_manifest),
        "prior_reserved_manifest_sha256": sha256(args.reserved_manifest),
        "metadata_sha256": sha256(args.metadata),
        "archive_sha256": archive_digest,
        "script_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(Path(__file__).with_name("THIRD_COHORT_PROTOCOL_V2.md")),
        "eligibility_rejection_counts": dict(failure_counts),
        "note": "No model or policy outcomes used in selection; decode validation follows separately."},
        indent=2) + "\n", encoding="utf-8")
    print(f"Reserved {len(selected)} recordings, {len(chosen_species)} species, {len(chosen_authors)} authors")


if __name__ == "__main__":
    main()
