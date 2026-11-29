import math
from datetime import datetime

from solarcalc.models import CalculationResult


class SolarCalculator:
    """Модуль валідації вхідних параметрів та математичних розрахунків СЕС."""

    # Усереднені пікові сонячні години на добу за регіонами України
    REGIONS: dict[str, float] = {
        "Київська обл.": 3.6,
        "Одеська обл.": 4.3,
        "Львівська обл.": 3.3,
        "Дніпропетровська обл.": 4.0,
        "Харківська обл.": 3.8,
        "Вінницька обл.": 3.7,
        "Запорізька обл.": 4.2,
        "Полтавська обл.": 3.7,
        "Івано-Франківська обл.": 3.4,
        "Чернігівська обл.": 3.4,
    }

    PANEL_AREA: float = 2.0  # Площа однієї стандартної панелі, м²
    PANEL_POWER_KW: float = 0.45  # Номінальна потужність панелі, кВт
    EFFICIENCY: float = (
        0.85  # Коефіцієнт ефективності системи (втрати інвертора/проводки)
    )
    MIN_ROOF_AREA: float = 5.0
    MAX_ROOF_AREA: float = 1000.0

    def validate(self, area: float, tariff: float, budget: float, region: str) -> bool:
        """Перевіряє коректність вхідних даних. Викидає ValueError при порушенні обмежень."""
        if region not in self.REGIONS:
            raise ValueError(f"Невідомий регіон: {region}")
        if not (self.MIN_ROOF_AREA <= area <= self.MAX_ROOF_AREA):
            raise ValueError(
                f"Площа даху має бути в межах від {self.MIN_ROOF_AREA} до {self.MAX_ROOF_AREA} м²."
            )
        if tariff <= 0:
            raise ValueError("Тариф на електроенергію має бути більшим за 0.")
        if budget <= 0:
            raise ValueError("Бюджет інвестицій має бути більшим за 0.")
        return True

    def calculate(
        self, area: float, region: str, tariff: float, budget: float
    ) -> CalculationResult:
        """Виконує повний розрахунок показників сонячної електростанції."""
        self.validate(area, tariff, budget, region)

        sun_hours = self.REGIONS[region]
        panels_count = math.floor(area / self.PANEL_AREA)
        total_power_kw = round(panels_count * self.PANEL_POWER_KW, 2)
        monthly_kwh = round(total_power_kw * sun_hours * 30 * self.EFFICIENCY, 2)
        yearly_kwh = round(monthly_kwh * 12, 2)
        monthly_savings_uah = round(monthly_kwh * tariff, 2)
        yearly_savings_uah = monthly_savings_uah * 12
        payback_years = (
            round(budget / yearly_savings_uah, 2) if yearly_savings_uah > 0 else 0.0
        )

        return CalculationResult(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            region=region,
            roof_area=area,
            tariff=tariff,
            budget=budget,
            panels_count=panels_count,
            total_power_kw=total_power_kw,
            monthly_kwh=monthly_kwh,
            yearly_kwh=yearly_kwh,
            monthly_savings_uah=monthly_savings_uah,
            payback_years=payback_years,
        )
