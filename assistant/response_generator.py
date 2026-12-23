
from assistant.knowledge_base import PersonalKnowledgeBase
from assistant.intent_classifier import PersonalIntentClassifier
from assistant.response_generator import ResponseGenerator


class PersonalAI:

    def __init__(self):
        self.knowledge = PersonalKnowledgeBase()
        self.classifier = PersonalIntentClassifier()
        self.generator = ResponseGenerator()

    def ask(self, question):

        if not isinstance(question, str) or not question.strip():
            return "Please enter a valid question."

        question = question.strip()
        q = question.lower()

        # AI intent prediction
        result = self.classifier.classify(question)

        intent = result["intent"]
        confidence = result["confidence"]

        # Direct keyword routing
        keyword_rules = {
            "GitHub": [
                "github", "repository", "repositories",
                "repo", "repos"
            ],

            "LinkedIn": [
                "linkedin", "professional profile"
            ],

            "Certifications": [
                "certification", "certifications",
                "certificate", "certificates", "certified"
            ],

            "Internship": [
                "internship", "intern", "training experience"
            ],

            "Career goals": [
                "career goal", "career ambition",
                "future goal", "professional goal"
            ],

            "Career interests": [
                "career interest", "professional interest"
            ],

            "Projects": [
                "project", "projects", "built",
                "developed", "my work"
            ],

            "Programming skills": [
                "programming", "coding skills",
                "programming languages"
            ],

            "AI and ML knowledge": [
                "artificial intelligence", "machine learning",
                "deep learning", "technical subjects",
                "technical knowledge", "additional areas"
            ],

            "Academic performance": [
                "cgpa", "percentage", "marks",
                "academic performance", "grades"
            ],

            "School": [
                "school", "10th", "12th", "higher secondary"
            ],

            "College": [
                "college name", "which college"
            ],

            "Education": [
                "education", "educational background",
                "academic background", "qualification",
                "degree", "studies"
            ],

            "Introduction": [
                "introduce me", "about myself",
                "who am i", "tell me about myself"
            ]
        }

        keyword_matched = False

        for category, keywords in keyword_rules.items():
            if any(word in q for word in keywords):
                intent = category
                keyword_matched = True
                break

        # Debug information
        print("\n--- AI PREDICTION DEBUG ---")
        print("Question:", question)
        print("Predicted Intent:", intent)
        print("Model Confidence:", round(confidence, 4))
        print("Keyword Matched:", keyword_matched)
        print("---------------------------\n")

        # Confidence check only when no keyword matched
        if confidence < 0.50 and not keyword_matched:
            return (
                "I don't have a reliable answer for this question "
                "in my personal dataset yet. Please try asking "
                "in a different way."
            )

        # Generate answer
        answer = self.generator.generate(
            question,
            intent,
            self.knowledge
        )

        return answer or (
            "Information not available in my personal dataset."
        )
