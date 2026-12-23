import json
from pathlib import Path

class PersonalKnowledgeBase:
    def __init__(self, data_path):
        self.data_path = Path(data_path)
        self.reload()

    def reload(self):
        with self.data_path.open("r", encoding="utf-8") as f:
            self.data = json.load(f)

    def all_data(self):
        return self.data
