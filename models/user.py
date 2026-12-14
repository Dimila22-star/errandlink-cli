from .person import Person


class User(Person):
    """A basic application user."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str = "",
        password: str = "",
        id: int | None = None,
    ):
        super().__init__(name, email, phone, id)
        self.password = password

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["password"] = self.password
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            name=data["name"],
            email=data["email"],
            phone=data.get("phone", ""),
            password=data.get("password", ""),
            id=data.get("id"),
        )
