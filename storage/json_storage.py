import json
from pathlib import Path
from typing import Any, Dict, List, Optional


class JsonStorage:
    def __init__(self, file_path: str = "data/errandlink.json"):
        self.file_path = Path(file_path)

    def read(self) -> Dict[str, Any]:
        if not self.file_path.exists():
            data = self._empty_data()
            self.write(data)
            return data

        with self.file_path.open("r", encoding="utf-8") as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {self.file_path}: {exc}") from exc
        return data if isinstance(data, dict) else self._empty_data()

    @staticmethod
    def _empty_data() -> Dict[str, List[Dict[str, Any]]]:
        return {
            "categories": [],
            "clients": [],
            "runners": [],
            "users": [],
            "errands": [],
        }

    def write(self, data: Dict[str, Any]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    load = read
    save = write

    def get_all(self, collection: str) -> List[Dict[str, Any]]:
        data = self.read()
        items = data.get(collection, [])
        return items if isinstance(items, list) else []

    def get_by_id(
        self, collection: str, item_id: int
    ) -> Optional[Dict[str, Any]]:
        for item in self.get_all(collection):
            if item.get("id") == item_id:
                return item
        return None

    def add(self, collection: str, item: Dict[str, Any]) -> Dict[str, Any]:
        data = self.read()
        items = data.setdefault(collection, [])
        if not isinstance(items, list):
            items = []
            data[collection] = items

        next_id = max(
            (existing["id"] for existing in items if isinstance(existing, dict)
             and isinstance(existing.get("id"), int)),
            default=0,
        ) + 1
        item = item.copy()
        item["id"] = next_id
        items.append(item)
        self.write(data)
        return item

    create = add

    def update(
        self, collection: str, item_id: int, changes: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        data = self.read()
        items = data.get(collection, [])
        if not isinstance(items, list):
            return None

        for item in items:
            if isinstance(item, dict) and item.get("id") == item_id:
                item.update(changes)
                item["id"] = item_id
                self.write(data)
                return item
        return None

    def delete(self, collection: str, item_id: int) -> bool:
        data = self.read()
        items = data.get(collection, [])
        if not isinstance(items, list):
            return False

        for index, item in enumerate(items):
            if isinstance(item, dict) and item.get("id") == item_id:
                del items[index]
                self.write(data)
                return True
        return False