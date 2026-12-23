
from model.predictor import IntentPredictor


class PersonalIntentClassifier:

    def __init__(self):
        self.predictor = IntentPredictor()

    def classify(self, question):

        if not isinstance(question, str) or not question.strip():
            return {
                "intent": "Unknown questions",
                "confidence": 0.0,
                "scores": {}
            }

        result = self.predictor.predict(question.strip())

        return {
            "intent": result.get("intent", "Unknown questions"),
            "confidence": float(result.get("confidence", 0.0)),
            "scores": result.get("scores", {})
        }
