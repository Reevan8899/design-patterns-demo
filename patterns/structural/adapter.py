"""Adapter между оплатой в рублях и вызовом в копейках."""

from abc import ABC, abstractmethod
from decimal import Context, Decimal, InvalidOperation, localcontext

Amount = Decimal | str | int | float
KOPECK = Decimal("0.01")
MAX_AMOUNT = Decimal("999999999.99")


class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, amount: Amount) -> str:
        """Принимает сумму в рублях и возвращает результат оплаты."""


class StripeAPI:
    """Учебная модель стороннего SDK."""

    def charge(self, amount_cents: int, currency: str) -> str:
        return f"Stripe (демо): списано {amount_cents} {currency}"


class StripeAdapter(PaymentProcessor):
    def __init__(self, stripe: StripeAPI) -> None:
        self.stripe = stripe

    def pay(self, amount: Amount) -> str:
        try:
            rubles = Decimal(str(amount))
        except InvalidOperation:
            raise ValueError("Укажите сумму числом.") from None
        if not rubles.is_finite() or not 0 < rubles <= MAX_AMOUNT:
            raise ValueError("Сумма должна быть больше нуля и не превышать 999999999.99 руб.")

        # Сравнение с суммой, выраженной до копеек, выявляет лишние знаки.
        with localcontext(Context(prec=28)):
            exact = rubles.quantize(KOPECK)
            if exact != rubles:
                raise ValueError("Укажите сумму с точностью до копеек.")
            kopecks = int(exact * 100)
        return self.stripe.charge(kopecks, "RUB")
