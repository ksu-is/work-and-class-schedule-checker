import tkinter as tk
from tkinter import ttk

window = tk.Tk()
window.title("Work and Class Schedule Checker")

form = ttk.Frame(window, padding=16)
form.pack(fill="both", expand=True)
form.columnconfigure(1, weight=1)

ttk.Label(form, text="Schedule Entry").grid(
    row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
)

ttk.Label(form, text="Entry type").grid(row=1, column=0, sticky="w")
entry_type = ttk.Combobox(
    form, values=("Work Shift", "Class"), state="readonly"
)
entry_type.current(0)
entry_type.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=4)

fields = {}
for row, label in enumerate(("Name", "Date (YYYY-MM-DD)", "Start time (HH:MM)",
                             "End time (HH:MM)"), start=2):
    ttk.Label(form, text=label).grid(row=row, column=0, sticky="w")
    fields[label] = ttk.Entry(form)
    fields[label].grid(row=row, column=1, sticky="ew", padx=(12, 0), pady=4)

window.mainloop()