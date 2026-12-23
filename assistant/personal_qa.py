
import re
from assistant.knowledge_base import PersonalKnowledgeBase


class PersonalAI:
    """
    Rule-based personal-data retrieval.
    No pretrained model, no fine-tuning, and no training.
    Answers are retrieved only from personal_data.json.
    """

    def __init__(self, data_path):
        self.knowledge = PersonalKnowledgeBase(data_path)

    @staticmethod
    def clean(text):
        text = str(text).lower()
        text = re.sub(r"[^a-z0-9+#. ]+", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def path(data, *keys):
        for key in keys:
            if not isinstance(data, dict):
                return None
            data = data.get(key)
        return data

    @staticmethod
    def pretty(value):
        if value is None or value == "":
            return ""

        if isinstance(value, list):
            return "\n".join(
                PersonalAI.pretty(item)
                for item in value
                if item not in (None, "", [], {})
            )

        if isinstance(value, dict):
            return "\n".join(
                f"{key.replace('_', ' ').title()}: "
                f"{PersonalAI.pretty(val)}"
                for key, val in value.items()
                if val not in (None, "", [], {})
            )

        return str(value)

    @staticmethod
    def available(value):
        return value not in (None, "", [], {})

    def get_first(self, data, *paths):
        for keys in paths:
            value = self.path(data, *keys)
            if self.available(value):
                return value
        return None

    def answer_value(self, data, *paths):
        value = self.get_first(data, *paths)

        if self.available(value):
            return self.pretty(value)

        return self.not_available()

    @staticmethod
    def not_available():
        return (
            "This information is not available in your saved personal data. "
            "I won't guess."
        )

    def introduction(self, data):
        name = data.get("name", "")
        education = data.get("education", {})
        skills = self.path(
            data, "technical_skills", "programming_languages"
        ) or []

        parts = []

        if name:
            parts.append(f"My name is {name}")

        degree = education.get("degree")
        specialization = education.get("specialization")
        college = education.get("college")

        if degree:
            study = degree
            if specialization:
                study += f" in {specialization}"
            if college:
                study += f" at {college}"
            parts.append(f"I am studying {study}")

        year = education.get("current_studying_year")
        if year:
            parts.append(f"I am currently in {year}")

        if skills:
            parts.append(
                "My programming languages are " +
                ", ".join(skills)
            )

        objective = data.get("career_objective")
        if objective:
            parts.append(objective)

        if not parts:
            return self.not_available()

        return ". ".join(parts) + "."

    def ask(self, question):
        self.knowledge.reload()
        data = self.knowledge.all_data()

        if not isinstance(data, dict):
            return "Your personal data could not be loaded."

        q = self.clean(question)

        if not q:
            return "Please enter a question."

        # 1. Personal introduction
        if any(x in q for x in [
            "who am i",
            "introduce me",
            "about me",
            "tell me about myself",
            "my introduction",
            "give my introduction"
        ]):
            return self.introduction(data)

        # 2. Personal information
        rules = [
            (
                ["full name", "my name", "what is my name",
                 "who are you"],
                [("name",)]
            ),
            (
                ["current year", "studying year", "which year",
                 "what year am i", "which year am i studying"],
                [("education", "current_studying_year")]
            ),
            (
                ["degree", "course", "what am i studying",
                 "which course", "qualification"],
                [("education", "degree")]
            ),
            (
                ["specialization", "specialisation",
                 "department", "branch"],
                [("education", "specialization")]
            ),
            (
                ["college", "university", "where do i study"],
                [("education", "college")]
            ),
            (
                ["cgpa", "grade point", "my cgpa"],
                [("education", "cgpa")]
            ),
            (
                ["study period", "academic period",
                 "college duration"],
                [("education", "study_period")]
            ),
            (
                ["school", "10th school", "12th school"],
                [
                    ("education", "higher_secondary", "school"),
                    ("education", "secondary", "school")
                ]
            ),
            (
                ["12th percentage", "12th mark",
                 "12th score", "hsc percentage"],
                [("education", "higher_secondary", "percentage")]
            ),
            (
                ["10th percentage", "10th mark",
                 "10th score", "sslc percentage"],
                [("education", "secondary", "percentage")]
            ),
            (
                ["programming language", "coding language",
                 "programming skills", "coding skills",
                 "my skills"],
                [("technical_skills", "programming_languages")]
            ),
            (
                ["career objective", "objective",
                 "my career objective"],
                [("career_objective",)]
            ),
            (
                ["career goal", "ambition", "future goal"],
                [("career_objective",)]
            ),
            (
                ["github", "git hub"],
                [("links", "github")]
            ),
            (
                ["linkedin", "linked in"],
                [("links", "linkedin")]
            ),
            (
                ["location", "where do i live",
                 "my address", "where am i from"],
                [("location",)]
            ),
            (
                ["email", "mail id", "email address"],
                [("contact", "email")]
            ),
            (
                ["phone", "mobile number", "contact number"],
                [("contact", "phone")]
            ),
        ]

        for aliases, paths in rules:
            if any(alias in q for alias in aliases):
                return self.answer_value(data, *paths)

        # 3. Projects
        if any(x in q for x in [
            "project", "projects", "what have i built",
            "developed", "my work"
        ]):
            return self.answer_value(data, ("projects",))

        # 4. Internship
        if any(x in q for x in [
            "internship", "intern", "work experience",
            "training experience"
        ]):
            return self.answer_value(
                data,
                ("internships",),
                ("internship",)
            )

        # 5. Certifications
        if any(x in q for x in [
            "certificate", "certification",
            "certifications"
        ]):
            return self.answer_value(data, ("certifications",))

        # 6. Achievements
        if any(x in q for x in [
            "achievement", "achievements", "awards",
            "accomplishments"
        ]):
            return self.answer_value(data, ("achievements",))

        # 7. Higher secondary details
        if any(x in q for x in [
            "hsc", "higher secondary", "12th details"
        ]):
            return self.answer_value(
                data, ("education", "higher_secondary")
            )

        # 8. Secondary details
        if any(x in q for x in [
            "sslc", "secondary", "10th details"
        ]):
            return self.answer_value(
                data, ("education", "secondary")
            )

        # No unrelated fallback results.
        return (
            "I couldn't find a direct answer to that question "
            "in your saved personal data. I won't guess."
        )
