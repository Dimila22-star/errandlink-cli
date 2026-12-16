from models.errand import Errand
from models.category import Category
from models.client_ import Client
from models.runner import Runner
from storage.json_storage import JsonStorage


class ErrandService:
    def __init__(self, storage: JsonStorage):
        self.storage = storage

    def list_errands(self) -> list[Errand]:
        return [self._hydrate_errand(item) for item in self.storage.get_all("errands")]

    def get_errand(
        self, errand: int | Errand | None = None, errand_id: int | None = None
    ) -> Errand | None:
        if errand is None:
            errand = errand_id
        if errand is None:
            return None
        errand_id = errand.id if isinstance(errand, Errand) else errand
        item = self.storage.get_by_id("errands", errand_id)
        return self._hydrate_errand(item) if item else None

    def create_errand(
        self,
        title: str,
        description: str = "",
        category: int | Category | None = None,
        client: int | Client | None = None,
        price: float | None = None,
        category_id: int | None = None,
        client_id: int | None = None,
    ) -> Errand:
        if category is None:
            category = category_id
        if client is None:
            client = client_id
        category_id = category.id if isinstance(category, Category) else category
        client_id = client.id if isinstance(client, Client) else client
        errand = Errand(
            title=title,
            description=description,
            category=category if isinstance(category, Category) else None,
            client=client if isinstance(client, Client) else None,
            category_id=category_id,
            client_id=client_id,
            price=price,
        )
        data = errand.to_dict()
        data.pop("id", None)
        saved = self.storage.add("errands", data)
        errand.id = saved["id"]

        if category_id is not None:
            self._append_relationship(
                "categories", category_id, "errand_ids", errand.id
            )
            if isinstance(category, Category):
                if errand not in category.errands:
                    category.errands.append(errand)
        if client_id is not None:
            self._append_relationship("clients", client_id, "errand_ids", errand.id)
            if isinstance(client, Client):
                if errand not in client.errands:
                    client.errands.append(errand)
        return errand

    def update_errand(
        self, errand: int | Errand | None = None, **changes
    ) -> Errand | None:
        if errand is None:
            errand = changes.pop("errand_id", None)
        if errand is None:
            return None
        errand_id = errand.id if isinstance(errand, Errand) else errand
        errand = self.get_errand(errand_id)
        if errand is None:
            return None

        category_change = "category" in changes
        if category_change:
            category = changes.pop("category")
            changes["category_id"] = (
                category.id if isinstance(category, Category) else category
            )
        client_change = "client" in changes
        if client_change:
            client = changes.pop("client")
            changes["client_id"] = client.id if isinstance(client, Client) else client

        updated_data = errand.to_dict()
        updated_data.update(changes)
        old_category_id = errand.category_id
        old_client_id = errand.client_id

        candidate = Errand.from_dict(updated_data)
        if category_change:
            candidate.category = category if isinstance(category, Category) else None
        if client_change:
            candidate.client = client if isinstance(client, Client) else None
        saved = self.storage.update("errands", errand_id, candidate.to_dict())
        if saved is None:
            return None

        if old_category_id != candidate.category_id:
            if old_category_id is not None:
                self._remove_relationship(
                    "categories", old_category_id, "errand_ids", errand_id
                )
                if getattr(errand, "category", None) is not None:
                    errand.category.errands = [
                        item for item in errand.category.errands
                        if getattr(item, "id", None) != errand_id
                    ]
            if candidate.category_id is not None:
                self._append_relationship(
                    "categories", candidate.category_id, "errand_ids", errand_id
                )
                if candidate.category is not None:
                    if candidate not in candidate.category.errands:
                        candidate.category.errands.append(candidate)

        if old_client_id != candidate.client_id:
            if old_client_id is not None:
                self._remove_relationship(
                    "clients", old_client_id, "errand_ids", errand_id
                )
            if candidate.client_id is not None:
                self._append_relationship(
                    "clients", candidate.client_id, "errand_ids", errand_id
                )
                if candidate.client is not None:
                    if candidate not in candidate.client.errands:
                        candidate.client.errands.append(candidate)

        return self._hydrate_errand(saved)

    def delete_errand(
        self, errand: int | Errand | None = None, errand_id: int | None = None
    ) -> bool:
        if errand is None:
            errand = errand_id
        if errand is None:
            return False
        errand_id = errand.id if isinstance(errand, Errand) else errand
        errand = self.get_errand(errand_id)
        if errand is None:
            return False

        if errand.category_id is not None:
            self._remove_relationship(
                "categories", errand.category_id, "errand_ids", errand_id
            )
        if errand.client_id is not None:
            self._remove_relationship(
                "clients", errand.client_id, "errand_ids", errand_id
            )
        for runner_id in errand.runner_ids:
            self._remove_relationship("runners", runner_id, "errand_ids", errand_id)
        return self.storage.delete("errands", errand_id)

    def assign_runner(
        self,
        errand: int | Errand | None = None,
        runner: int | Runner | None = None,
        errand_id: int | None = None,
        runner_id: int | None = None,
    ) -> Errand | None:
        errand_instance = errand if isinstance(errand, Errand) else None
        if errand is None:
            errand = errand_id
        if runner is None:
            runner = runner_id
        if errand is None or runner is None:
            return None
        errand_id = errand.id if isinstance(errand, Errand) else errand
        runner_id = runner.id if isinstance(runner, Runner) else runner
        errand = self.get_errand(errand_id)
        if errand is None:
            return None
        if self.storage.get_by_id("runners", runner_id) is None:
            raise ValueError("Runner does not exist.")

        if runner_id not in errand.runner_ids:
            if isinstance(runner, Runner):
                errand.runners.append(runner)
                if errand not in runner.errands:
                    runner.errands.append(errand)
            else:
                runner_data = self.storage.get_by_id("runners", runner_id)
                errand.runners.append(Runner.from_dict(runner_data))
        if errand.status == "pending":
            errand.status = "assigned"

        saved = self.storage.update("errands", errand_id, errand.to_dict())
        self._append_relationship("runners", runner_id, "errand_ids", errand_id)
        result = self._hydrate_errand(saved) if saved else None
        if result is not None:
            if errand_instance is not None:
                result.category = errand_instance.category
                result.client = errand_instance.client
            if isinstance(runner, Runner):
                result.runners = [runner]
                if errand_instance is not None:
                    runner.errands = [
                        errand_instance if item.id == errand_instance.id else item
                        for item in runner.errands
                    ] if runner.errands else [errand_instance]
        return result

    def remove_runner(
        self,
        errand: int | Errand | None = None,
        runner: int | Runner | None = None,
        errand_id: int | None = None,
        runner_id: int | None = None,
    ) -> Errand | None:
        if errand is None:
            errand = errand_id
        if runner is None:
            runner = runner_id
        if errand is None or runner is None:
            return None
        errand_id = errand.id if isinstance(errand, Errand) else errand
        runner_id = runner.id if isinstance(runner, Runner) else runner
        errand = self.get_errand(errand_id)
        if errand is None:
            return None

        if runner_id in errand.runner_ids:
            assigned_runner = next(
                (item for item in errand.runners if item.id == runner_id),
                runner if isinstance(runner, Runner) else None,
            )
            errand.runners = [
                assigned_runner
                for assigned_runner in errand.runners
                if assigned_runner.id != runner_id
            ]
            errand._runner_ids = [
                assigned_id
                for assigned_id in errand.runner_ids
                if assigned_id != runner_id
            ]
            if isinstance(runner, Runner):
                runner.errands = [
                    item for item in runner.errands
                    if getattr(item, "id", None) != errand_id
                ]
            if not errand.runner_ids and errand.status == "assigned":
                errand.status = "pending"
        saved = self.storage.update("errands", errand_id, errand.to_dict())
        self._remove_relationship("runners", runner_id, "errand_ids", errand_id)
        return self._hydrate_errand(saved) if saved else None

    def _hydrate_errand(self, data: dict) -> Errand:
        errand = Errand.from_dict(data)

        category_id = data.get("category_id")
        if category_id is not None:
            category_data = self.storage.get_by_id("categories", category_id)
            if category_data:
                errand.category = Category.from_dict(category_data)
                errand.category.errands = [
                    errand
                    if item_id == errand.id
                    else Errand.from_dict(item)
                    for item_id in category_data.get("errand_ids", [])
                    for item in [self.storage.get_by_id("errands", item_id)]
                    if item is not None
                ]

        client_id = data.get("client_id")
        if client_id is not None:
            client_data = self.storage.get_by_id("clients", client_id)
            if client_data:
                errand.client = Client.from_dict(client_data)

        runner_ids = data.get("runner_ids", [])
        errand.runners = []
        for runner_id in runner_ids:
            runner_data = self.storage.get_by_id("runners", runner_id)
            if runner_data:
                errand.runners.append(Runner.from_dict(runner_data))
        return errand

    def _append_relationship(
        self, collection: str, item_id: int, relationship_key: str, related_id: int
    ) -> None:
        item = self.storage.get_by_id(collection, item_id)
        if item is None:
            return
        related_ids = item.setdefault(relationship_key, [])
        if related_id not in related_ids:
            related_ids.append(related_id)
            self.storage.update(collection, item_id, item)

    def _remove_relationship(
        self, collection: str, item_id: int, relationship_key: str, related_id: int
    ) -> None:
        item = self.storage.get_by_id(collection, item_id)
        if item is None:
            return
        related_ids = item.get(relationship_key, [])
        if related_id in related_ids:
            related_ids.remove(related_id)
            self.storage.update(collection, item_id, item)
