"""Standard-library tests for preprocessing and group-aware splitting."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from fake_job_trap.preprocessing import (  # noqa: E402
    ConflictingLabelsError,
    EmptyTextError,
    InvalidLabelError,
    MissingLabelError,
    ProcessedRecord,
    combine_text_fields,
    load_raw_csv,
    normalize_label,
    preprocess_rows,
    split_grouped,
    verify_no_split_leakage,
    run_pipeline,
)


def make_row(
    *,
    title: str = "Analyst",
    description: str = "Build reports.",
    label: object = 0,
    **overrides: object,
) -> dict[str, object]:
    row: dict[str, object] = {
        "job_id": "1",
        "title": title,
        "location": "US",
        "department": "",
        "salary_range": "",
        "company_profile": "",
        "description": description,
        "requirements": "",
        "benefits": "",
        "telecommuting": "0",
        "has_company_logo": "1",
        "has_questions": "0",
        "employment_type": "",
        "required_experience": "",
        "required_education": "",
        "industry": "",
        "function": "",
        "fraudulent": label,
    }
    row.update(overrides)
    return row


class LabelAndTextValidationTests(unittest.TestCase):
    def test_label_mapping_is_explicit(self) -> None:
        self.assertEqual(normalize_label("0"), 0)
        self.assertEqual(normalize_label("real"), 0)
        self.assertEqual(normalize_label("1"), 1)
        self.assertEqual(normalize_label("fraudulent"), 1)

    def test_missing_label_is_rejected(self) -> None:
        with self.assertRaises(MissingLabelError):
            preprocess_rows([make_row(label="")])

    def test_invalid_label_is_rejected(self) -> None:
        with self.assertRaises(InvalidLabelError):
            preprocess_rows([make_row(label="unknown")])

    def test_empty_selected_text_is_rejected(self) -> None:
        with self.assertRaises(EmptyTextError):
            preprocess_rows([make_row(title="", description="")])

    def test_combination_preserves_context_and_normalizes_urls(self) -> None:
        row = make_row(
            title="Senior Analyst",
            description="Earn $55,000. #URL_abc123#",
        )
        text = combine_text_fields(row)
        self.assertIn("title: senior analyst", text)
        self.assertIn("description: earn $55,000.", text)
        self.assertIn("url_token", text)
        self.assertNotIn("#url_abc123#", text)


class DuplicateAndSplitTests(unittest.TestCase):
    def test_exact_text_duplicates_are_collapsed_and_counted(self) -> None:
        first = make_row(job_id="1")
        duplicate = make_row(job_id="2", title="  ANALYST  ", description="Build   reports.")
        records, report = preprocess_rows([first, duplicate])
        self.assertEqual(len(records), 1)
        self.assertEqual(report.exact_duplicate_text_groups, 1)
        self.assertEqual(report.duplicate_rows_removed, 1)
        self.assertEqual(records[0].duplicate_count, 2)

    def test_conflicting_duplicate_labels_are_rejected(self) -> None:
        first = make_row(job_id="1", label=0)
        duplicate = make_row(job_id="2", label=1)
        with self.assertRaises(ConflictingLabelsError):
            preprocess_rows([first, duplicate])

    def test_group_is_assigned_wholly_to_one_split(self) -> None:
        shared = ProcessedRecord("same normalized text", 0, "shared", 2)
        records = [
            shared,
            ProcessedRecord("another legitimate text", 0, "legit2"),
            ProcessedRecord("fraud text one", 1, "fraud1"),
            ProcessedRecord("fraud text two", 1, "fraud2"),
        ]
        splits = split_grouped(records, seed=7)
        assignments = {
            split: {record.group_id for record in values}
            for split, values in splits.items()
        }
        self.assertEqual(sum("shared" in ids for ids in assignments.values()), 1)
        self.assertEqual(
            verify_no_split_leakage(splits),
            {"normalized_text_overlap": 0, "group_overlap": 0},
        )

    def test_same_seed_produces_identical_split_membership(self) -> None:
        rows = [
            make_row(job_id=str(index), title=f"Role {index}", label=index % 2)
            for index in range(40)
        ]
        records, _ = preprocess_rows(rows)
        first = split_grouped(records, seed=42)
        second = split_grouped(records, seed=42)
        membership = lambda value: {
            name: [record.group_id for record in split]
            for name, split in value.items()
        }
        self.assertEqual(membership(first), membership(second))


class ActualDatasetIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_path = PROJECT_ROOT / "data" / "raw" / "balanced.csv"
        if not cls.raw_path.is_file():
            raise unittest.SkipTest("Local raw dataset is not present.")

    def test_actual_dataset_validates_deduplicates_and_splits_without_leakage(self) -> None:
        rows = load_raw_csv(self.raw_path)
        self.assertEqual(len(rows), 1732)
        records, report = preprocess_rows(rows)
        self.assertEqual(report.class_distribution_before_deduplication, {"0": 866, "1": 866})
        self.assertEqual(report.exact_duplicate_text_groups, 54)
        self.assertEqual(report.duplicate_rows_removed, 190)
        self.assertEqual(report.conflicting_label_groups, 0)
        self.assertEqual(report.rows_after_deduplication, 1542)
        self.assertEqual(
            report.class_distribution_after_deduplication, {"0": 829, "1": 713}
        )

        splits = split_grouped(records, seed=42)
        self.assertEqual(
            {name: len(values) for name, values in splits.items()},
            {"train": 1079, "validation": 232, "test": 231},
        )
        self.assertEqual(
            verify_no_split_leakage(splits),
            {"normalized_text_overlap": 0, "group_overlap": 0},
        )
        expected_classes = {
            "train": {0: 580, 1: 499},
            "validation": {0: 125, 1: 107},
            "test": {0: 124, 1: 107},
        }
        for split_name, split in splits.items():
            counts = {
                label: sum(record.label == label for record in split)
                for label in (0, 1)
            }
            self.assertEqual(counts, expected_classes[split_name])

    def test_actual_pipeline_outputs_are_reproducible_for_same_seed(self) -> None:
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            run_pipeline(self.raw_path, Path(first_dir), seed=42)
            run_pipeline(self.raw_path, Path(second_dir), seed=42)
            for filename in ("train.csv", "validation.csv", "test.csv"):
                first_bytes = (Path(first_dir) / filename).read_bytes()
                second_bytes = (Path(second_dir) / filename).read_bytes()
                self.assertEqual(first_bytes, second_bytes)


if __name__ == "__main__":
    unittest.main()
