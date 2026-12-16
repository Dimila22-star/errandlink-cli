from models.category import Category
from models.client_ import Client
from models.runner import Runner
from models.user import User
from models.errand import Errand
from storage.json_storage import JsonStorage


class AppService:
    def __init__(self, storage: JsonStorage):
        self.storage = storage

    def list_categories(self) -> list[Category]:
        categories = [
            Category.from_dict(item) for item in self.storage.get_all("categories")
        ]
        for category in categories:
            category.errands = [
                self._get_errand(errand_id)
                for errand_id in category.errand_ids
            ]
        return categories

    def create_category(self, name: str, description: str = "") -> Category:
        item = self.storage.add(
            "categories",
            Category(name=name, description=description).to_dict(),
        )
        return Category.from_dict(item)

    def list_clients(self) -> list[Client]:
        clients = [Client.from_dict(item) for item in self.storage.get_all("clients")]
        for client in clients:
            client.errands = [
                self._get_errand(errand_id)
                for errand_id in client.errand_ids
            ]
        return clients

    def create_client(
        self,
        name: str,
        email: str,
        phone: str = "",
        address: str = "",
    ) -> Client:
        item = self.storage.add(
            "clients",
            Client(name, email, phone, address).to_dict(),
        )
        return Client.from_dict(item)

    def list_runners(self) -> list[Runner]:
        runners = [Runner.from_dict(item) for item in self.storage.get_all("runners")]
        for runner in runners:
            runner.errands = [
                self._get_errand(errand_id)
                for errand_id in runner.errand_ids
            ]
        return runners

    def create_runner(
        self,
        name: str,
        email: str,
        phone: str = "",
        status: str = "available",
    ) -> Runner:
        item = self.storage.add(
            "runners",
            Runner(name, email, phone, status).to_dict(),
        )
        return Runner.from_dict(item)

    def list_users(self) -> list[User]:
        return [User.from_dict(item) for item in self.storage.get_all("users")]

    def create_user(
        self,
        name: str,
        email: str,
        phone: str = "",
        password: str = "",
    ) -> User:
        item = self.storage.add(
            "users",
            User(name, email, phone, password).to_dict(),
        )
        return User.from_dict(item)

    def _get_errand(self, errand_id: int) -> Errand | None:
        data = self.storage.get_by_id("errands", errand_id)
        return Errand.from_dict(data) if data else None
