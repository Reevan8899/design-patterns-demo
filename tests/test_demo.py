import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_demo(*args: str, answers: str = ""):
    return subprocess.run(
        [sys.executable, "-X", "utf8", "demo.py", *args],
        cwd=ROOT, input=answers, encoding="utf-8", capture_output=True, timeout=10,
    )


@pytest.mark.parametrize(("args", "expected"), [
    (("notify", "--channel", "email", "--to", "demo@example.test", "--message", "Привет"),
     "[EMAIL] Кому: demo@example.test | Привет"),
    (("pay", "--amount", "0.29"), "Stripe (демо): списано 29 RUB"),
    (("ship", "--method", "express", "--weight", "2", "--distance", "10"), "Стоимость доставки: 900.00 ₽"),
])
def test_each_cli_command(args, expected):
    result = run_demo(*args)
    assert result.returncode == 0 and result.stdout.strip() == expected


@pytest.mark.parametrize(("answers", "expected"), [
    ("1\nsms\nuser\nЗаказ принят\n", "[SMS] Кому: user | Заказ принят"),
    ("2\n1500.50\n", "Stripe (демо): списано 150050 RUB"),
    ("3\npickup\n2\n10\n", "Стоимость доставки: 0.00 ₽"),
])
def test_menu_dispatches_each_choice(answers, expected):
    result = run_demo(answers=answers)
    assert result.returncode == 0
    assert "Действие (1–3):" in result.stdout and expected in result.stdout


@pytest.mark.parametrize(("args", "error"), [
    (("notify", "--channel", "fax", "--to", "user", "--message", "Текст"), "Неизвестный тип"),
    (("pay", "--amount", "1.001"), "точностью до копеек"),
    (("ship", "--method", "standard", "--weight", "-1", "--distance", "0"), "Вес должен быть"),
])
def test_cli_reports_errors_instead_of_success(args, error):
    result = run_demo(*args)
    assert result.returncode == 2 and error in result.stderr and result.stdout == ""


def test_menu_reports_invalid_choice():
    result = run_demo(answers="5\n")
    assert result.returncode == 2 and "пункт 1, 2 или 3" in result.stderr


def test_end_of_input_exits_menu():
    result = run_demo()
    assert result.returncode == 0 and "Ввод завершён." in result.stdout


def test_help_lists_available_commands():
    result = run_demo("--help")
    assert result.returncode == 0 and "{notify,pay,ship}" in result.stdout
