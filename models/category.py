class Category:
    def __init__(
        self,
        name: str,
        description: str = "",
        id: int | None = None,
        errands: list | None = None,
        errand_ids: list[int] | None = None,
    ):
        self.id = id
        self.name = name
        self.description = description
        self.errands = list(errands or [])
        self._errand_ids = list(errand_ids or [])

    @property
    def errand_ids(self) -> list[int]:
        return [errand.id for errand in self.errands if hasattr(errand, "id")] or self._errand_ids

    @errand_ids.setter
    def errand_ids(self, value: list[int]) -> None:
        self._errand_ids = list(value)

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
            id=data.get("id"),
            errands=data.get("errands", []),
            errand_ids=data.get("errand_ids", []),
        )
