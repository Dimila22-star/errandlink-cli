import tempfile
from pathlib import Path

from models.errand import Errand
from services.app_service import AppService
from services.errand_service import ErrandService
from storage.json_storage import JsonStorage


def make_storage():
    temporary_directory = tempfile.TemporaryDirectory()
    path = Path(temporary_directory.name) / "errands.json"
    storage = JsonStorage(str(path))
    return temporary_directory, storage


def test_create_update_assign_delete_relationships():
    temporary_directory, storage = make_storage()
    app = AppService(storage)
    service = ErrandService(storage)

    category = app.create_category("Delivery")
    client = app.create_client("Sam", "sam@example.com")
    runner = app.create_runner("Alex", "alex@example.com")

    errand = service.create_errand(
        "Collect parcel",
        "Collect from the post office",
        category.id,
        client.id,
        20,
    )

    assert errand.id == 1
    assert errand.status == "pending"
    assert storage.get_by_id("categories", category.id)["errand_ids"] == [1]
    assert storage.get_by_id("clients", client.id)["errand_ids"] == [1]

    assigned = service.assign_runner(errand.id, runner.id)
    assert assigned.status == "assigned"
    assert assigned.runner_ids == [runner.id]
    assert storage.get_by_id("runners", runner.id)["errand_ids"] == [errand.id]

    updated = service.update_errand(errand.id, title="Deliver parcel")
    assert updated.title == "Deliver parcel"

    assert service.delete_errand(errand.id)
    assert storage.get_by_id("categories", category.id)["errand_ids"] == []
    assert storage.get_by_id("clients", client.id)["errand_ids"] == []
    assert storage.get_by_id("runners", runner.id)["errand_ids"] == []

    temporary_directory.cleanup()


def test_json_round_trip_preserves_relationship_ids():
    temporary_directory, storage = make_storage()
    errand = Errand(
        "Shopping",
        category_id=2,
        client_id=3,
        runner_ids=[4, 5],
        id=7,
    )

    saved = storage.add("errands", errand.to_dict())
    restored = Errand.from_dict(saved)

    assert restored.category_id == 2
    assert restored.client_id == 3
    assert restored.runner_ids == [4, 5]

    temporary_directory.cleanup()


def test_service_returns_relationship_instances():
    temporary_directory, storage = make_storage()
    app = AppService(storage)
    service = ErrandService(storage)

    category = app.create_category("Delivery")
    client = app.create_client("Sam", "sam@example.com")
    runner = app.create_runner("Alex", "alex@example.com")
    errand = service.create_errand(
        "Collect parcel",
        category=category,
        client=client,
    )

    assigned = service.assign_runner(errand, runner)

    assert assigned.category is not None
    assert assigned.category.id == category.id
    assert assigned.client is not None
    assert assigned.client.id == client.id
    assert assigned.runners == [runner]

    temporary_directory.cleanup()
