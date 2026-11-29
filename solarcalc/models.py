from dataclasses import dataclass, asdict


@dataclass
class CalculationResult:
    """Модель даних результату одного розрахунку сонячної електростанції."""

    timestamp: str
    region: str
    roof_area: float
    tariff: float
    budget: float
    panels_count: int
    total_power_kw: float
    monthly_kwh: float
    yearly_kwh: float
    monthly_savings_uah: float
    payback_years: float

    def to_dict(self) -> dict:
        """Повертає результат у вигляді словника для збереження в JSON."""
        return asdict(self)

    def format_report(self) -> str:
        """Форматує текстовий звіт для експорту у файл .txt."""
        return (
            "========================================\n"
            "      ЗВІТ РОЗРАХУНКУ — SolarCalc\n"
            "========================================\n"
            f"Дата та час:           {self.timestamp}\n"
            f"Регіон:                {self.region}\n"
            f"Площа даху:            {self.roof_area:.2f} м²\n"
            f"Тариф на е/е:          {self.tariff:.2f} грн/кВт·год\n"
            f"Бюджет інвестицій:     {self.budget:,.2f} грн\n"
            "----------------------------------------\n"
            f"Кількість панелей:     {self.panels_count} шт.\n"
            f"Загальна потужність:   {self.total_power_kw:.2f} кВт\n"
            f"Місячна генерація:     {self.monthly_kwh:.2f} кВт·год\n"
            f"Річна генерація:       {self.yearly_kwh:.2f} кВт·год\n"
            f"Місячна економія:      {self.monthly_savings_uah:,.2f} грн\n"
            f"Термін окупності:      {self.payback_years:.2f} років\n"
            "========================================\n"
        )
