import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from scoring import score  # noqa: E402


class RecordingModel:
    """Stands in for Detoxify: scores each text by its length and records every batch."""

    def __init__(self):
        self.batches = []

    def predict(self, texts):
        self.batches.append(list(texts))
        # Like Detoxify, which returns a plain number instead of a list for a batch of one.
        unwrap = (lambda v: v[0]) if len(texts) == 1 else (lambda v: v)
        return {"toxicity": unwrap([len(t) for t in texts]), "insult": unwrap([-len(t) for t in texts])}


class ScoreTest(unittest.TestCase):
    def test_tags_are_split_into_batches_and_joined_text_goes_alone(self):
        model = RecordingModel()
        score(model, ["a", "bb", "ccc"], batch_size=2)
        self.assertEqual(model.batches, [["a", "bb"], ["ccc"], ["a bb ccc"]])

    def test_results_keep_order_with_joined_text_last(self):
        result = score(RecordingModel(), ["a", "bb", "ccc"], batch_size=2)
        self.assertEqual(
            result,
            [
                {"a": {"toxicity": 1, "insult": -1}},
                {"bb": {"toxicity": 2, "insult": -2}},
                {"ccc": {"toxicity": 3, "insult": -3}},
                {"a bb ccc": {"toxicity": 8, "insult": -8}},
            ],
        )

    def test_no_tags_still_scores_the_empty_joined_text(self):
        result = score(RecordingModel(), [], batch_size=2)
        self.assertEqual(result, [{"": {"toxicity": 0, "insult": 0}}])


if __name__ == "__main__":
    unittest.main()
