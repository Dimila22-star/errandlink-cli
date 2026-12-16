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
        id: int | None = None,
        created_at: str | None = None,
        category=None,
        client=None,
        runners: list | None = None,
    ):
        self.id = id
        self.title = title
        self.description = description
        self.category = category
        self.client = client
        self._category_id = category_id
        self._client_id = client_id
        self.runners = list(runners or [])
        self._runner_ids = list(runner_ids or [])
        self.status = status
        self.price = price
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()

    @property
    def category_id(self) -> int | None:
        if self.category is not None:
            return getattr(self.category, "id", None)
        return self._category_id

    @category_id.setter
    def category_id(self, value: int | None) -> None:
        self._category_id = value
        if value is None:
            self.category = None

    @property
    def client_id(self) -> int | None:
        if self.client is not None:
            return getattr(self.client, "id", None)
        return self._client_id

    @client_id.setter
    def client_id(self, value: int | None) -> None:
        self._client_id = value
        if value is None:
            self.client = None

    @property
    def runner_ids(self) -> list[int]:
        if self.runners:
            return [runner.id for runner in self.runners if hasattr(runner, "id")]
        return list(self._runner_ids)

    @runner_ids.setter
    def runner_ids(self, value: list[int]) -> None:
        self._runner_ids = list(value)
        self.runners = []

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
        category = data.get("category")
        client = data.get("client")
        runners = data.get("runners", [])

        if isinstance(category, dict):
            from .category import Category
            category = Category.from_dict(category)
        elif not category:
            category = None
        if isinstance(client, dict):
            from .client_ import Client
            client = Client.from_dict(client)
        elif not client:
            client = None
        if runners and all(isinstance(runner, dict) for runner in runners):
            from .runner import Runner
            runners = [Runner.from_dict(runner) for runner in runners]
        elif not runners:
            runners = []

        return cls(
            title=data["title"],
            description=data.get("description", ""),
            category=category,
            client=client,
            runners=runners,
            category_id=data.get("category_id"),
            client_id=data.get("client_id"),
            runner_ids=data.get("runner_ids", []),
            status=data.get("status", "pending"),
            price=data.get("price"),
            id=data.get("id"),
            created_at=data.get("created_at"),
        )
