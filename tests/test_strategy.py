import pytest

from patterns.behavioral.strategy import (
    DeliveryCalculator,
    ExpressShipping,
    PickupShipping,
    ShippingStrategy,
    StandardShipping,
)


@pytest.mark.parametrize(("strategy", "expected"), [
    (StandardShipping(), 400),
    (ExpressShipping(), 900),
    (PickupShipping(), 0),
])
def test_shipping_rates(strategy, expected):
    assert DeliveryCalculator(strategy).total(2, 10) == expected


def test_context_can_switch_strategy_repeatedly():
    calculator = DeliveryCalculator(StandardShipping())
    assert calculator.total(1, 5) == 300
    calculator.set_strategy(ExpressShipping())
    assert calculator.total(1, 5) == 700
    calculator.set_strategy(PickupShipping())
    assert calculator.total(1, 5) == 0


def test_new_strategy_can_use_the_same_context():
    class LocalCourier(ShippingStrategy):
        def calculate(self, weight_kg, distance_km):
            return 25 * (weight_kg + distance_km)

    calculator = DeliveryCalculator(LocalCourier())
    assert calculator.total(0.5, 1.5) == 50


def test_zero_weight_and_distance_leave_the_base_rate():
    calculator = DeliveryCalculator(StandardShipping())
    assert calculator.total(0, 0) == 200


@pytest.mark.parametrize(("weight", "distance", "field"), [
    (-1, 10, "Вес"),
    (2, -10, "Расстояние"),
    (float("nan"), 10, "Вес"),
    (2, float("inf"), "Расстояние"),
    (True, 10, "Вес"),
    ("2", 10, "Вес"),
])
def test_invalid_measurements_are_rejected(weight, distance, field):
    with pytest.raises(ValueError, match=field):
        DeliveryCalculator(PickupShipping()).total(weight, distance)


def test_tariff_overflow_is_reported():
    with pytest.raises(ValueError, match="Стоимость доставки"):
        DeliveryCalculator(ExpressShipping()).total(1e308, 10)
