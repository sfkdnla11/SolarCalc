import tkinter as tk
from solarcalc.gui import SolarCalcApp


def main() -> None:
    root = tk.Tk()
    SolarCalcApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
