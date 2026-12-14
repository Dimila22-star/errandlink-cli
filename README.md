# ErrandLink

ErrandLink is a small Python application for coordinating errands between clients and runners. It demonstrates classes, inheritance, encapsulation, one-to-many and many-to-many relationships, JSON persistence, modular design, and a command-line interface.

## Features

- Create and view categories, clients, runners, and errands.
- Update and delete errands.
- Assign or remove runners from errands.
- Preserve relationships in JSON.
- Protect model data with properties and validation.
- Separate CLI, service, model, and storage responsibilities.

## Object-Oriented Relationships

- **One-to-many:** one category or client can be associated with multiple errands. The IDs are stored in `category.errand_ids` and `client.errand_ids`.
- **Many-to-many:** one errand can have multiple runners, and one runner can handle multiple errands. Both `Errand.runner_ids` and `Runner.errand_ids` preserve this relationship.
- **Inheritance:** `Person` is the parent class for `Client`, `Runner`, and `User`.
- **Encapsulation:** `Person` and the domain models use private attributes with properties and setters to validate names, emails, statuses, and prices.

## Project Structure

```text
errandlink-cli/
├── cli/                 # Menu and terminal input
├── data/                # JSON database
├── models/              # Domain classes
├── services/            # Application and business logic
├── storage/             # JSON persistence
├── tests/               # Pytest tests
└── main.py              # Application entry point
```

## Setup

Use Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Test

```bash
pytest -q
```