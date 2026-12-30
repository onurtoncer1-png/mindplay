import unittest

from learning_engine.engine import (
    generate_fallback_activity, recommend_next_level, score_activity, validate_activity
)

class LearningEngineTests(unittest.TestCase):
    def test_fallback_has_five_questions(self):
        activity = generate_fallback_activity("space", "beginner")
        self.assertEqual(len(activity.questions), 5)
        self.assertEqual(activity.topic_id, "space")

    def test_unsupported_topic_and_level_rejected(self):
        with self.assertRaises(ValueError):
            generate_fallback_activity("politics", "beginner")
        with self.assertRaises(ValueError):
            generate_fallback_activity("space", "expert")

    def test_activity_schema_accepts_fallback(self):
        activity = generate_fallback_activity("space", "beginner")
        validate_activity({
            "topic_id": activity.topic_id,
            "level": activity.level,
            "questions": [{
                "prompt": q.prompt, "choices": q.choices,
                "correct_index": q.correct_index, "explanation": q.explanation
            } for q in activity.questions]
        })

    def test_schema_rejects_bad_answer_index(self):
        with self.assertRaises(ValueError):
            validate_activity({"topic_id": "space", "level": "beginner", "questions": [
                {"prompt": "Soru?", "choices": ["A", "B"], "correct_index": 2, "explanation": "Açıklama"}
            ] * 5})

    def test_server_side_scoring(self):
        activity = generate_fallback_activity("space", "beginner")
        answers = [q.correct_index for q in activity.questions]
        result = score_activity(activity, answers)
        self.assertEqual(result, {"correct": 5, "total": 5, "score_percent": 100})

    def test_scoring_rejects_out_of_range_answer(self):
        activity = generate_fallback_activity("space", "beginner")
        with self.assertRaises(ValueError):
            score_activity(activity, [99, 0, 0, 0, 0])

    def test_adaptive_thresholds(self):
        self.assertEqual(recommend_next_level("beginner", 80)["level"], "intermediate")
        self.assertEqual(recommend_next_level("advanced", 20)["level"], "intermediate")
        self.assertEqual(recommend_next_level("intermediate", 60)["level"], "intermediate")

    def test_invalid_score_rejected(self):
        with self.assertRaises(ValueError):
            recommend_next_level("beginner", 101)

if __name__ == "__main__":
    unittest.main()


import unittest

from learning_engine.engine import generate_fallback_activity
from learning_engine.service import create_activity


class FakeProvider:
    def __init__(self, payload=None, error=None):
        self.payload = payload
        self.error = error
        self.calls = 0

    def generate_activity(self, *, topic_id, level, locale):
        self.calls += 1
        if self.error:
            raise self.error
        return self.payload


def payload_from_fallback():
    activity = generate_fallback_activity("space", "beginner")
    return {
        "activity_id": "provider-space-beginner-v1",
        "topic_id": activity.topic_id,
        "level": activity.level,
        "learning_objective": activity.learning_objective,
        "questions": [{
            "prompt": q.prompt,
            "choices": list(q.choices),
            "correct_index": q.correct_index,
            "explanation": q.explanation,
        } for q in activity.questions],
    }


class ActivityServiceTests(unittest.TestCase):
    def test_no_provider_uses_fallback_without_external_call(self):
        activity, origin = create_activity("space", "beginner")
        self.assertEqual(origin, "fallback")
        self.assertEqual(len(activity.questions), 5)

    def test_valid_provider_payload_is_converted(self):
        provider = FakeProvider(payload_from_fallback())
        activity, origin = create_activity("space", "beginner", provider=provider)
        self.assertEqual(origin, "provider")
        self.assertEqual(activity.activity_id, "provider-space-beginner-v1")
        self.assertEqual(provider.calls, 1)

    def test_provider_exception_uses_fallback(self):
        provider = FakeProvider(error=TimeoutError("provider timeout"))
        activity, origin = create_activity("space", "beginner", provider=provider)
        self.assertEqual(origin, "fallback")
        self.assertTrue(activity.activity_id.startswith("fallback-"))

    def test_invalid_provider_payload_uses_fallback(self):
        provider = FakeProvider({"topic_id": "space", "level": "beginner", "questions": []})
        activity, origin = create_activity("space", "beginner", provider=provider)
        self.assertEqual(origin, "fallback")
        self.assertEqual(len(activity.questions), 5)

    def test_invalid_request_is_not_hidden_by_fallback(self):
        with self.assertRaises(ValueError):
            create_activity("unknown-topic", "beginner")


if __name__ == "__main__":
    unittest.main()
