"""Reproducible preprocessing and duplicate-aware splitting for the job dataset.

This module uses only Python's standard library. It never writes to the raw
source file. The processed CSVs contain only model text and the binary label;
group identifiers and data-quality metadata are written separately.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
import random
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Mapping, Sequence


TEXT_FIELDS = (
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits",
)
TARGET_FIELD = "fraudulent"
ID_FIELDS = ("job_id",)
LABEL_MAPPING = {
    "0": 0,
    "0.0": 0,
    "real": 0,
    "legitimate": 0,
    "1": 1,
    "1.0": 1,
    "fake": 1,
    "fraudulent": 1,
}
SPLIT_RATIOS = {"train": 0.70, "validation": 0.15, "test": 0.15}
DEFAULT_SEED = 42
URL_PLACEHOLDER = re.compile(r"#URL_[A-Fa-f0-9]+#", re.IGNORECASE)
URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s<>]+", re.IGNORECASE)
WHITESPACE = re.compile(r"\s+")
MISSING_TEXT_VALUES = {"null", "none", "nan", "n/a"}


class PreprocessingError(ValueError):
    """Base class for invalid dataset input or split configuration."""


class MissingLabelError(PreprocessingError):
    """Raised when one or more input rows have no target label."""


class InvalidLabelError(PreprocessingError):
    """Raised when one or more target labels are outside the documented map."""


class EmptyTextError(PreprocessingError):
    """Raised when an input row has no usable selected text."""


class ConflictingLabelsError(PreprocessingError):
    """Raised when identical normalized text is assigned different labels."""


class SplitLeakageError(PreprocessingError):
    """Raised when a normalized text group crosses split boundaries."""


class DatasetStructureError(PreprocessingError):
    """Raised when the raw CSV lacks required columns or contains no rows."""


@dataclass(frozen=True)
class ProcessedRecord:
    """A de-duplicated model record plus an internal audit group key."""

    text: str
    label: int
    group_id: str
    duplicate_count: int = 1


@dataclass
class PreprocessingReport:
    source_rows: int
    selected_text_fields: list[str]
    target_field: str
    missing_label_rows: int
    invalid_label_rows: int
    empty_text_rows: int
    exact_duplicate_text_groups: int
    duplicate_rows_removed: int
    conflicting_label_groups: int
    rows_after_deduplication: int
    class_distribution_before_deduplication: dict[str, int]
    class_distribution_after_deduplication: dict[str, int]


def normalize_field(value: object) -> str:
    """Normalize one field without removing meaningful words, numbers or punctuation."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value))
    text = html.unescape(text)
    text = text.replace("\ufffd", " ")
    text = URL_PLACEHOLDER.sub(" URL_TOKEN ", text)
    text = URL_PATTERN.sub(" URL_TOKEN ", text)

    # Retain tabs/newlines until whitespace normalization, but remove other
    # Unicode control/format characters that can corrupt token boundaries.
    kept_chars = []
    for char in text:
        category = unicodedata.category(char)
        if category in {"Cc", "Cf"} and char not in "\t\r\n":
            continue
        kept_chars.append(char)
    text = "".join(kept_chars).casefold()
    text = WHITESPACE.sub(" ", text).strip()
    if text in MISSING_TEXT_VALUES:
        return ""
    return text


def combine_text_fields(row: Mapping[str, object]) -> str:
    """Combine only the documented job-ad text fields, in a stable order."""
    parts: list[str] = []
    for field in TEXT_FIELDS:
        value = normalize_field(row.get(field))
        if value:
            parts.append(f"{field}: {value}")
    return " [FIELD] ".join(parts)


def normalize_label(value: object) -> int:
    """Map raw class values to 0=legitimate and 1=fraudulent."""
    if value is None or not str(value).strip():
        raise MissingLabelError("Target label is missing.")
    normalized = str(value).strip().casefold()
    if normalized not in LABEL_MAPPING:
        raise InvalidLabelError(f"Invalid target label: {value!r}")
    return LABEL_MAPPING[normalized]


def group_identifier(normalized_text: str) -> str:
    """Create a non-reversible audit identifier for a normalized text group."""
    return hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()


