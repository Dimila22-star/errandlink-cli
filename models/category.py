class Category:
    def __init__(
        self,
        name: str,
        description: str = "",
        item_id: int | None = None,
        errand_ids: list[int] | None = None,
    ):
        self.id = item_id
        self.name = name
        self.description = description
        self.errand_ids = errand_ids or []

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be empty.")
        self._name = value

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "errand_ids": self.errand_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Category":
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            item_id=data.get("id"),
            errand_ids=data.get("errand_ids", []),
        )
