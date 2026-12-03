# Design Patterns Demo

[Русский](README.md) · [Architecture decisions in Russian](docs/decisions.md) · [![GitHub Actions checks](https://github.com/Reevan8899/design-patterns-demo/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Reevan8899/design-patterns-demo/actions/workflows/ci.yml)

Practical assignment 10 covers three GoF patterns in Python 3.10+. Notifications and payments are simulated locally. The demonstration uses the Python standard library.

## When to use each pattern

| Pattern | Problem and design | When it pays off | When a direct call is enough | SOLID |
|---|---|---|---|---|
| Factory Method · creational | Create email, SMS, and push notifications by channel name. Each `NotificationCreator` subclass overrides `create()`. A registry maps channel names to creators. | The client needs interchangeable products with a shared contract, and channels can be added independently. | A single channel has a straightforward constructor. | OCP for new channels and DIP for the client that uses `Notification`. |
| Adapter · structural | Connect `pay(amount)` in rubles to the demonstration provider's `charge(kopecks, currency)`. The adapter validates amounts and passes whole kopecks. | A third-party or legacy component has a fixed interface that differs from the client's contract. | The provider already implements the target interface. | DIP through `PaymentProcessor` and SRP for conversion and provider calls. |
| Strategy · behavioral | Choose standard, express, or pickup shipping. `DeliveryCalculator` takes a `ShippingStrategy` and can replace it through `set_strategy()`. | Independent algorithms can change or be selected at runtime. | A single formula meets the requirement. | OCP for new tariffs and SRP for each formula. |

Standard shipping costs RUB 200 plus RUB 50 per kg and RUB 10 per km. Express costs RUB 500 plus RUB 100 per kg and RUB 20 per km. Pickup is free. Payments accept positive amounts up to RUB 999,999,999.99 in whole kopecks.

## Run the demo

Run `python demo.py` from the project root and pick an option from the menu. The same operations work as subcommands.

```sh
python demo.py notify --channel email --to demo@example.test --message "Order accepted"
python demo.py pay --amount 1500.50
python demo.py ship --method express --weight 2 --distance 10
```

Shipping methods are `standard`, `express`, and `pickup`. Notification channels are `email`, `sms`, and `push`. Run `python demo.py --help` for the argument reference. The CLI displays its prompts and results in Russian.

## Tests

```sh
python -m pip install -r requirements.txt
python -m ruff check .
python -m pytest -v --cov=patterns --cov-report=term-missing --cov-fail-under=90
```

Pattern modules are in `patterns/creational`, `patterns/structural`, and `patterns/behavioral`. Tests in `tests/` cover factory creation and extension, amount conversion, tariff changes, errors, and the CLI as a separate process. GitHub Actions runs Ruff and tests on Python 3.10 and 3.12 on push and pull request events.
