from .person import Person


class Runner(Person):
    """A person who can be assigned to errands."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str = "",
        status: str = "available",
        id: int | None = None,
        errands: list | None = None,
        errand_ids: list[int] | None = None,
    ):
        super().__init__(name, email, phone, id)
        self.status = status
        self.errands = list(errands or [])
        self._errand_ids = list(errand_ids or [])

    @property
    def errand_ids(self) -> list[int]:
        return [errand.id for errand in self.errands if hasattr(errand, "id")] or self._errand_ids

    @errand_ids.setter
    def errand_ids(self, value: list[int]) -> None:
        self._errand_ids = list(value)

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
            id=data.get("id"),
            errands=data.get("errands", []),
            errand_ids=data.get("errand_ids", []),
        )
