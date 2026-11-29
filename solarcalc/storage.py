import json
import os
from solarcalc.models import CalculationResult


class StorageManager:
    """Відповідає за збереження історії розрахунків у JSON та експорт звітів у .txt."""

    def __init__(self, history_path: str = "history.json") -> None:
        self.history_path = history_path

    def load_history(self) -> list[dict]:
        """Завантажує список попередніх розрахунків із локального файлу."""
        if not os.path.exists(self.history_path):
            return []
        try:
            with open(self.history_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save_to_history(self, result: CalculationResult) -> None:
        """Додає новий запис розрахунку до history.json."""
        history = self.load_history()
        history.append(result.to_dict())
        with open(self.history_path, "w", encoding="utf-8") as file:
            json.dump(history, file, ensure_ascii=False, indent=2)

    def export_txt(self, result: CalculationResult, filepath: str) -> bool:
        """Експортує форматований текстовий звіт у вказаний файл."""
        with open(filepath, "w", encoding="utf-8") as file:
            file.write(result.format_report())
        return True
