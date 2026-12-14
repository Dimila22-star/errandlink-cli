from .person import Person


class Runner(Person):
    """A person who can be assigned to errands."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str = "",
        status: str = "available",
        item_id: int | None = None,
        errand_ids: list[int] | None = None,
    ):
        super().__init__(name, email, phone, item_id)
        self.status = status
        self.errand_ids = errand_ids or []

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        value = value.strip().lower()
        if value not in {"available", "busy", "inactive"}:
            raise ValueError("Status must be available, busy, or inactive.")
        self._status = value

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({"status": self.status, "errand_ids": self.errand_ids})
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Runner":
        return cls(
            name=data["name"],
            email=data["email"],
            phone=data.get("phone", ""),
            status=data.get("status", "available"),
            item_id=data.get("id"),
            errand_ids=data.get("errand_ids", []),
        )
