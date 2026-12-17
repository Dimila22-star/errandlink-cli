from typing import TypeVar

from models.errand import Errand
from services.app_service import AppService
from services.errand_service import ErrandService
from storage.json_storage import JsonStorage


DATA_FILE = "data/errandlink.json"
T = TypeVar("T")


def prompt_text(label: str, required: bool = True) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value or not required:
            return value
        print("This field is required.")


def prompt_float(label: str, default: float | None = None) -> float | None:
    while True:
        value = input(f"{label}: ").strip()
        if not value:
            return default
        try:
            price = float(value)
            if price >= 0:
                return price
        except ValueError:
            pass
        print("Please enter a valid, non-negative price.")


def prompt_selection(label: str, options: list[tuple[int, str, T]]) -> T | None:
    plural = {"category": "categories", "client": "clients"}.get(
        label.lower(), f"{label.lower()}s"
    )
    if not options:
        print(f"No {plural} available.")
        return None

    print(f"\nAvailable {plural}")
    for item_id, description, _ in options:
        print(f"ID {item_id}: {description}")

    while True:
        value = input(f"Choose {label.lower()} ID (Enter to skip): ").strip()
        if not value:
            return None
        try:
            selection = int(value)
            for item_id, _, item in options:
                if item_id == selection:
                    return item
        except ValueError:
            pass
        print("Please enter an ID from the list, or press Enter to skip.")


def print_menu() -> None:
    print(
        "\nErrandLink\n"
        "1. Add category\n"
        "2. Add client\n"
        "3. Add runner\n"
        "4. Add errand\n"
        "5. View records\n"
        "6. Update errand\n"
        "7. Assign runner\n"
        "8. Remove runner\n"
        "9. Delete errand\n"
        "10. Exit"
    )


def errand_label(errand: Errand) -> str:
    client = (
        f"{errand.client.name} (ID {errand.client.id})"
        if errand.client
        else "unassigned"
    )
    category = (
        f"{errand.category.name} (ID {errand.category.id})"
        if errand.category
        else "uncategorized"
    )
    return (
        f"{errand.title} | client: {client} | category: {category}"
        f" | status: {errand.status}"
    )


