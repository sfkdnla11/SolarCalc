import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from solarcalc.calculator import SolarCalculator
from solarcalc.storage import StorageManager
from solarcalc.models import CalculationResult


class SolarCalcApp:
    """Графічний інтерфейс користувача (Tkinter) для додатка SolarCalc."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("SolarCalc — Калькулятор сонячних панелей")
        self.root.resizable(True, True)

        self.calculator = SolarCalculator()
        self.storage = StorageManager()
        self.last_result: CalculationResult | None = None

        self.build_ui()

        # Автопідбір розміру вікна під масштаб екрана (HiDPI)
        self.root.update_idletasks()
        w = max(self.root.winfo_reqwidth() + 40, 620)
        h = max(self.root.winfo_reqheight() + 30, 520)
        self.root.geometry(f"{w}x{h}")
        self.root.minsize(w, h)

    def build_ui(self) -> None:
        """Формує елементи графічного інтерфейсу."""
        style = ttk.Style()
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"))

        header = ttk.Label(
            self.root,
            text="SolarCalc: Розрахунок генерації та окупності СЕС",
            style="Title.TLabel",
        )
        header.pack(pady=(14, 10))

        # --- Блок вводу даних ---
        input_frame = ttk.LabelFrame(
            self.root, text="Вхідні параметри", padding=12, style="Section.TLabelframe"
        )
        input_frame.pack(fill="x", padx=16, pady=6)

        ttk.Label(input_frame, text="Регіон розташування:").grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.region_var = tk.StringVar(value="Київська обл.")
        self.region_combo = ttk.Combobox(
            input_frame,
            textvariable=self.region_var,
            values=list(self.calculator.REGIONS.keys()),
            state="readonly",
            width=26,
        )
        self.region_combo.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)

        ttk.Label(input_frame, text="Корисна площа даху (5–1000 м²):").grid(
            row=1, column=0, sticky="w", pady=5
        )
        self.area_var = tk.StringVar(value="40")
        ttk.Entry(input_frame, textvariable=self.area_var, width=28).grid(
            row=1, column=1, sticky="ew", padx=(10, 0), pady=5
        )

        ttk.Label(input_frame, text="Тариф на е/е (грн/кВт·год):").grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.tariff_var = tk.StringVar(value="4.32")
        ttk.Entry(input_frame, textvariable=self.tariff_var, width=28).grid(
            row=2, column=1, sticky="ew", padx=(10, 0), pady=5
        )

        ttk.Label(input_frame, text="Орієнтовний бюджет (грн):").grid(
            row=3, column=0, sticky="w", pady=5
        )
        self.budget_var = tk.StringVar(value="250000")
        ttk.Entry(input_frame, textvariable=self.budget_var, width=28).grid(
            row=3, column=1, sticky="ew", padx=(10, 0), pady=5
        )

        input_frame.columnconfigure(1, weight=1)

        # --- Панель керування ---
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=16, pady=10)

        ttk.Button(btn_frame, text="Розрахувати", command=self.on_calculate_click).pack(
            side="left", expand=True, fill="x", padx=4
        )
        ttk.Button(btn_frame, text="Очистити", command=self.on_clear_click).pack(
            side="left", expand=True, fill="x", padx=4
        )
        ttk.Button(
            btn_frame, text="Експортувати звіт", command=self.on_export_click
        ).pack(side="left", expand=True, fill="x", padx=4)

        # --- Блок результатів ---
        res_frame = ttk.LabelFrame(
            self.root,
            text="Результати обчислень",
            padding=12,
            style="Section.TLabelframe",
        )
        res_frame.pack(fill="both", expand=True, padx=16, pady=(4, 14))

        self.result_labels: dict[str, ttk.Label] = {}
        metrics = [
            ("panels_count", "Кількість сонячних панелей:"),
            ("total_power_kw", "Встановлена потужність системи:"),
            ("monthly_kwh", "Середньомісячна генерація:"),
            ("yearly_kwh", "Очікувана річна генерація:"),
            ("monthly_savings_uah", "Щомісячна фінансова економія:"),
            ("payback_years", "Орієнтовний термін окупності:"),
        ]

        for idx, (key, label_text) in enumerate(metrics):
            ttk.Label(res_frame, text=label_text).grid(
                row=idx, column=0, sticky="w", pady=5
            )
            val_lbl = ttk.Label(res_frame, text="—", font=("Segoe UI", 10, "bold"))
            val_lbl.grid(row=idx, column=1, sticky="e", pady=5)
            self.result_labels[key] = val_lbl

        res_frame.columnconfigure(0, weight=1)
        res_frame.columnconfigure(1, weight=1)

    def on_calculate_click(self) -> None:
        """Обробник кнопки «Розрахувати»."""
        try:
            area = float(self.area_var.get().replace(",", "."))
            tariff = float(self.tariff_var.get().replace(",", "."))
            budget = float(self.budget_var.get().replace(",", "."))
        except ValueError:
            messagebox.showerror(
                "Помилка вводу", "Будь ласка, введіть коректні числові значення."
            )

            return

        region = self.region_var.get()
        try:
            result = self.calculator.calculate(area, region, tariff, budget)
        except ValueError as err:
            messagebox.showerror("Некоректні дані", str(err))
            return

        self.last_result = result
        self.storage.save_to_history(result)

        self.result_labels["panels_count"].config(text=f"{result.panels_count} шт.")
        self.result_labels["total_power_kw"].config(
            text=f"{result.total_power_kw:.2f} кВт"
        )
        self.result_labels["monthly_kwh"].config(
            text=f"{result.monthly_kwh:.2f} кВт·год"
        )
        self.result_labels["yearly_kwh"].config(text=f"{result.yearly_kwh:.2f} кВт·год")
        self.result_labels["monthly_savings_uah"].config(
            text=f"{result.monthly_savings_uah:,.2f} грн"
        )
        self.result_labels["payback_years"].config(
            text=f"{result.payback_years:.2f} років"
        )

    def on_clear_click(self) -> None:
        """Очищає поля вводу та відображення результатів."""
        self.area_var.set("")
        self.tariff_var.set("")
        self.budget_var.set("")
        self.last_result = None
        for lbl in self.result_labels.values():
            lbl.config(text="—")

    def on_export_click(self) -> None:
        """Експортує останній результат у текстовий файл."""
        if self.last_result is None:
            messagebox.showwarning("Немає даних", "Спочатку виконайте розрахунок.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстові файли", "*.txt")],
            title="Зберегти звіт SolarCalc",
            initialfile="solarcalc_report.txt",
        )
        if filepath:
            self.storage.export_txt(self.last_result, filepath)
            messagebox.showinfo("Успішно", f"Звіт збережено у файл:\n{filepath}")
