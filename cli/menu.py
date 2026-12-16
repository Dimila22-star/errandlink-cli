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

                category = None
                if category_id is not None:
                    category_data = storage.get_by_id("categories", category_id)
                    if not category_data:
                        print("Category ID does not exist.")
                        continue
                    from models.category import Category
                    category = Category.from_dict(category_data)

                client = None
                if client_id is not None:
                    client_data = storage.get_by_id("clients", client_id)
                    if not client_data:
                        print("Client ID does not exist.")
                        continue
                    from models.client_ import Client
                    client = Client.from_dict(client_data)

                item = errands.create_errand(
                    title,
                    description,
                    category,
                    client,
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
                        f" | client={item.client.name if item.client else None}"
                        f" | category={item.category.name if item.category else None}"
                        f" | runners={[runner.name for runner in item.runners]}"
                    )

            elif choice == "6":
                errand_id = prompt_int("Errand ID", required=True)
                errand = errands.get_errand(errand_id)
                if errand is None:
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
                item = errands.update_errand(errand, **changes)
                print(f"Updated errand #{item.id}")

            elif choice == "7":
                errand_id = prompt_int("Errand ID", required=True)
                runner_id = prompt_int("Runner ID", required=True)
                errand = errands.get_errand(errand_id)
                runner_data = storage.get_by_id("runners", runner_id)
                if errand is None:
                    print("Errand does not exist.")
                elif runner_data is None:
                    print("Runner does not exist.")
                else:
                    from models.runner import Runner
                    runner = Runner.from_dict(runner_data)
                    item = errands.assign_runner(errand, runner)
                    print(f"Assigned runner #{runner.id} to errand #{errand.id}")

            elif choice == "8":
                errand_id = prompt_int("Errand ID", required=True)
                runner_id = prompt_int("Runner ID", required=True)
                errand = errands.get_errand(errand_id)
                runner_data = storage.get_by_id("runners", runner_id)
                if errand is None:
                    print("Errand does not exist.")
                elif runner_data is None:
                    print("Runner does not exist.")
                else:
                    from models.runner import Runner
                    runner = Runner.from_dict(runner_data)
                    item = errands.remove_runner(errand, runner)
                    print(f"Removed runner #{runner.id} from errand #{errand.id}")

            elif choice == "9":
                errand_id = prompt_int("Errand ID", required=True)
                errand = errands.get_errand(errand_id)
                if errand is not None and errands.delete_errand(errand):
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
