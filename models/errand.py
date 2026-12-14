from datetime import datetime, timezone


class Errand:
    VALID_STATUSES = {"pending", "assigned", "in_progress", "completed", "cancelled"}

    def __init__(
        self,
        title: str,
        description: str = "",
        category_id: int | None = None,
        client_id: int | None = None,
        runner_ids: list[int] | None = None,
        status: str = "pending",
        price: float | None = None,
        item_id: int | None = None,
        created_at: str | None = None,
    ):
        self.id = item_id
        self.title = title
        self.description = description
        self.category_id = category_id
        self.client_id = client_id
        self.runner_ids = runner_ids or []
        self.status = status
        self.price = price
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Errand title cannot be empty.")
        self._title = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        value = value.strip().lower()
        if value not in self.VALID_STATUSES:
            raise ValueError("Invalid errand status.")
        self._status = value

    @property
    def price(self) -> float | None:
        return self._price

    @price.setter
    def price(self, value: float | None) -> None:
        if value is not None and value < 0:
            raise ValueError("Price cannot be negative.")
        self._price = value

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category_id": self.category_id,
            "client_id": self.client_id,
            "runner_ids": self.runner_ids,
            "status": self.status,
            "price": self.price,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Errand":
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            category_id=data.get("category_id"),
            client_id=data.get("client_id"),
            runner_ids=data.get("runner_ids", []),
            status=data.get("status", "pending"),
            price=data.get("price"),
            item_id=data.get("id"),
            created_at=data.get("created_at"),
        )