def load_raw_csv(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV without modifying it and validate the expected schema."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        required = {*TEXT_FIELDS, TARGET_FIELD, *ID_FIELDS}
        missing = sorted(required.difference(columns))
        if missing:
            raise DatasetStructureError(
                "Raw CSV is missing required columns: " + ", ".join(missing)
            )
        rows = list(reader)
    if not rows:
        raise DatasetStructureError("Raw CSV contains no data rows.")
    if any(None in row for row in rows):
        raise DatasetStructureError("One or more CSV rows have extra unnamed fields.")
    return rows


def preprocess_rows(
    rows: Iterable[Mapping[str, object]],
) -> tuple[list[ProcessedRecord], PreprocessingReport]:
    """Validate labels/text and collapse exact normalized-text duplicates.

    Conflicting labels for one normalized text group are reported and cause a
    hard failure. No label is selected or silently changed.
    """
    input_rows = list(rows)
    if not input_rows:
        raise DatasetStructureError("No input rows were provided.")

    missing_label_rows = 0
    invalid_labels: list[str] = []
    empty_text_rows = 0
    normalized_rows: list[tuple[str, int]] = []

    for row_number, row in enumerate(input_rows, start=2):
        raw_label = row.get(TARGET_FIELD)
        try:
            label = normalize_label(raw_label)
        except MissingLabelError:
            missing_label_rows += 1
            continue
        except InvalidLabelError:
            invalid_labels.append(f"row {row_number}: {raw_label!r}")
            continue

        text = combine_text_fields(row)
        if not text:
            empty_text_rows += 1
            continue
        normalized_rows.append((text, label))

    if missing_label_rows:
        raise MissingLabelError(
            f"{missing_label_rows} row(s) have a missing {TARGET_FIELD} label."
        )
    if invalid_labels:
        preview = "; ".join(invalid_labels[:5])
        raise InvalidLabelError(
            f"{len(invalid_labels)} row(s) have invalid {TARGET_FIELD} labels: {preview}"
        )
    if empty_text_rows:
        raise EmptyTextError(
            f"{empty_text_rows} row(s) have no usable selected job-ad text."
        )

    labels_by_text: dict[str, set[int]] = defaultdict(set)
    rows_by_text: dict[str, list[int]] = defaultdict(list)
    for index, (text, label) in enumerate(normalized_rows):
        labels_by_text[text].add(label)
        rows_by_text[text].append(index)

    conflict_texts = [
        text for text, labels in labels_by_text.items() if len(labels) > 1
    ]
    if conflict_texts:
        conflict_ids = [group_identifier(text)[:12] for text in conflict_texts[:5]]
        raise ConflictingLabelsError(
            f"{len(conflict_texts)} normalized-text group(s) have conflicting "
            f"labels. No label was chosen. Group ID prefixes: {', '.join(conflict_ids)}"
        )

    records: list[ProcessedRecord] = []
    before_counts: Counter[int] = Counter(label for _, label in normalized_rows)
    duplicate_group_count = 0
    duplicate_rows_removed = 0
    for text in sorted(rows_by_text):
        indexes = rows_by_text[text]
        label = next(iter(labels_by_text[text]))
        count = len(indexes)
        if count > 1:
            duplicate_group_count += 1
            duplicate_rows_removed += count - 1
        records.append(
            ProcessedRecord(
                text=text,
                label=label,
                group_id=group_identifier(text),
                duplicate_count=count,
            )
        )

    after_counts: Counter[int] = Counter(record.label for record in records)
    report = PreprocessingReport(
        source_rows=len(input_rows),
        selected_text_fields=list(TEXT_FIELDS),
        target_field=TARGET_FIELD,
        missing_label_rows=missing_label_rows,
        invalid_label_rows=len(invalid_labels),
        empty_text_rows=empty_text_rows,
        exact_duplicate_text_groups=duplicate_group_count,
        duplicate_rows_removed=duplicate_rows_removed,
        conflicting_label_groups=0,
        rows_after_deduplication=len(records),
        class_distribution_before_deduplication={
            str(label): before_counts.get(label, 0) for label in (0, 1)
        },
        class_distribution_after_deduplication={
            str(label): after_counts.get(label, 0) for label in (0, 1)
        },
    )
    return records, report


def _largest_remainder_counts(
    count: int, ratios: Mapping[str, float]
) -> dict[str, int]:
    names = tuple(ratios)
    raw = {name: count * ratios[name] for name in names}
    allocated = {name: math.floor(raw[name]) for name in names}
    remaining = count - sum(allocated.values())
    # Stable tie-breaking follows the declared order: train, validation, test.
    order = sorted(
        names,
        key=lambda name: (-(raw[name] - allocated[name]), names.index(name)),
    )
    for name in order[:remaining]:
        allocated[name] += 1
    return allocated


def split_grouped(
    records: Sequence[ProcessedRecord],
    *,
    seed: int = DEFAULT_SEED,
    ratios: Mapping[str, float] = SPLIT_RATIOS,
) -> dict[str, list[ProcessedRecord]]:
    """Stratify labels while assigning each normalized-text group once."""
    if not records:
        raise PreprocessingError("Cannot split an empty dataset.")
    if tuple(ratios) != ("train", "validation", "test"):
        raise PreprocessingError(
            "Split names/order must be train, validation, test."
        )
    if any(value <= 0 for value in ratios.values()) or not math.isclose(
        sum(ratios.values()), 1.0, abs_tol=1e-9
    ):
        raise PreprocessingError("Split ratios must be positive and sum to 1.")

    groups: dict[str, list[ProcessedRecord]] = defaultdict(list)
    for record in records:
        groups[record.group_id].append(record)

    for group_id, group_records in groups.items():
        labels = {record.label for record in group_records}
        texts = {record.text for record in group_records}
        if len(labels) != 1 or len(texts) != 1:
            raise ConflictingLabelsError(
                f"Group {group_id[:12]} contains conflicting text or labels."
            )

    by_label: dict[int, list[str]] = defaultdict(list)
    for group_id, group_records in groups.items():
        by_label[group_records[0].label].append(group_id)

    rng = random.Random(seed)
    assigned: dict[str, str] = {}
    for label in sorted(by_label):
        group_ids = sorted(by_label[label])
        rng.shuffle(group_ids)
        counts = _largest_remainder_counts(len(group_ids), ratios)
        cursor = 0
        for split_name in ratios:
            next_cursor = cursor + counts[split_name]
            for group_id in group_ids[cursor:next_cursor]:
                assigned[group_id] = split_name
            cursor = next_cursor

    output: dict[str, list[ProcessedRecord]] = {
        name: [] for name in ratios
    }
    for group_id in sorted(groups):
        output[assigned[group_id]].extend(groups[group_id])
    for split_records in output.values():
        split_records.sort(key=lambda record: record.group_id)

    verify_no_split_leakage(output)
    return output


def verify_no_split_leakage(
    splits: Mapping[str, Sequence[ProcessedRecord]],
) -> dict[str, int]:
    """Verify that neither normalized text nor its group crosses any split."""
    names = list(splits)
    text_sets = {
        name: {record.text for record in split_records}
        for name, split_records in splits.items()
    }
    group_sets = {
        name: {record.group_id for record in split_records}
        for name, split_records in splits.items()
    }
    text_overlap = 0
    group_overlap = 0
    for index, left in enumerate(names):
        for right in names[index + 1 :]:
            text_overlap += len(text_sets[left] & text_sets[right])
            group_overlap += len(group_sets[left] & group_sets[right])
    if text_overlap or group_overlap:
        raise SplitLeakageError(
            f"Found {text_overlap} normalized-text and {group_overlap} "
            "group overlap(s) across splits."
        )
    return {"normalized_text_overlap": text_overlap, "group_overlap": group_overlap}


def _class_distribution(records: Sequence[ProcessedRecord]) -> dict[str, int]:
    counts = Counter(record.label for record in records)
    return {str(label): counts.get(label, 0) for label in (0, 1)}


def _write_split(path: Path, records: Sequence[ProcessedRecord]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=("text", "label"),
            lineterminator="\n",
        )
        writer.writeheader()
        for record in records:
            writer.writerow({"text": record.text, "label": record.label})


def run_pipeline(
    raw_path: Path,
    output_dir: Path,
    *,
    seed: int = DEFAULT_SEED,
) -> dict[str, object]:
    """Create processed CSV splits and separate configuration/metadata JSON."""
    source_rows = load_raw_csv(raw_path)
    records, report = preprocess_rows(source_rows)
    splits = split_grouped(records, seed=seed)
    leakage = verify_no_split_leakage(splits)

    output_dir.mkdir(parents=True, exist_ok=True)
    split_paths = {
        "train": output_dir / "train.csv",
        "validation": output_dir / "validation.csv",
        "test": output_dir / "test.csv",
    }
    for name, path in split_paths.items():
        _write_split(path, splits[name])

    input_hash = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    config = {
        "config_version": 1,
        "input_path": str(raw_path),
        "selected_text_fields": list(TEXT_FIELDS),
        "excluded_identifier_fields": list(ID_FIELDS),
        "target_field": TARGET_FIELD,
        "label_mapping": {"0": "legitimate", "1": "fraudulent"},
        "normalization": {
            "unicode": "NFKC",
            "case": "casefold",
            "html_entities": "decoded",
            "url_handling": "URLs and EMSCAD URL placeholders mapped to URL_TOKEN",
            "control_characters": "removed except whitespace controls",
            "whitespace": "collapsed to single spaces",
            "punctuation_and_numbers": "preserved",
            "field_joiner": " [FIELD] ",
            "missing_text": "empty optional fields omitted; null-like strings omitted",
        },
        "duplicate_strategy": (
            "group by exact normalized combined text; retain one row only when "
            "all labels agree; abort on conflicting labels"
        ),
        "split_ratios": dict(SPLIT_RATIOS),
        "random_seed": seed,
        "split_strategy": (
            "stratified allocation of whole normalized-text groups using "
            "largest-remainder per-class counts"
        ),
        "output_columns": ["text", "label"],
        "model_input_columns": ["text"],
        "artifacts": {
            "train": str(split_paths["train"]),
            "validation": str(split_paths["validation"]),
            "test": str(split_paths["test"]),
        },
        "raw_dataset_redistribution": "prohibited unless separately authorized",
        "source_lineage": "EMSCAD-derived; original dataset-specific rights unverified",
    }
    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_file": str(raw_path),
        "raw_file_sha256": input_hash,
        "source_rows": report.source_rows,
        "rows_after_deduplication": report.rows_after_deduplication,
        "missing_label_rows": report.missing_label_rows,
        "invalid_label_rows": report.invalid_label_rows,
        "empty_text_rows": report.empty_text_rows,
        "exact_duplicate_text_groups": report.exact_duplicate_text_groups,
        "duplicate_rows_removed": report.duplicate_rows_removed,
        "conflicting_label_groups": report.conflicting_label_groups,
        "class_distribution_before_deduplication": (
            report.class_distribution_before_deduplication
        ),
        "class_distribution_after_deduplication": (
            report.class_distribution_after_deduplication
        ),
        "splits": {
            name: {
                "rows": len(split_records),
                "class_distribution": _class_distribution(split_records),
                "fraction_of_deduplicated_rows": (
                    len(split_records) / len(records)
                ),
            }
            for name, split_records in splits.items()
        },
        "leakage_check": {
            **leakage,
            "passed": True,
            "checked_pairs": ["train-validation", "train-test", "validation-test"],
        },
        "model_trained": False,
    }
    (output_dir / "preprocessing_config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (output_dir / "split_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare duplicate-aware data splits; does not train a model."
    )
    root = Path(__file__).resolve().parents[2]
    parser.add_argument(
        "--raw",
        type=Path,
        default=root / "data" / "raw" / "balanced.csv",
        help="Path to the untouched raw CSV.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=root / "data" / "processed",
        help="Directory for processed splits and metadata.",
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    metadata = run_pipeline(args.raw, args.output_dir, seed=args.seed)
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
