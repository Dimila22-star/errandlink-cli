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

ErrandLink uses both object relationships and persisted foreign-key-style IDs. This gives
the application convenient domain objects while keeping JSON data simple and avoiding
nested copies of every related record.

```text
Person
├── Client
├── Runner
└── User

Category 1 ─────── * Errand
Client   1 ─────── * Errand
Errand   * ─────── * Runner
```

### Inheritance

`Person` is the base class for `Client`, `Runner`, and `User`. A subclass calls
`super().__init__(...)` to reuse the common `id`, `name`, `email`, and `phone` fields
from `Person`, then adds its own data:

- `Client` adds `address` and `errands`.
- `Runner` adds `status` and `errands`.
- `User` adds `password`.

This is an **is-a** relationship: a `Client`, `Runner`, or `User` is also a `Person`.
The subclasses inherit `Person`'s properties and validation while overriding or extending
their serialized data in `to_dict()` and `from_dict()`.

### Encapsulation

Domain attributes are stored behind private fields such as `_name`, `_email`, `_status`,
and `_price`. Public properties read and validate those fields. For example, an empty
name raises `ValueError`, email addresses are normalized, runner status is restricted to
`available`, `busy`, or `inactive`, and errand prices cannot be negative.

### One-to-many relationships

`Category` and `Client` each own a collection of errands through `category.errands` and
`client.errands`. In the opposite direction, `Errand.category` and `Errand.client` point
back to the associated objects. These relationships correspond to JSON IDs such as
`category_id`, `client_id`, and each category or client's `errand_ids` list.

`ErrandService` is responsible for keeping the in-memory objects and stored ID lists
consistent when errands are created, updated, or deleted.

### Many-to-many relationships

An errand can have multiple runners, and a runner can handle multiple errands:

- `Errand.runners` contains `Runner` instances.
- `Runner.errands` contains `Errand` instances.
- `Errand.runner_ids` and `Runner.errand_ids` expose the corresponding persisted IDs.

When a runner is assigned or removed, `ErrandService.assign_runner()` and
`ErrandService.remove_runner()` update both sides of the relationship. The JSON records
store these links as `runner_ids` on an errand and `errand_ids` on a runner.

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