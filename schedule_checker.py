import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, ttk

window = tk.Tk()
window.title("Work and Class Schedule Checker")

form = ttk.Frame(window, padding=16)
form.pack(fill="both", expand=True)
form.columnconfigure(1, weight=1)
form.rowconfigure(9, weight=1)

ttk.Label(form, text="Schedule Entry").grid(
    row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
)

ttk.Label(form, text="Entry type").grid(row=1, column=0, sticky="w")
entry_type = ttk.Combobox(
    form,
    values=("Work Shift", "Class", "Assignment Deadline"),
    state="readonly",
)
entry_type.current(0)
entry_type.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=4)

fields = {}
labels = ("Name", "Date (YYYY-MM-DD)", "Start or due time (HH:MM)", "End time (HH:MM)")
for row, label in enumerate(labels, start=2):
    ttk.Label(form, text=label).grid(row=row, column=0, sticky="w")
    fields[label] = ttk.Entry(form)
    fields[label].grid(row=row, column=1, sticky="ew", padx=(12, 0), pady=4)

entries = []
status = tk.StringVar(value="0 entries added")


def update_end_field(event):
    end_field = fields["End time (HH:MM)"]
    if entry_type.get() == "Assignment Deadline":
        end_field.delete(0, tk.END)
        end_field.state(["disabled"])
    else:
        end_field.state(["!disabled"])


entry_type.bind("<<ComboboxSelected>>", update_end_field)


def has_work_class_conflict(entry):
    other_type = {"Work Shift": "Class", "Class": "Work Shift"}.get(entry["type"])
    return any(
        other["type"] == other_type
        and entry["start"] < other["end"]
        and other["start"] < entry["end"]
        for other in entries
    )


def deadline_during_shift(entry):
    return any(
        shift["type"] == "Work Shift"
        and shift["start"] <= entry["start"] < shift["end"]
        for shift in entries
    )


def refresh_schedule():
    for row_id in schedule_table.get_children():
        schedule_table.delete(row_id)

    for entry in sorted(entries, key=lambda entry: entry["start"]):
        start = entry["start"]
        end = entry["end"]
        conflict = ""

        if entry["type"] == "Assignment Deadline":
            if deadline_during_shift(entry):
                conflict = "Due during work shift"
        elif has_work_class_conflict(entry):
            conflict = "Work/class overlap"

        schedule_table.insert(
            "", "end",
            values=(
                start.strftime("%Y-%m-%d"),
                start.strftime("%H:%M"),
                end.strftime("%H:%M") if end is not None else "",
                entry["type"],
                entry["name"],
                conflict,
            ),
        )


def refresh_weekly_hours():
    hours_by_week = {}

    for entry in entries:
        if entry["type"] != "Work Shift":
            continue

        shift_date = entry["start"].date()
        monday = shift_date - timedelta(days=shift_date.weekday())
        duration = entry["end"] - entry["start"]
        hours_by_week[monday] = (
            hours_by_week.get(monday, timedelta()) + duration
        )

    weekly_hours.delete(0, tk.END)
    if not hours_by_week:
        weekly_hours.insert(tk.END, "No work shifts added yet.")
        return

    for monday, duration in sorted(hours_by_week.items()):
        sunday = monday + timedelta(days=6)
        hours = duration.total_seconds() / 3600
        weekly_hours.insert(
            tk.END, f"{monday:%Y-%m-%d} to {sunday:%Y-%m-%d}   {hours:.2f} hours"
        )


def add_entry():
    kind = entry_type.get()
    name = fields["Name"].get().strip()
    date = fields["Date (YYYY-MM-DD)"].get().strip()
    start_text = fields["Start or due time (HH:MM)"].get().strip()
    end_text = fields["End time (HH:MM)"].get().strip()

    if not name:
        messagebox.showerror("Missing name", "Enter a name for this entry.")
        return

    try:
        start = datetime.strptime(f"{date} {start_text}", "%Y-%m-%d %H:%M")
        end = None
        if kind != "Assignment Deadline":
            end = datetime.strptime(f"{date} {end_text}", "%Y-%m-%d %H:%M")
    except ValueError:
        messagebox.showerror(
            "Invalid date or time",
            "Use YYYY-MM-DD for the date and 24-hour times like 14:30.",
        )
        return

    if end is not None and end <= start:
        messagebox.showerror(
            "Invalid time range", "End time must be after start time."
        )
        return

    entries.append({
        "type": kind,
        "name": name,
        "start": start,
        "end": end,
    })
    refresh_schedule()
    refresh_weekly_hours()
    status.set(f"Added {name}. Total entries: {len(entries)}")

    for field in fields.values():
        if not field.instate(["disabled"]):
            field.delete(0, tk.END)


ttk.Button(form, text="Add Entry", command=add_entry).grid(
    row=6, column=0, columnspan=2, sticky="ew", pady=(12, 4)
)
ttk.Label(form, textvariable=status).grid(
    row=7, column=0, columnspan=2, sticky="w"
)

ttk.Label(form, text="Schedule").grid(
    row=8, column=0, columnspan=2, sticky="w", pady=(12, 4)
)

columns = ("Date", "Start / Due", "End", "Type", "Name", "Conflict")
schedule_table = ttk.Treeview(form, columns=columns, show="headings", height=7)
for column, width in zip(columns, (100, 85, 65, 140, 160, 155)):
    schedule_table.heading(column, text=column)
    schedule_table.column(column, width=width, stretch=(column == "Name"))

schedule_table.grid(row=9, column=0, columnspan=2, sticky="nsew")

scrollbar = ttk.Scrollbar(form, orient="vertical", command=schedule_table.yview)
scrollbar.grid(row=9, column=2, sticky="ns")
schedule_table.configure(yscrollcommand=scrollbar.set)

ttk.Label(form, text="Weekly Work Hours").grid(
    row=10, column=0, columnspan=2, sticky="w", pady=(12, 4)
)
weekly_hours = tk.Listbox(form, height=4)
weekly_hours.grid(row=11, column=0, columnspan=2, sticky="ew")

hours_scrollbar = ttk.Scrollbar(form, orient="vertical", command=weekly_hours.yview)
hours_scrollbar.grid(row=11, column=2, sticky="ns")
weekly_hours.configure(yscrollcommand=hours_scrollbar.set)

refresh_weekly_hours()
window.mainloop()