from services.app_service import AppService
from services.errand_service import ErrandService
from storage.json_storage import JsonStorage


DATA_FILE = "data/errandlink.json"


def prompt_text(label: str, required: bool = True) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value or not required:
            return value
        print("This field is required.")


def prompt_int(label: str, required: bool = False) -> int | None:
    while True:
        value = input(f"{label}: ").strip()
        if not value and not required:
            return None
        try:
            number = int(value)
            if number > 0:
                return number
        except ValueError:
            pass
        print("Please enter a positive whole number.")


def prompt_float(label: str) -> float | None:
    while True:
        value = input(f"{label}: ").strip()
        if not value:
            return None
        try:
            price = float(value)
            if price >= 0:
                return price
        except ValueError:
            pass
        print("Please enter a valid, non-negative price.")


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
                print(f"Created category #{item.id}: {item.name}")

            elif choice == "2":
                name = prompt_text("Client name")
                email = prompt_text("Client email")
                phone = prompt_text("Phone", required=False)
                address = prompt_text("Address", required=False)
                item = app.create_client(name, email, phone, address)
                print(f"Created client #{item.id}: {item.name}")

            elif choice == "3":
                name = prompt_text("Runner name")
                email = prompt_text("Runner email")
                phone = prompt_text("Phone", required=False)
                item = app.create_runner(name, email, phone)
                print(f"Created runner #{item.id}: {item.name}")

            elif choice == "4":
                title = prompt_text("Errand title")
                description = prompt_text("Description", required=False)
                category_id = prompt_int("Category ID")
                client_id = prompt_int("Client ID")
                price = prompt_float("Price")

                if (
                    category_id is not None
                    and not storage.get_by_id("categories", category_id)
                ):
                    print("Category ID does not exist.")
                    continue
                if (
                    client_id is not None
                    and not storage.get_by_id("clients", client_id)
                ):
                    print("Client ID does not exist.")
                    continue

                item = errands.create_errand(
                    title,
                    description,
                    category_id,
                    client_id,
                    price,
                )
                print(f"Created errand #{item.id}: {item.title}")

            elif choice == "5":
                print("\nCategories")
                for item in app.list_categories():
                    print(f"{item.id}: {item.name} | {item.description}")
                print("\nClients")
                for item in app.list_clients():
                    print(f"{item.id}: {item.name} | {item.email} | {item.address}")
                print("\nRunners")
                for item in app.list_runners():
                    print(f"{item.id}: {item.name} | {item.status}")
                print("\nErrands")
                for item in errands.list_errands():
                    print(
                        f"{item.id}: {item.title} | {item.status}"
                        f" | client={item.client_id}"
                        f" | category={item.category_id}"
                        f" | runners={item.runner_ids}"
                    )

            elif choice == "6":
                errand_id = prompt_int("Errand ID", required=True)
                if errands.get_errand(errand_id) is None:
                    print("Errand does not exist.")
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
                item = errands.update_errand(errand_id, **changes)
                print(f"Updated errand #{item.id}")

            elif choice == "7":
                errand_id = prompt_int("Errand ID", required=True)
                runner_id = prompt_int("Runner ID", required=True)
                item = errands.assign_runner(errand_id, runner_id)
                if item is None:
                    print("Errand does not exist.")
                else:
                    print(f"Assigned runner #{runner_id} to errand #{errand_id}")

            elif choice == "8":
                errand_id = prompt_int("Errand ID", required=True)
                runner_id = prompt_int("Runner ID", required=True)
                item = errands.remove_runner(errand_id, runner_id)
                if item is None:
                    print("Errand does not exist.")
                else:
                    print(f"Removed runner #{runner_id} from errand #{errand_id}")

            elif choice == "9":
                errand_id = prompt_int("Errand ID", required=True)
                if errands.delete_errand(errand_id):
                    print("Errand deleted.")
                else:
                    print("Errand does not exist.")

            elif choice == "10":
                print("Goodbye!")
                break

            else:
                print("Invalid menu option.")

        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}")
