"""Unit tests for the PyTorch BiLSTM pipeline using only synthetic examples."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch
from torch.utils.data import DataLoader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from fake_job_trap.evaluation import binary_metrics  # noqa: E402
from fake_job_trap.inference import LABEL_NAMES, load_model_artifacts, predict_texts  # noqa: E402
from fake_job_trap.model import BiLSTMClassifier  # noqa: E402
from fake_job_trap.model_data import JobRecord, JobTextDataset, collate_job_batch  # noqa: E402
from fake_job_trap.preprocessing import normalize_field  # noqa: E402
from fake_job_trap.text_vectorizer import Vocabulary, normalize_model_text  # noqa: E402


class TextPreparationTests(unittest.TestCase):
    def test_vocabulary_uses_only_supplied_training_text(self) -> None:
        vocabulary = Vocabulary.fit(
            ["training phrase", "another training posting"],
            fitted_on="train only",
        )
        self.assertEqual(vocabulary.fitted_on, "train only")
        self.assertIn("training", vocabulary.token_to_id)
        encoded, _ = vocabulary.encode("validation_only_token", 4)
        self.assertIn(vocabulary.unknown_id, encoded)
        self.assertNotIn("validation_only_token", vocabulary.token_to_id)

    def test_post_padding_and_truncation(self) -> None:
        vocabulary = Vocabulary.fit(["alpha beta gamma delta"])
        short_ids, short_length = vocabulary.encode("alpha beta", 5)
        self.assertEqual(short_length, 2)
        self.assertEqual(short_ids[-3:], [vocabulary.pad_id] * 3)

        long_ids, long_length = vocabulary.encode("alpha beta gamma delta", 2)
        self.assertEqual(long_length, 2)
        self.assertEqual(long_ids, [vocabulary.token_to_id["alpha"], vocabulary.token_to_id["beta"]])

    def test_training_and_inference_use_same_normalizer(self) -> None:
        processed_text = "title: senior analyst [FIELD] description: earn $55,000. url_token"
        self.assertEqual(normalize_model_text(processed_text), normalize_field(processed_text))
        self.assertEqual(normalize_model_text("  APPLY&nbsp; NOW  "), "apply now")

    def test_vocabulary_round_trip(self) -> None:
        vocabulary = Vocabulary.fit(["a sample job advertisement"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "vocabulary.json"
            vocabulary.save(path)
            loaded = Vocabulary.load(path)
        self.assertEqual(loaded.token_to_id, vocabulary.token_to_id)
        self.assertEqual(loaded.fitted_on, vocabulary.fitted_on)


class DatasetAndModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.records = [
            JobRecord("title: analyst [field] description: build reports", 0),
            JobRecord("title: remote agent [field] description: send a deposit", 1),
        ]
        self.vocabulary = Vocabulary.fit([record.text for record in self.records])
        self.dataset = JobTextDataset(self.records, self.vocabulary, sequence_length=12)

    def test_dataset_and_dataloader_output(self) -> None:
        tokens, length, label = self.dataset[0]
        self.assertEqual(tokens.shape, (int(length),))
        self.assertGreater(int(length), 0)
        self.assertEqual(float(label), 0.0)

        batch_tokens, batch_lengths, batch_labels = next(
            iter(
                DataLoader(
                    self.dataset,
                    batch_size=2,
                    shuffle=False,
                    collate_fn=collate_job_batch,
                )
            )
        )
        self.assertEqual(tuple(batch_tokens.shape), (2, int(batch_lengths.max())))
        self.assertEqual(tuple(batch_lengths.shape), (2,))
        self.assertEqual(tuple(batch_labels.shape), (2,))
        self.assertTrue(torch.all(batch_tokens[0, int(batch_lengths[0]):] == 0))

    def test_model_output_shape_and_cpu_forward(self) -> None:
        model = BiLSTMClassifier(vocab_size=len(self.vocabulary.token_to_id))
        tokens, lengths, _ = collate_job_batch([self.dataset[0], self.dataset[1]])
        logits = model(tokens, lengths)
        self.assertEqual(tuple(logits.shape), (2,))
        self.assertEqual(logits.device.type, "cpu")

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA device is not available.")
    def test_model_forward_on_cuda(self) -> None:
        model = BiLSTMClassifier(vocab_size=len(self.vocabulary.token_to_id)).cuda()
        tokens, lengths, _ = collate_job_batch([self.dataset[0], self.dataset[1]])
        tokens = tokens.cuda()
        lengths = lengths.cuda()
        logits = model(tokens, lengths)
        torch.cuda.synchronize()
        self.assertEqual(tuple(logits.shape), (2,))
        self.assertEqual(logits.device.type, "cuda")

    def test_checkpoint_loading_and_prediction_label_mapping(self) -> None:
        config = {
            "vocab_size": len(self.vocabulary.token_to_id),
            "embedding_dim": 64,
            "hidden_size": 32,
            "dropout": 0.35,
            "padding_idx": 0,
            "sequence_length": 12,
        }
        original = BiLSTMClassifier(vocab_size=config["vocab_size"])
        with tempfile.TemporaryDirectory() as directory:
            model_dir = Path(directory)
            self.vocabulary.save(model_dir / "vocabulary.json")
            (model_dir / "model_config.json").write_text(json.dumps(config), encoding="utf-8")
            torch.save(
                {"model_state_dict": original.state_dict(), "format_version": 1},
                model_dir / "bilstm_best.pt",
            )
            loaded, vocabulary, loaded_config = load_model_artifacts(
                model_dir, device=torch.device("cpu")
            )
            results = predict_texts(
                loaded,
                vocabulary,
                ["title: analyst [field] description: build reports"],
                sequence_length=int(loaded_config["sequence_length"]),
                device=torch.device("cpu"),
            )

        self.assertEqual(len(results), 1)
        self.assertIn(results[0]["label"], (0, 1))
        self.assertEqual(results[0]["label_name"], LABEL_NAMES[results[0]["label"]])
        self.assertGreaterEqual(float(results[0]["score"]), 0.0)
        self.assertLessEqual(float(results[0]["score"]), 1.0)
        self.assertIn("uncalibrated", str(results[0]["score_interpretation"]))


class EvaluationMetricTests(unittest.TestCase):
    def test_binary_metrics_and_roc_auc(self) -> None:
        metrics = binary_metrics([0, 0, 1, 1], [0.1, 0.8, 0.7, 0.9])
        self.assertEqual(metrics["confusion_matrix"], [[1, 1], [0, 2]])
        self.assertEqual(metrics["fraud_class"]["precision"], 2 / 3)
        self.assertEqual(metrics["fraud_class"]["recall"], 1.0)
        self.assertAlmostEqual(float(metrics["roc_auc"]), 0.75)


if __name__ == "__main__":
    unittest.main()
