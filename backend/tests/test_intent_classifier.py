import unittest
from app.nlp.intent_classifier import FastIntentClassifier
from app.nlp.intent_types import IntentType


class TestIntentClassifier(unittest.TestCase):

    def test_greeting_is_classified_as_greeting_with_high_confidence(self):
        result = FastIntentClassifier.classify_with_confidence("hi there")
        self.assertEqual(result.intent, IntentType.GREETING)
        self.assertGreaterEqual(result.confidence, 0.9)

    def test_small_talk_is_detected(self):
        result = FastIntentClassifier.classify_with_confidence("how are you doing today?")
        self.assertEqual(result.intent, IntentType.SMALL_TALK)
        self.assertGreaterEqual(result.confidence, 0.8)

    def test_quick_question_is_detected(self):
        result = FastIntentClassifier.classify_with_confidence("What is a phishing email?")
        self.assertEqual(result.intent, IntentType.QUICK_QUESTION)
        self.assertGreaterEqual(result.confidence, 0.7)

    def test_threat_intelligence_is_detected(self):
        result = FastIntentClassifier.classify_with_confidence("Give me threat intelligence on Lazarus threat group")
        self.assertEqual(result.intent, IntentType.THREAT_INTELLIGENCE)
        self.assertGreaterEqual(result.confidence, 0.75)


if __name__ == "__main__":
    unittest.main()
