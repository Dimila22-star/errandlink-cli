import pytest

from models.category import Category
from models.client_ import Client
from models.errand import Errand
from models.person import Person
from models.runner import Runner


def test_person_inheritance_and_encapsulation():
    runner = Runner("  Alex  ", "Alex@Example.com")

    assert isinstance(runner, Person)
    assert runner.name == "Alex"
    assert runner.email == "alex@example.com"

    with pytest.raises(ValueError):
        runner.name = ""

    with pytest.raises(ValueError):
        runner.email = "invalid-email"


def test_one_to_many_relationship():
    category = Category("Delivery", errand_ids=[1, 2])
    client = Client("Sam", "sam@example.com", errand_ids=[1])

    assert category.errand_ids == [1, 2]
    assert client.errand_ids == [1]


def test_many_to_many_relationship():
    errand = Errand("Collect parcel", runner_ids=[1, 2], id=10)
    runner = Runner("Alex", "alex@example.com", id=1, errand_ids=[10])

    assert errand.runner_ids == [1, 2]
    assert runner.errand_ids == [10]
    assert 1 in errand.runner_ids
    assert errand.id in runner.errand_ids


def test_errand_validation_and_serialization():
    errand = Errand("Deliver package", status="pending", price=15.5, id=3)
    restored = Errand.from_dict(errand.to_dict())

    assert restored.title == "Deliver package"
    assert restored.status == "pending"
    assert restored.price == 15.5

    with pytest.raises(ValueError):
        restored.price = -1


def test_domain_relationships_use_instances():
    category = Category("Delivery", id=1)
    client = Client("Sam", "sam@example.com", id=2)
    runner = Runner("Alex", "alex@example.com", id=3)
    errand = Errand(
        "Collect parcel",
        id=4,
        category=category,
        client=client,
        runners=[runner],
    )

    assert errand.category is category
    assert errand.client is client
    assert errand.runners == [runner]
