from typing import Optional

from models.errand import Errand
from storage.json_storage import JsonStorage


class ErrandService:
    def __init__(self, storage: JsonStorage):
        self.storage = storage

    def list_errands(self) -> list[Errand]:
        return [Errand.from_dict(item) for item in self.storage.get_all("errands")]

    def get_errand(self, errand_id: int) -> Optional[Errand]:
        item = self.storage.get_by_id("errands", errand_id)
        return Errand.from_dict(item) if item else None

    def create_errand(
        self,
        title: str,
        description: str = "",
        category_id: int | None = None,
        client_id: int | None = None,
        price: float | None = None,
    ) -> Errand:
        errand = Errand(
            title=title,
            description=description,
            category_id=category_id,
            client_id=client_id,
            price=price,
        )
        data = errand.to_dict()
        data.pop("id", None)
        saved = self.storage.add("errands", data)
        errand = Errand.from_dict(saved)

        if category_id is not None:
            self._append_relationship("categories", category_id, "errand_ids", errand.id)
        if client_id is not None:
            self._append_relationship("clients", client_id, "errand_ids", errand.id)
        return errand

    def update_errand(self, errand_id: int, **changes) -> Optional[Errand]:
        errand = self.get_errand(errand_id)
        if errand is None:
            return None

        updated_data = errand.to_dict()
        updated_data.update(changes)
        old_category_id = errand.category_id
        old_client_id = errand.client_id

        candidate = Errand.from_dict(updated_data)
        saved = self.storage.update("errands", errand_id, candidate.to_dict())
        if saved is None:
            return None

        if old_category_id != candidate.category_id:
            if old_category_id is not None:
                self._remove_relationship(
                    "categories", old_category_id, "errand_ids", errand_id
                )
            if candidate.category_id is not None:
                self._append_relationship(
                    "categories", candidate.category_id, "errand_ids", errand_id
                )

        if old_client_id != candidate.client_id:
            if old_client_id is not None:
                self._remove_relationship(
                    "clients", old_client_id, "errand_ids", errand_id
                )
            if candidate.client_id is not None:
                self._append_relationship(
                    "clients", candidate.client_id, "errand_ids", errand_id
                )

        return Errand.from_dict(saved)

    def delete_errand(self, errand_id: int) -> bool:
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

    def assign_runner(self, errand_id: int, runner_id: int) -> Optional[Errand]:
        errand = self.get_errand(errand_id)
        if errand is None:
            return None
        if self.storage.get_by_id("runners", runner_id) is None:
            raise ValueError("Runner does not exist.")

        if runner_id not in errand.runner_ids:
            errand.runner_ids.append(runner_id)
        if errand.status == "pending":
            errand.status = "assigned"

        saved = self.storage.update("errands", errand_id, errand.to_dict())
        self._append_relationship("runners", runner_id, "errand_ids", errand_id)
        return Errand.from_dict(saved) if saved else None

    def remove_runner(self, errand_id: int, runner_id: int) -> Optional[Errand]:
        errand = self.get_errand(errand_id)
        if errand is None:
            return None

        if runner_id in errand.runner_ids:
            errand.runner_ids.remove(runner_id)
            if not errand.runner_ids and errand.status == "assigned":
                errand.status = "pending"
        saved = self.storage.update("errands", errand_id, errand.to_dict())
        self._remove_relationship("runners", runner_id, "errand_ids", errand_id)
        return Errand.from_dict(saved) if saved else None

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
