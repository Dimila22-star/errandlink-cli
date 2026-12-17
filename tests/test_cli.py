from cli import menu
from storage.json_storage import JsonStorage


def test_add_errand_selects_categories_and_clients_by_id_and_name(
    tmp_path, monkeypatch, capsys
):
    storage = JsonStorage(str(tmp_path / "errandlink.json"))
    storage.write(
        {
            "categories": [
                {"id": 3, "name": "Groceries", "description": "Food and essentials"},
                {"id": 21, "name": "Medication", "description": "Pharmacy items"},
            ],
            "clients": [
                {
                    "id": 5,
                    "name": "Sam",
                    "email": "sam@example.com",
                    "phone": "",
                    "address": "",
                    "errand_ids": [],
                },
                {
                    "id": 14,
                    "name": "Alex",
                    "email": "alex@example.com",
                    "phone": "",
                    "address": "",
                    "errand_ids": [],
                },
            ],
            "runners": [],
            "users": [],
            "errands": [],
        }
    )
    monkeypatch.setattr(menu, "DATA_FILE", str(storage.file_path))
    responses = iter(
        [
            "4",
            "Medication at Pharma Plus",
            "get omeprazole 1,000 mg",
            "9",
            "21",
            "5",
            "",
            "10",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(responses))

    menu.run_menu()

    errand = storage.get_all("errands")[0]
    assert errand["title"] == "Medication at Pharma Plus"
    assert errand["description"] == "get omeprazole 1,000 mg"
    assert errand["category_id"] == 21
    assert errand["client_id"] == 5
    assert errand["price"] == 1000.0
    output = capsys.readouterr().out
    assert "Available categories" in output
    assert "ID 21: Medication | Pharmacy items" in output
    assert "Available clients" in output
    assert "ID 5: Sam | sam@example.com" in output
    assert "Please enter an ID from the list" in output


def test_errand_actions_select_records_and_runners_by_id_and_name(
    tmp_path, monkeypatch, capsys
):
    storage = JsonStorage(str(tmp_path / "errandlink.json"))
    storage.write(
        {
            "categories": [
                {
                    "id": 21,
                    "name": "Pharmacy",
                    "description": "Medication",
                    "errand_ids": [42, 99],
                }
            ],
            "clients": [
                {
                    "id": 14,
                    "name": "Dorcas",
                    "email": "dorcas@example.com",
                    "phone": "",
                    "address": "",
                    "errand_ids": [42, 99],
                }
            ],
            "runners": [
                {
                    "id": 31,
                    "name": "Amina",
                    "email": "amina@example.com",
                    "phone": "",
                    "status": "available",
                    "errand_ids": [],
                },
                {
                    "id": 56,
                    "name": "Brian",
                    "email": "brian@example.com",
                    "phone": "",
                    "status": "available",
                    "errand_ids": [],
                },
            ],
            "users": [],
            "errands": [
                {
                    "id": 42,
                    "title": "Buy groceries",
                    "description": "",
                    "category_id": 21,
                    "client_id": 14,
                    "runner_ids": [],
                    "status": "pending",
                    "price": None,
                    "created_at": "2026-12-17T00:00:00+00:00",
                },
                {
                    "id": 99,
                    "title": "Collect prescription",
                    "description": "",
                    "category_id": 21,
                    "client_id": 14,
                    "runner_ids": [],
                    "status": "pending",
                    "price": None,
                    "created_at": "2026-12-17T00:00:00+00:00",
                },
            ],
        }
    )
    monkeypatch.setattr(menu, "DATA_FILE", str(storage.file_path))
    responses = iter(
        [
            "7", "99", "56",
            "8", "99", "56",
            "6", "42", "Updated grocery errand", "", "", "",
            "9", "99",
            "10",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(responses))

    menu.run_menu()

    remaining = storage.get_all("errands")
    assert len(remaining) == 1
    assert remaining[0]["id"] == 42
    assert remaining[0]["title"] == "Updated grocery errand"
    assert remaining[0]["runner_ids"] == []
    assert storage.get_by_id("runners", 56)["errand_ids"] == []
    output = capsys.readouterr().out
    assert "ID 99: Collect prescription | client: Dorcas (ID 14)" in output
    assert "ID 56: Brian | brian@example.com | available" in output
    assert "Assigned Brian (ID 56) to Collect prescription (ID 99)" in output
    assert "Removed Brian (ID 56) from Collect prescription (ID 99)" in output
    assert "Deleted errand ID 99: Collect prescription." in output
