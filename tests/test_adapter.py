from decimal import Decimal

import pytest

from patterns.structural.adapter import PaymentProcessor, StripeAdapter, StripeAPI


class FakeStripeAPI(StripeAPI):
    def __init__(self):
        self.calls = []

    def charge(self, amount_cents, currency):
        self.calls.append((amount_cents, currency))
        return "approved"


@pytest.mark.parametrize(("amount", "kopecks"), [
    (100, 10_000),
    (1500.50, 150_050),
    (0.29, 29),
    ("0.01", 1),
    (Decimal("10.230"), 1023),
    ("999999999.99", 99_999_999_999),
])
def test_adapter_converts_exactly_and_returns_provider_result(amount, kopecks):
    provider = FakeStripeAPI()
    processor = StripeAdapter(provider)
    assert isinstance(processor, PaymentProcessor)
    assert processor.pay(amount) == "approved"
    assert provider.calls == [(kopecks, "RUB")]


@pytest.mark.parametrize(("amount", "message"), [
    ("error", "сумму числом"),
    (True, "сумму числом"),
    ("NaN", "больше нуля"),
    (float("inf"), "больше нуля"),
    (0, "больше нуля"),
    (-1, "больше нуля"),
    ("1000000000", "больше нуля"),
    ("1.001", "точностью до копеек"),
])
def test_adapter_rejects_bad_amount_before_calling_provider(amount, message):
    provider = FakeStripeAPI()
    with pytest.raises(ValueError, match=message):
        StripeAdapter(provider).pay(amount)
    assert provider.calls == []


def test_demo_provider_returns_receipt_for_each_payment():
    processor = StripeAdapter(StripeAPI())
    assert processor.pay(100) == "Stripe (демо): списано 10000 RUB"
    assert processor.pay(200) == "Stripe (демо): списано 20000 RUB"


def test_provider_failure_propagates():
    class Unavailable(StripeAPI):
        def charge(self, amount_cents, currency):
            raise RuntimeError("provider unavailable")

    with pytest.raises(RuntimeError, match="provider unavailable"):
        StripeAdapter(Unavailable()).pay(10)
