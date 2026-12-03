# Design Patterns Demo

[English](README.en.md) · [Архитектурные решения](docs/decisions.md) · [![Проверки GitHub Actions](https://github.com/Reevan8899/design-patterns-demo/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Reevan8899/design-patterns-demo/actions/workflows/ci.yml)

Практическая работа № 10 по трём паттернам GoF на Python 3.10+. Уведомления и оплата имитируются локально. Для запуска демонстрации достаточно стандартной библиотеки Python.

## Когда применять паттерны

| Паттерн | Задача и решение | Когда оправдан | Когда достаточно прямого вызова | SOLID |
|---|---|---|---|---|
| Factory Method · порождающий | Создавать email, SMS и push по имени канала. Конкретный `NotificationCreator` переопределяет `create()`, а реестр связывает имя канала с создателем. | Клиенту нужны сменные продукты с общим контрактом, а каналы добавляются независимо от него. | Используется один постоянный канал с простым конструктором. | OCP для новых каналов, DIP для клиента, работающего с `Notification`. |
| Adapter · структурный | Согласовать `pay(amount)` в рублях с демонстрационным `charge(kopecks, currency)`. Адаптер проверяет сумму и передаёт целые копейки. | Интерфейс стороннего или устаревшего компонента задан и расходится с контрактом клиента. | Поставщик уже реализует целевой интерфейс. | DIP через `PaymentProcessor`, SRP для перевода единиц и вызова провайдера. |
| Strategy · поведенческий | Выбирать обычную доставку, экспресс или самовывоз. `DeliveryCalculator` принимает `ShippingStrategy` и позволяет сменить её через `set_strategy()`. | Несколько самостоятельных алгоритмов выбираются во время работы или меняются независимо. | Формула одна и не требует выбора во время работы. | OCP для новых тарифов, SRP для каждой формулы. |

Базовый тариф для обычной доставки — 200 ₽ плюс 50 ₽ за кг и 10 ₽ за км. Для экспресс-доставки — 500 ₽ плюс 100 ₽ за кг и 20 ₽ за км. Самовывоз бесплатен. При оплате допускаются положительные суммы до 999 999 999,99 ₽ с точностью до копеек.

## Запуск

Выполните `python demo.py` из корня проекта и выберите пункт меню. Те же действия доступны отдельными командами.

```sh
python demo.py notify --channel email --to demo@example.test --message "Заказ принят"
python demo.py pay --amount 1500.50
python demo.py ship --method express --weight 2 --distance 10
```

Для доставки доступны `standard`, `express` и `pickup`. Для уведомлений доступны `email`, `sms` и `push`. Справка по аргументам открывается через `python demo.py --help`.

## Тесты

```sh
python -m pip install -r requirements.txt
python -m ruff check .
python -m pytest -v --cov=patterns --cov-report=term-missing --cov-fail-under=90
```

Модули находятся в `patterns/creational`, `patterns/structural` и `patterns/behavioral`. Тесты в `tests/` проверяют создание и расширение фабрики, перевод суммы, смену тарифов, ошибки и запуск CLI отдельным процессом. GitHub Actions запускает Ruff и тесты на Python 3.10 и 3.12 при push и pull request.
