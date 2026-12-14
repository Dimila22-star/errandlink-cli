from .person import Person


class Client(Person):
    """A person who requests errands."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str = "",
        address: str = "",
        id: int | None = None,
        errand_ids: list[int] | None = None,
    ):
        super().__init__(name, email, phone, id)
        self.address = address.strip()
        self.errand_ids = errand_ids or []

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str) -> None:
        self._address = value.strip()

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({"address": self.address, "errand_ids": self.errand_ids})
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Client":
        return cls(
            name=data["name"],
            email=data["email"],
            phone=data.get("phone", ""),
            address=data.get("address", ""),
            id=data.get("id"),
            errand_ids=data.get("errand_ids", []),
        )
