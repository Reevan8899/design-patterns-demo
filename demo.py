"""Локальная демонстрация трёх паттернов из командной строки."""

import argparse
import sys

from patterns.behavioral.strategy import (
    DeliveryCalculator,
    ExpressShipping,
    PickupShipping,
    StandardShipping,
)
from patterns.creational.factory_method import NotificationFactory
from patterns.structural.adapter import PaymentProcessor, StripeAdapter, StripeAPI

SHIPPING = {"standard": StandardShipping, "express": ExpressShipping, "pickup": PickupShipping}


def nonblank(value: str) -> str:
    if not value.strip():
        raise argparse.ArgumentTypeError("Поле должно содержать текст.")
    return value.strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Демонстрация паттернов GoF")
    commands = parser.add_subparsers(dest="command", required=True)
    notify = commands.add_parser("notify", help="Подготовить уведомление")
    notify.add_argument("--channel", required=True, help="email, sms или push")
    notify.add_argument("--to", required=True, type=nonblank, help="Получатель")
    notify.add_argument("--message", required=True, type=nonblank, help="Текст уведомления")
    pay = commands.add_parser("pay", help="Провести учебную оплату")
    pay.add_argument("--amount", required=True, help="Сумма в рублях через точку")
    ship = commands.add_parser("ship", help="Рассчитать стоимость доставки")
    ship.add_argument("--method", choices=SHIPPING, required=True, help="Тариф")
    ship.add_argument("--weight", required=True, type=float, help="Вес в килограммах")
    ship.add_argument("--distance", required=True, type=float, help="Расстояние в километрах")
    return parser


def read_menu() -> list[str]:
    print("1. Уведомление\n2. Учебная оплата\n3. Стоимость доставки")
    choice = input("Действие (1–3): ").strip()
    if choice == "1":
        return [
            "notify",
            "--channel=" + input("Канал (email, sms, push): ").strip(),
            "--to=" + input("Получатель: "),
            "--message=" + input("Сообщение: "),
        ]
    if choice == "2":
        return ["pay", "--amount=" + input("Сумма в рублях: ")]
    if choice == "3":
        return [
            "ship",
            "--method=" + input("Тариф (standard, express, pickup): ").strip(),
            "--weight=" + input("Вес, кг: "),
            "--distance=" + input("Расстояние, км: "),
        ]
    raise ValueError("Выберите пункт 1, 2 или 3.")


def run(args: argparse.Namespace) -> str:
    match args.command:
        case "notify":
            notification = NotificationFactory().create(args.channel)
            return notification.send(args.to, args.message)
        case "pay":
            processor: PaymentProcessor = StripeAdapter(StripeAPI())
            return processor.pay(args.amount)
        case "ship":
            calculator = DeliveryCalculator(SHIPPING[args.method]())
            total = calculator.total(args.weight, args.distance)
            return f"Стоимость доставки: {total:.2f} ₽"
    raise ValueError("Выберите действие через меню или --help.")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        args = build_parser().parse_args(argv or read_menu())
        print(run(args))
    except ValueError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2
    except EOFError:
        print("Ввод завершён.")
    except KeyboardInterrupt:
        print("\nВвод прерван.")
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
