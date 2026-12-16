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
        errands: list | None = None,
        errand_ids: list[int] | None = None,
    ):
        super().__init__(name, email, phone, id)
        self.address = address.strip()
        self.errands = list(errands or [])
        self._errand_ids = list(errand_ids or [])

    @property
    def errand_ids(self) -> list[int]:
        return [errand.id for errand in self.errands if hasattr(errand, "id")] or self._errand_ids

    @errand_ids.setter
    def errand_ids(self, value: list[int]) -> None:
        self._errand_ids = list(value)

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
            errands=data.get("errands", []),
            errand_ids=data.get("errand_ids", []),
        )