def run_menu() -> None:
    storage = JsonStorage(DATA_FILE)
    app = AppService(storage)
    errands = ErrandService(storage)

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                name = prompt_text("Category name")
                description = prompt_text("Description", required=False)
                item = app.create_category(name, description)
                print(f"Created category ID {item.id}: {item.name}")

            elif choice == "2":
                name = prompt_text("Client name")
                email = prompt_text("Client email")
                phone = prompt_text("Phone", required=False)
                address = prompt_text("Address", required=False)
                item = app.create_client(name, email, phone, address)
                print(f"Created client ID {item.id}: {item.name}")

            elif choice == "3":
                name = prompt_text("Runner name")
                email = prompt_text("Runner email")
                phone = prompt_text("Phone", required=False)
                item = app.create_runner(name, email, phone)
                print(f"Created runner ID {item.id}: {item.name}")

            elif choice == "4":
                title = prompt_text("Errand title")
                description = prompt_text("Description", required=False)
                categories = app.list_categories()
                category = prompt_selection(
                    "Category",
                    [
                        (
                            item.id,
                            f"{item.name} | {item.description}"
                            if item.description
                            else item.name,
                            item,
                        )
                        for item in categories
                    ],
                )
                clients = app.list_clients()
                client = prompt_selection(
                    "Client",
                    [
                        (
                            item.id,
                            f"{item.name} | {item.email}"
                            if item.email
                            else item.name,
                            item,
                        )
                        for item in clients
                    ],
                )
                price = prompt_float("Price in KES (default 1000)", default=1000.0)

                item = errands.create_errand(
                    title,
                    description,
                    category,
                    client,
                    price,
                )
                print(f"Created errand ID {item.id}: {item.title}")

            elif choice == "5":
                print("\nCategories")
                for item in app.list_categories():
                    print(f"ID {item.id}: {item.name} | {item.description}")
                print("\nClients")
                for item in app.list_clients():
                    print(f"ID {item.id}: {item.name} | {item.email} | {item.address}")
                print("\nRunners")
                for item in app.list_runners():
                    print(f"ID {item.id}: {item.name} | {item.email} | {item.status}")
                print("\nErrands")
                for item in errands.list_errands():
                    client = (
                        f"{item.client.name} (ID {item.client.id})"
                        if item.client
                        else "unassigned"
                    )
                    category = (
                        f"{item.category.name} (ID {item.category.id})"
                        if item.category
                        else "uncategorized"
                    )
                    print(
                        f"ID {item.id}: {item.title} | {item.status}"
                        f" | client={client} | category={category}"
                        f" | runners={[f'{runner.name} (ID {runner.id})' for runner in item.runners]}"
                    )

            elif choice == "6":
                errand = prompt_selection(
                    "Errand",
                    [
                        (item.id, errand_label(item), item)
                        for item in errands.list_errands()
                    ],
                )
                if errand is None:
                    print("Errand selection cancelled.")
                    continue
                title = prompt_text("New title", required=False)
                description = prompt_text("New description", required=False)
                status = prompt_text("New status", required=False)
                price = prompt_float("New price")
                changes = {}
                if title:
                    changes["title"] = title
                if description:
                    changes["description"] = description
                if status:
                    if status not in {"pending", "assigned", "in_progress", "completed", "cancelled"}:
                        print("Invalid status.")
                        continue
                    changes["status"] = status
                if price is not None:
                    changes["price"] = price
                item = errands.update_errand(errand, **changes)
                print(f"Updated errand ID {item.id}: {item.title}")

            elif choice == "7":
                errand = prompt_selection(
                    "Errand",
                    [
                        (item.id, errand_label(item), item)
                        for item in errands.list_errands()
                    ],
                )
                if errand is None:
                    print("Errand selection cancelled.")
                    continue
                runners = app.list_runners()
                runner = prompt_selection(
                    "Runner",
                    [
                        (
                            item.id,
                            f"{item.name} | {item.email} | {item.status}",
                            item,
                        )
                        for item in runners
                    ],
                )
                if runner is None:
                    print("Runner selection cancelled.")
                    continue
                item = errands.assign_runner(errand, runner)
                if item is None:
                    print(f"Could not assign {runner.name} to {errand.title}.")
                else:
                    print(
                        f"Assigned {runner.name} (ID {runner.id}) to "
                        f"{errand.title} (ID {errand.id})"
                    )

            elif choice == "8":
                errand = prompt_selection(
                    "Errand",
                    [
                        (item.id, errand_label(item), item)
                        for item in errands.list_errands()
                    ],
                )
                if errand is None:
                    print("Errand selection cancelled.")
                    continue
                runner = prompt_selection(
                    "Assigned runner",
                    [
                        (item.id, f"{item.name} | {item.email}", item)
                        for item in errand.runners
                    ],
                )
                if runner is None:
                    print("Runner selection cancelled.")
                    continue
                item = errands.remove_runner(errand, runner)
                if item is None:
                    print(f"Could not remove {runner.name} from {errand.title}.")
                else:
                    print(
                        f"Removed {runner.name} (ID {runner.id}) from "
                        f"{errand.title} (ID {errand.id})"
                    )

            elif choice == "9":
                errand = prompt_selection(
                    "Errand",
                    [
                        (item.id, errand_label(item), item)
                        for item in errands.list_errands()
                    ],
                )
                if errand is None:
                    print("Errand selection cancelled.")
                elif errands.delete_errand(errand):
                    print(f"Deleted errand ID {errand.id}: {errand.title}.")
                else:
                    print(f"Could not delete errand ID {errand.id}: {errand.title}.")

            elif choice == "10":
                print("Goodbye!")
                break

            else:
                print("Invalid menu option.")

        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}")
