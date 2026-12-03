"""Strategy для взаимозаменяемых тарифов доставки."""

from abc import ABC, abstractmethod
from sys import float_info


class ShippingStrategy(ABC):
    @abstractmethod
    def calculate(self, weight_kg: float, distance_km: float) -> float:
        """Рассчитывает стоимость для проверенных веса и расстояния."""


class StandardShipping(ShippingStrategy):
    def calculate(self, weight_kg: float, distance_km: float) -> float:
        return 200 + weight_kg * 50 + distance_km * 10


class ExpressShipping(ShippingStrategy):
    def calculate(self, weight_kg: float, distance_km: float) -> float:
        return 500 + weight_kg * 100 + distance_km * 20


class PickupShipping(ShippingStrategy):
    def calculate(self, weight_kg: float, distance_km: float) -> float:
        return 0.0


class DeliveryCalculator:
    def __init__(self, strategy: ShippingStrategy) -> None:
        self._strategy = strategy

    def set_strategy(self, strategy: ShippingStrategy) -> None:
        """Меняет алгоритм расчёта в существующем контексте."""
        self._strategy = strategy

    def total(self, weight_kg: float, distance_km: float) -> float:
        measurements = (
            (weight_kg, "Вес должен быть конечным неотрицательным числом."),
            (distance_km, "Расстояние должно быть конечным неотрицательным числом."),
        )
        for value, error in measurements:
            if type(value) not in (int, float) or not 0 <= value <= float_info.max:
                raise ValueError(error)
        price = self._strategy.calculate(float(weight_kg), float(distance_km))
        if not 0 <= price <= float_info.max:
            raise ValueError("Стоимость доставки должна быть конечной и неотрицательной.")
        return price
