"""Wellampitiya Rest guesthouse booking and expense manager."""

from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from database import connect_db, create_tables


create_tables()

NAVY = "#18344D"
BLUE = "#2878B5"
LIGHT = "#F3F6FA"
WHITE = "#FFFFFF"
GREEN = "#249B72"
RED = "#B54747"
MUTED = "#64748B"
BORDER = "#E1E8EF"
FONT = "Segoe UI"


def money(value):
    return f"Rs. {float(value or 0):,.2f}"


def parse_date(value, field_name):
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must use YYYY-MM-DD format.")


def parse_amount(value, field_name, allow_zero=False):
    try:
        amount = Decimal(value.strip()).quantize(Decimal("0.01"))
    except (InvalidOperation, AttributeError):
        raise ValueError(f"{field_name} must be a valid amount.")
    if amount < 0 or (not allow_zero and amount == 0):
        condition = "zero or greater" if allow_zero else "greater than zero"
        raise ValueError(f"{field_name} must be {condition}.")
    return amount


def add_heading(parent, title, subtitle=None):
    tk.Label(parent, text=title, font=(FONT, 19, "bold"), bg=LIGHT, fg=NAVY).pack(
        anchor="w", padx=20, pady=(18, 2)
    )
    if subtitle:
        tk.Label(parent, text=subtitle, font=(FONT, 10), bg=LIGHT, fg=MUTED).pack(
            anchor="w", padx=20, pady=(0, 12)
        )


def make_tree(parent, columns, headings, widths, height=12):
    frame = tk.Frame(parent, bg=WHITE)
    frame.pack(fill="both", expand=True, padx=20, pady=(8, 16))
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    vertical = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    horizontal = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    for column, heading, width in zip(columns, headings, widths):
        tree.heading(column, text=heading)
        tree.column(column, width=width, minwidth=80, anchor="w")
    tree.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    tree.tag_configure("available", foreground=GREEN)
    tree.tag_configure("busy", foreground=RED)
    return tree


def get_rooms():
    with connect_db() as connection:
        return connection.execute(
            "SELECT room_name, room_type FROM rooms ORDER BY id"
        ).fetchall()


def get_dashboard_values():
    month = date.today().strftime("%Y-%m")
    with connect_db() as connection:
        rooms = connection.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
        bookings = connection.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
        income = connection.execute(
            "SELECT COALESCE(SUM(total_amount), 0) FROM bookings WHERE substr(check_in, 1, 7) = ?",
            (month,),
        ).fetchone()[0]
    return rooms, bookings, income


# Main dashboard
root = tk.Tk()
root.title("Wellampitiya Rest - Management System")
root.geometry("1120x760")
root.minsize(820, 620)
root.configure(bg=LIGHT)

style = ttk.Style(root)
try:
    style.theme_use("clam")
except tk.TclError:
    pass
style.configure("Treeview", rowheight=28, font=(FONT, 10), background=WHITE, fieldbackground=WHITE)
style.configure("Treeview.Heading", font=(FONT, 10, "bold"), background="#EAF0F6", foreground=NAVY)
style.configure("TNotebook.Tab", padding=(14, 8), font=(FONT, 10, "bold"))

header = tk.Frame(root, bg=NAVY, height=82)
header.pack(fill="x")
header.pack_propagate(False)
tk.Label(header, text="Wellampitiya Rest", font=(FONT, 23, "bold"), fg=WHITE, bg=NAVY).pack(
    side="left", padx=25, pady=17
)
tk.Label(header, text="GUESTHOUSE MANAGEMENT SYSTEM", font=(FONT, 10), fg="#D5E4F0", bg=NAVY).pack(
    side="right", padx=25
)

content = tk.Frame(root, bg=LIGHT, padx=24, pady=16)
content.pack(fill="both", expand=True)
tk.Label(content, text="Dashboard", font=(FONT, 22, "bold"), bg=LIGHT, fg=NAVY).pack(
    anchor="w", pady=(0, 4)
)
tk.Label(content, text="Bookings, room availability, expenses and financial summaries.",
         font=(FONT, 10), bg=LIGHT, fg=MUTED).pack(anchor="w", pady=(0, 14))

cards = tk.Frame(content, bg=LIGHT)
cards.pack(fill="x", pady=(0, 20))


def create_card(title, value, color):
    card = tk.Frame(cards, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, padx=18, pady=15)
    card.pack(side="left", fill="both", expand=True, padx=(0, 10))
    tk.Label(card, text=title, font=(FONT, 10), bg=WHITE, fg=MUTED).pack(anchor="w")
    label = tk.Label(card, text=value, font=(FONT, 20, "bold"), bg=WHITE, fg=color)
    label.pack(anchor="w", pady=(7, 0))
    return label


room_value_label = create_card("Total Rooms", "—", BLUE)
booking_value_label = create_card("Total Bookings", "—", GREEN)
income_value_label = create_card("Monthly Total Income", "—", NAVY)


def refresh_dashboard():
    try:
        rooms, bookings, income = get_dashboard_values()
        room_value_label.config(text=str(rooms))
        booking_value_label.config(text=str(bookings))
        income_value_label.config(text=money(income))
    except sqlite3.Error as error:
        messagebox.showerror("Database Error", f"Could not refresh the dashboard:\n\n{error}", parent=root)


def create_menu_button(parent, text, command, row, column, color=NAVY):
    button = tk.Button(
        parent, text=text, command=command, font=(FONT, 11, "bold"),
        bg=WHITE, fg=color, activebackground="#E5EEF7", activeforeground=NAVY,
        relief="flat", bd=0, cursor="hand2", height=2, padx=10,
    )
    button.grid(row=row, column=column, sticky="ew", padx=6, pady=6)
    return button


tk.Label(content, text="Management", font=(FONT, 15, "bold"), bg=LIGHT, fg=NAVY).pack(
    anchor="w", pady=(0, 6)
)
menu = tk.Frame(content, bg=LIGHT)
menu.pack(fill="x")
for column in range(3):
    menu.columnconfigure(column, weight=1, uniform="menu")


def add_booking(existing=None, refresh_callback=None):
    if existing is None:
        return add_booking_simple(refresh_callback)

    is_edit = existing is not None
    window = tk.Toplevel(root)
    window.title("Edit Booking" if is_edit else "Add New Booking")
    window.geometry("620x730")
    window.minsize(480, 520)
    window.configure(bg=LIGHT)
    window.transient(root)
    add_heading(window, "Edit Booking" if is_edit else "Add New Booking",
                "Enter stay, guest and payment details. Dates use YYYY-MM-DD.")

    outer = tk.Frame(window, bg=LIGHT)
    outer.pack(fill="both", expand=True, padx=16, pady=(0, 16))
    canvas = tk.Canvas(outer, bg=WHITE, highlightthickness=0)
    scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    form = tk.Frame(canvas, bg=WHITE, padx=24, pady=15)
    form_id = canvas.create_window((0, 0), window=form, anchor="nw")
    form.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda event: canvas.itemconfigure(form_id, width=event.width))

    def on_mousewheel(event):
        canvas.yview_scroll(int(-event.delta / 120), "units")
    canvas.bind_all("<MouseWheel>", on_mousewheel, add="+")
    window.bind("<Destroy>", lambda event: canvas.unbind_all("<MouseWheel>") if event.widget is window else None)

    values = {
        "Guest Name": existing["customer_name"] if is_edit else "",
        "Contact Number": existing["phone"] if is_edit else "",
        "Check-in Date (YYYY-MM-DD)": existing["check_in"] if is_edit else date.today().isoformat(),
        "Check-out Date (YYYY-MM-DD)": existing["check_out"] if is_edit else "",
        "Number of Guests": str(existing["guests"]) if is_edit else "1",
        "Total Amount (Rs.)": str(existing["total_amount"]) if is_edit else "",
        "Advance Payment (Rs.)": str(existing["advance_paid"]) if is_edit else "0",
        "Additional Notes": existing["notes"] if is_edit and existing["notes"] else "",
    }
    fields = {}

    def create_field(label, initial):
        tk.Label(form, text=label, font=(FONT, 10, "bold"), bg=WHITE, fg=NAVY).pack(
            anchor="w", pady=(9, 3)
        )
        entry = tk.Entry(form, font=(FONT, 11), relief="solid", bd=1)
        entry.pack(fill="x", ipady=6)
        entry.insert(0, initial)
        fields[label] = entry
        return entry

    create_field("Guest Name", values["Guest Name"])
    create_field("Contact Number", values["Contact Number"])
    tk.Label(form, text="Room Number", font=(FONT, 10, "bold"), bg=WHITE, fg=NAVY).pack(
        anchor="w", pady=(9, 3)
    )
    room_rows = get_rooms()
    room_names = [row["room_name"] for row in room_rows]
    room_combo = ttk.Combobox(form, font=(FONT, 11), state="readonly", values=room_names)
    room_combo.pack(fill="x", ipady=5)
    if is_edit and existing["room_name"] in room_names:
        room_combo.set(existing["room_name"])
    elif room_names:
        room_combo.current(0)

    for label in (
        "Check-in Date (YYYY-MM-DD)", "Check-out Date (YYYY-MM-DD)",
        "Number of Guests", "Total Amount (Rs.)", "Advance Payment (Rs.)", "Additional Notes",
    ):
        create_field(label, values[label])

    balance_label = tk.Label(form, text="Remaining Balance: —", font=(FONT, 11, "bold"), fg=GREEN, bg=WHITE)
    balance_label.pack(anchor="w", pady=14)

    def update_balance(_event=None):
        try:
            total = Decimal(fields["Total Amount (Rs.)"].get() or "0")
            advance = Decimal(fields["Advance Payment (Rs.)"].get() or "0")
            balance_label.config(text=f"Remaining Balance: {money(total - advance)}", fg=GREEN)
        except (InvalidOperation, ValueError):
            balance_label.config(text="Enter valid payment amounts.", fg=RED)

    fields["Total Amount (Rs.)"].bind("<KeyRelease>", update_balance)
    fields["Advance Payment (Rs.)"].bind("<KeyRelease>", update_balance)
    update_balance()

    def save():
        guest = fields["Guest Name"].get().strip()
        phone = fields["Contact Number"].get().strip()
        room = room_combo.get().strip()
        check_in_text = fields["Check-in Date (YYYY-MM-DD)"].get().strip()
        check_out_text = fields["Check-out Date (YYYY-MM-DD)"].get().strip()
        notes = fields["Additional Notes"].get().strip()
        try:
            if not guest or not phone or not room:
                raise ValueError("Guest name, contact number and room are required.")
            check_in_date = parse_date(check_in_text, "Check-in date")
            check_out_date = parse_date(check_out_text, "Check-out date")
            if check_out_date <= check_in_date:
                raise ValueError("Check-out date must be after check-in date.")
            guests = int(fields["Number of Guests"].get().strip())
            if guests < 1:
                raise ValueError("Number of guests must be at least 1.")
            total = parse_amount(fields["Total Amount (Rs.)"].get(), "Total amount")
            advance = parse_amount(fields["Advance Payment (Rs.)"].get(), "Advance payment", allow_zero=True)
            if advance > total:
                raise ValueError("Advance payment cannot exceed the total amount.")
        except (ValueError, InvalidOperation) as error:
            messagebox.showerror("Check Booking Details", str(error), parent=window)
            return

        connection = connect_db()
        try:
            connection.execute("BEGIN IMMEDIATE")
            overlap_sql = """
                SELECT COUNT(*) FROM bookings
                WHERE room_name = ? AND check_in < ? AND check_out > ?
            """
            params = [room, check_out_text, check_in_text]
            if is_edit:
                overlap_sql += " AND id <> ?"
                params.append(existing["id"])
            conflicts = connection.execute(overlap_sql, params).fetchone()[0]
            if conflicts:
                connection.rollback()
                messagebox.showerror(
                    "Room Not Available", "This room is already booked for those dates.", parent=window
                )
                return
            booking_values = (
                guest, phone, check_in_text, check_out_text, room, guests,
                float(total), float(advance), float(total - advance), notes,
            )
            if is_edit:
                connection.execute("""
                    UPDATE bookings SET customer_name=?, phone=?, check_in=?, check_out=?,
                        room_name=?, guests=?, total_amount=?, advance_paid=?, balance=?, notes=?
                    WHERE id=?
                """, (*booking_values, existing["id"]))
            else:
                connection.execute("""
                    INSERT INTO bookings (
                        customer_name, phone, booking_date, check_in, check_out, room_name,
                        guests, total_amount, advance_paid, balance, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (guest, phone, date.today().isoformat(), check_in_text, check_out_text,
                      room, guests, float(total), float(advance), float(total - advance), notes))
            connection.commit()
        except sqlite3.Error as error:
            connection.rollback()
            messagebox.showerror("Database Error", f"Could not save the booking:\n\n{error}", parent=window)
            return
        finally:
            connection.close()

        messagebox.showinfo("Saved", "Booking saved successfully.", parent=window)
        window.destroy()
        refresh_dashboard()
        if refresh_callback:
            refresh_callback()

    tk.Button(form, text="SAVE BOOKING", command=save, font=(FONT, 11, "bold"), bg=GREEN,
              fg=WHITE, activebackground="#1B805D", activeforeground=WHITE, relief="flat",
              cursor="hand2", pady=11).pack(fill="x", pady=(8, 18))
    canvas.yview_moveto(0)


def add_booking_simple(refresh_callback=None):
    """Create one confirmed booking across one or more selected rooms."""
    window = tk.Toplevel(root)
    window.title("Add a Booking")
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    window.geometry(f"{min(1080, screen_width - 40)}x{min(900, screen_height - 100)}")
    window.minsize(min(900, screen_width - 40), min(680, screen_height - 100))
    window.configure(bg=LIGHT)
    window.transient(root)

    villa_styles = {
        "VIP A/C Villa": {"color": "#D8B34A", "pale": "#F5EBCB", "text": "VIP A/C Villa"},
        "2 ge Villa": {"color": "#B99B78", "pale": "#EDE2D5", "text": "2 ge Villa"},
        "3 ge Villa": {"color": "#71927C", "pale": "#DEE9E0", "text": "3 ge Villa"},
        "Ground Floor A/C Villa": {"color": "#9279A9", "pale": "#E9E1EF", "text": "Ground Floor A/C Villa"},
        "1st Floor A/C Villa": {"color": "#688DBA", "pale": "#DFE8F3", "text": "1st Floor A/C Villa"},
        "2nd Floor Villa": {"color": "#CC874D", "pale": "#F3E2D3", "text": "2nd Floor Villa"},
    }

    header = tk.Frame(window, bg=NAVY, padx=20, pady=12)
    header.pack(fill="x")
    tk.Label(header, text="Add a Booking", font=(FONT, 21, "bold"), bg=NAVY, fg=WHITE).grid(
        row=0, column=0, sticky="w")
    tk.Label(header, text="Select one room or several rooms, then confirm the details.",
             font=(FONT, 10), bg=NAVY, fg="#D5E4F0").grid(row=1, column=0, sticky="w", pady=(2, 0))
    legend = tk.Frame(header, bg=NAVY)
    legend.grid(row=0, column=1, rowspan=2, sticky="e", padx=(20, 0))
    for index, (villa, style_info) in enumerate(villa_styles.items()):
        row, col = divmod(index, 3)
        chip = tk.Frame(legend, bg=NAVY)
        chip.grid(row=row, column=col, sticky="w", padx=(8, 0), pady=2)
        tk.Label(chip, text="  ", bg=style_info["color"]).pack(side="left", padx=(0, 5))
        tk.Label(chip, text=style_info["text"], font=(FONT, 8, "bold"), bg=NAVY, fg=WHITE).pack(side="left")
    header.columnconfigure(0, weight=1)

    # Pack the action bar first so the scrolling content can never push it
    # below the bottom edge on shorter displays or with Windows scaling.
    buttons = tk.Frame(window, bg=LIGHT, padx=16, pady=8)
    buttons.pack(side="bottom", fill="x")
    tk.Button(buttons, text="SAVE BOOKING", command=lambda: save_booking(), font=(FONT, 13, "bold"),
              bg=GREEN, fg=WHITE, activebackground="#1B805D", relief="flat", height=2,
              cursor="hand2").pack(side="left", fill="x", expand=True, padx=(0, 8))
    tk.Button(buttons, text="CANCEL", command=window.destroy, font=(FONT, 10, "bold"),
              bg="#E8EDF2", fg=NAVY, relief="flat", height=2, width=13, cursor="hand2").pack(side="right")

    outer = tk.Frame(window, bg=LIGHT)
    outer.pack(side="top", fill="both", expand=True, padx=16, pady=(12, 4))
    canvas = tk.Canvas(outer, bg=LIGHT, highlightthickness=0)
    scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    body = tk.Frame(canvas, bg=LIGHT)
    body_window = canvas.create_window((0, 0), window=body, anchor="nw")
    body.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(body_window, width=e.width))

    def section(parent, number, title, color=BLUE):
        frame = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=10)
        tk.Label(frame, text=number, font=(FONT, 11, "bold"), bg=color, fg=WHITE,
                 width=3, pady=4).grid(row=0, column=0, sticky="nw", padx=(0, 9))
        tk.Label(frame, text=title, font=(FONT, 12, "bold"), bg=WHITE, fg=NAVY).grid(
            row=0, column=1, sticky="w", pady=(3, 6))
        frame.columnconfigure(1, weight=1)
        return frame

    guest_section = section(body, "1", "Guest details", BLUE)
    guest_section.pack(fill="x", pady=(0, 8))
    guest_area = tk.Frame(guest_section, bg=WHITE)
    guest_area.grid(row=1, column=0, columnspan=2, sticky="ew")
    for col in range(2):
        guest_area.columnconfigure(col, weight=1)
    guest_name_var, phone_var = tk.StringVar(), tk.StringVar()

    def large_entry(parent, label, variable, column, row=0):
        box = tk.Frame(parent, bg=WHITE)
        box.grid(row=row, column=column, sticky="ew", padx=(0, 10 if column == 0 else 0), pady=3)
        tk.Label(box, text=label, font=(FONT, 9, "bold"), bg=WHITE, fg=MUTED).pack(anchor="w", pady=(0, 3))
        entry = tk.Entry(box, textvariable=variable, font=(FONT, 12), relief="solid", bd=1,
                         highlightthickness=1, highlightbackground=BORDER)
        entry.pack(fill="x", ipady=6)
        return entry

    guest_entry = large_entry(guest_area, "Guest name", guest_name_var, 0)
    large_entry(guest_area, "Contact number", phone_var, 1)

    stay_section = section(body, "2", "Stay dates and guest count", GREEN)
    stay_section.pack(fill="x", pady=(0, 8))
    stay_area = tk.Frame(stay_section, bg=WHITE)
    stay_area.grid(row=1, column=0, columnspan=2, sticky="ew")
    for col in range(2):
        stay_area.columnconfigure(col, weight=1)
    checkin_var = tk.StringVar(value=date.today().isoformat())
    checkout_var = tk.StringVar(value=(date.today() + timedelta(days=1)).isoformat())
    large_entry(stay_area, "Check-in (YYYY-MM-DD)", checkin_var, 0)
    large_entry(stay_area, "Check-out (YYYY-MM-DD)", checkout_var, 1)
    guest_count = tk.IntVar(value=1)
    guest_control = tk.Frame(stay_area, bg=WHITE)
    guest_control.grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))
    tk.Label(guest_control, text="Number of guests:", font=(FONT, 10, "bold"), bg=WHITE, fg=NAVY).pack(side="left")
    tk.Button(guest_control, text="−", command=lambda: guest_count.set(max(1, guest_count.get()-1)),
              font=(FONT, 14, "bold"), bg="#EAF0F6", fg=NAVY, relief="flat", width=3).pack(side="left", padx=(10, 3))
    tk.Label(guest_control, textvariable=guest_count, font=(FONT, 13, "bold"), bg=WHITE, fg=NAVY, width=3).pack(side="left")
    tk.Button(guest_control, text="+", command=lambda: guest_count.set(min(20, guest_count.get()+1)),
              font=(FONT, 14, "bold"), bg=GREEN, fg=WHITE, relief="flat", width=3).pack(side="left", padx=3)

    room_section = section(body, "3", "Choose rooms (tap more than one to book them together)", "#C58B18")
    room_section.pack(fill="x", pady=(0, 8))
    room_area = tk.Frame(room_section, bg=WHITE)
    room_area.grid(row=1, column=0, columnspan=2, sticky="ew")
    room_area.columnconfigure(0, weight=1)
    room_status = tk.Label(room_area, text="Choose stay dates, then press CHECK ROOMS.",
                           font=(FONT, 10, "bold"), bg=WHITE, fg=MUTED, anchor="w")
    room_status.pack(fill="x", pady=(0, 5))
    status_legend = tk.Frame(room_area, bg=WHITE)
    status_legend.pack(fill="x", pady=(0, 4))
    tk.Label(status_legend, text="Room status:", font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).pack(side="left")
    tk.Label(status_legend, text=" AVAILABLE ", font=(FONT, 8, "bold"), bg="#2F9E64", fg=WHITE,
             padx=4, pady=2).pack(side="left", padx=(7, 4))
    tk.Label(status_legend, text=" BOOKED ", font=(FONT, 8, "bold"), bg="#D9534F", fg=WHITE,
             padx=4, pady=2).pack(side="left")
    room_rows = get_rooms()
    selected_rooms = set()
    room_buttons = {}
    room_available = set()
    group_frames = {}
    dates_checked = {"value": False, "range": None}

    def redraw_rooms():
        for room in room_rows:
            name, villa = room["room_name"], room["room_type"]
            style_info = villa_styles.get(villa, next(iter(villa_styles.values())))
            button = room_buttons[name]
            if not dates_checked["value"]:
                button.configure(text=f"{name}\nCHECK DATES", bg=style_info["pale"], fg="#263238", state="disabled")
            elif name not in room_available:
                button.configure(text=f"{name}\nBOOKED", bg="#D9534F", fg=WHITE, state="disabled",
                                 disabledforeground=WHITE, relief="flat")
            else:
                chosen = name in selected_rooms
                button.configure(text=f"{name}\n{'SELECTED' if chosen else 'AVAILABLE'}",
                                 bg="#238B58" if chosen else "#2F9E64", fg=WHITE, state="normal",
                                 relief="sunken" if chosen else "raised", activebackground="#238B58")

    def toggle_room(name):
        if name in selected_rooms:
            selected_rooms.remove(name)
        else:
            selected_rooms.add(name)
        redraw_rooms()
        room_status.configure(text=f"{len(selected_rooms)} room(s) selected.", fg=BLUE)

    def toggle_villa(villa):
        names = {row["room_name"] for row in room_rows
                 if row["room_type"] == villa and row["room_name"] in room_available}
        if names and names.issubset(selected_rooms):
            selected_rooms.difference_update(names)
        else:
            selected_rooms.update(names)
        redraw_rooms()
        room_status.configure(text=f"{len(selected_rooms)} room(s) selected.", fg=BLUE)

    for villa, style_info in villa_styles.items():
        villa_rooms = [r for r in room_rows if r["room_type"] == villa]
        if not villa_rooms:
            continue
        group = tk.Frame(room_area, bg="#FAFBFC", highlightbackground=style_info["color"], highlightthickness=2, padx=8, pady=6)
        group.pack(fill="x", pady=4)
        group_frames[villa] = group
        group_header = tk.Frame(group, bg="#FAFBFC")
        group_header.pack(fill="x", pady=(0, 3))
        tk.Label(group_header, text=style_info["text"] + f"  ·  {len(villa_rooms)} rooms",
                 font=(FONT, 10, "bold"), fg=style_info["color"], bg="#FAFBFC").pack(side="left")
        tk.Button(group_header, text="SELECT ALL AVAILABLE", command=lambda v=villa: toggle_villa(v),
                  font=(FONT, 8, "bold"), bg=style_info["pale"], fg=NAVY, relief="flat",
                  cursor="hand2").pack(side="right")
        tiles = tk.Frame(group, bg="#FAFBFC")
        tiles.pack(fill="x")
        for col in range(4):
            tiles.columnconfigure(col, weight=1, uniform=f"{villa}-rooms")
        for index, room in enumerate(villa_rooms):
            name = room["room_name"]
            button = tk.Button(tiles, text=f"{name}\nCHECK DATES", command=lambda n=name: toggle_room(n),
                               font=(FONT, 10, "bold"), bg=style_info["pale"], fg="#263238",
                               relief="raised", bd=1, height=3, cursor="arrow", state="disabled",
                               disabledforeground="#263238")
            button.grid(row=index // 4, column=index % 4, sticky="ew", padx=3, pady=3)
            room_buttons[name] = button

    def show_available_rooms():
        try:
            start = parse_date(checkin_var.get(), "Check-in date")
            end = parse_date(checkout_var.get(), "Check-out date")
            if end <= start:
                raise ValueError("Check-out must be after check-in.")
            with connect_db() as connection:
                busy_rows = connection.execute("""
                    SELECT DISTINCT room_name FROM bookings WHERE check_in < ? AND check_out > ?
                """, (end.isoformat(), start.isoformat())).fetchall()
            busy = {row[0] for row in busy_rows}
            room_available.clear()
            room_available.update(r["room_name"] for r in room_rows if r["room_name"] not in busy)
            selected_rooms.clear()
            dates_checked["value"] = True
            dates_checked["range"] = (start.isoformat(), end.isoformat())
            redraw_rooms()
            room_status.configure(text=f"{len(room_available)} available. Select any rooms, including all rooms in a villa.",
                                   fg=GREEN if room_available else RED)
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Check the stay dates", str(error), parent=window)

    tk.Button(room_area, text="CHECK ROOMS", command=show_available_rooms, font=(FONT, 11, "bold"),
              bg="#C58B18", fg=WHITE, activebackground="#A9730E", relief="flat", pady=8,
              cursor="hand2").pack(fill="x", pady=(2, 7))

    ac_section = section(body, "4", "Room setup", "#D66B58")
    ac_section.pack(fill="x", pady=(0, 8))
    ac_area = tk.Frame(ac_section, bg=WHITE)
    ac_area.grid(row=1, column=0, columnspan=2, sticky="ew")
    tk.Label(ac_area, text="Choose A/C or Non A/C for this booking:", font=(FONT, 10, "bold"),
             bg=WHITE, fg=NAVY).pack(side="left", padx=(0, 12))
    ac_var = tk.StringVar(value="A/C")
    for label in ("A/C", "Non A/C"):
        tk.Radiobutton(ac_area, text=label, value=label, variable=ac_var, font=(FONT, 10, "bold"),
                       bg=WHITE, fg=NAVY, activebackground=WHITE, selectcolor="#EAF0F6").pack(side="left", padx=6)

    supplies_section = section(body, "5", "Optional cooking supplies", "#8B6A3E")
    supplies_section.pack(fill="x", pady=(0, 8))
    supplies_area = tk.Frame(supplies_section, bg=WHITE)
    supplies_area.grid(row=1, column=0, columnspan=2, sticky="ew")
    supplies_enabled = {"value": False}
    cooking_fee_var = tk.StringVar(value="0")
    supplies_details = tk.Frame(supplies_area, bg="#F5F0E8", padx=10, pady=8)
    supplies_button = tk.Button(supplies_area, text="ADD COOKING SUPPLIES", font=(FONT, 10, "bold"),
                                 bg="#B99B78", fg=WHITE, activebackground="#9D805F", relief="flat",
                                 padx=14, pady=8, cursor="hand2")
    supplies_button.pack(anchor="w")
    tk.Label(supplies_details, text="Provided: gas and cooking equipment", font=(FONT, 10, "bold"),
             bg="#F5F0E8", fg=NAVY).pack(anchor="w", pady=(0, 5))
    large_entry(supplies_details, "Extra cooking-supplies charge (Rs.)", cooking_fee_var, 0)

    def toggle_cooking_supplies():
        supplies_enabled["value"] = not supplies_enabled["value"]
        if supplies_enabled["value"]:
            supplies_details.pack(fill="x", pady=(7, 0))
            supplies_button.configure(text="REMOVE COOKING SUPPLIES", bg="#8B6A3E")
        else:
            supplies_details.pack_forget()
            supplies_button.configure(text="ADD COOKING SUPPLIES", bg="#B99B78")
        update_balance()

    supplies_button.configure(command=toggle_cooking_supplies)

    payment_section = section(body, "6", "Payment (amounts are for the whole booking)", "#D66B58")
    payment_section.pack(fill="x", pady=(0, 8))
    payment_area = tk.Frame(payment_section, bg=WHITE)
    payment_area.grid(row=1, column=0, columnspan=2, sticky="ew")
    for col in range(2):
        payment_area.columnconfigure(col, weight=1)
    total_var, advance_var = tk.StringVar(), tk.StringVar(value="0")
    large_entry(payment_area, "Room charges (Rs.)", total_var, 0)
    large_entry(payment_area, "Advance paid (Rs.)", advance_var, 1)
    balance_card = tk.Label(payment_area, text="Total: Rs. 0.00  |  Balance: Rs. 0.00", font=(FONT, 11, "bold"),
                            bg="#FFF4D6", fg="#8B6410", padx=10, pady=7, anchor="w")
    balance_card.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def update_balance(*_args):
        try:
            room_charges = Decimal(total_var.get() or "0")
            supplies_fee = Decimal(cooking_fee_var.get() or "0") if supplies_enabled["value"] else Decimal("0")
            advance = Decimal(advance_var.get() or "0")
            grand_total = room_charges + supplies_fee
            balance = grand_total - advance
            balance_card.configure(text=f"Total: {money(grand_total)}  |  Balance: {money(balance)}",
                                   fg=GREEN if balance >= 0 else RED)
        except (InvalidOperation, ValueError):
            balance_card.configure(text="Enter valid payment amounts.", fg=RED)
    total_var.trace_add("write", update_balance)
    advance_var.trace_add("write", update_balance)
    cooking_fee_var.trace_add("write", update_balance)

    notes_section = section(body, "7", "Notes (optional)", MUTED)
    notes_section.pack(fill="x", pady=(0, 8))
    notes_var = tk.StringVar()
    tk.Entry(notes_section, textvariable=notes_var, font=(FONT, 11), relief="solid", bd=1).grid(
        row=1, column=0, columnspan=2, sticky="ew", pady=(3, 0), ipady=5)

    def save_booking():
        guest, phone = guest_name_var.get().strip(), phone_var.get().strip()
        try:
            if not guest or not phone:
                raise ValueError("Enter the guest name and contact number.")
            if not selected_rooms:
                raise ValueError("Check the dates and select one or more available rooms.")
            checkin = parse_date(checkin_var.get(), "Check-in date")
            checkout = parse_date(checkout_var.get(), "Check-out date")
            if checkout <= checkin:
                raise ValueError("Check-out must be after check-in.")
            if not dates_checked["value"]:
                raise ValueError("Press CHECK ROOMS before selecting rooms.")
            if dates_checked["range"] != (checkin.isoformat(), checkout.isoformat()):
                raise ValueError("The stay dates changed. Press CHECK ROOMS again and reselect rooms.")
            room_charges = parse_amount(total_var.get(), "Room charges")
            supplies_fee = (parse_amount(cooking_fee_var.get() or "0", "Cooking-supplies charge", allow_zero=True)
                            if supplies_enabled["value"] else Decimal("0.00"))
            total = room_charges + supplies_fee
            advance = parse_amount(advance_var.get() or "0", "Advance paid", allow_zero=True)
            if advance > total:
                raise ValueError("Advance paid cannot be more than the total amount.")
        except (ValueError, InvalidOperation) as error:
            messagebox.showerror("Please check the booking", str(error), parent=window)
            return

        chosen = sorted(selected_rooms)
        share_total = (total / len(chosen)).quantize(Decimal("0.01"))
        share_supplies = (supplies_fee / len(chosen)).quantize(Decimal("0.01"))
        share_advance = (advance / len(chosen)).quantize(Decimal("0.01"))
        summary = (f"Guest: {guest}\nRooms ({len(chosen)}): {', '.join(chosen)}\n"
                   f"Stay: {checkin:%d %b %Y} to {checkout:%d %b %Y}\n"
                   f"Room setup: {ac_var.get()}\n"
                   f"Cooking supplies: {'Yes — gas and cooking equipment' if supplies_enabled['value'] else 'No'}\n"
                   f"Cooking-supplies charge: {money(supplies_fee)}\n"
                   f"Total booking amount: {money(total)}\n\nSave this booking?")
        if not messagebox.askyesno("Confirm booking", summary, parent=window):
            return

        connection = connect_db()
        try:
            connection.execute("BEGIN IMMEDIATE")
            for room_name in chosen:
                conflict = connection.execute("""
                    SELECT COUNT(*) FROM bookings WHERE room_name = ? AND check_in < ? AND check_out > ?
                """, (room_name, checkout.isoformat(), checkin.isoformat())).fetchone()[0]
                if conflict:
                    connection.rollback()
                    selected_rooms.clear()
                    messagebox.showerror("Room no longer available",
                                         f"{room_name} was booked while this form was open. Check rooms again.", parent=window)
                    return
            for index, room_name in enumerate(chosen):
                room_total = total - share_total * (len(chosen)-1) if index == len(chosen)-1 else share_total
                room_supplies = supplies_fee - share_supplies * (len(chosen)-1) if index == len(chosen)-1 else share_supplies
                room_advance = advance - share_advance * (len(chosen)-1) if index == len(chosen)-1 else share_advance
                connection.execute("""
                    INSERT INTO bookings (customer_name, phone, booking_date, check_in, check_out, room_name,
                        guests, total_amount, advance_paid, balance, notes, ac_option, extra_charges, extras)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (guest, phone, date.today().isoformat(), checkin.isoformat(), checkout.isoformat(),
                      room_name, guest_count.get(), float(room_total), float(room_advance),
                      float(room_total-room_advance), notes_var.get().strip(), ac_var.get(),
                      float(room_supplies), "Gas and cooking equipment" if supplies_enabled["value"] else ""))
            connection.commit()
        except sqlite3.Error as error:
            connection.rollback()
            messagebox.showerror("Could not save booking", f"No rooms were saved.\n\n{error}", parent=window)
            return
        finally:
            connection.close()

        messagebox.showinfo("Booking saved", f"Saved {len(chosen)} room(s) for {guest}.\n{', '.join(chosen)}", parent=window)
        window.destroy()
        refresh_dashboard()
        if refresh_callback:
            refresh_callback()

    guest_entry.focus_set()


def open_all_bookings():
    window = tk.Toplevel(root)
    window.title("All Bookings")
    window.geometry("1120x650")
    window.minsize(800, 480)
    window.configure(bg=LIGHT)
    window.transient(root)
    add_heading(window, "All Bookings", "Search, review, edit or remove a booking.")

    toolbar = tk.Frame(window, bg=LIGHT)
    toolbar.pack(fill="x", padx=20)
    tk.Label(toolbar, text="Search", font=(FONT, 10, "bold"), bg=LIGHT, fg=NAVY).pack(side="left")
    search_var = tk.StringVar()
    search_entry = tk.Entry(toolbar, textvariable=search_var, font=(FONT, 10), width=36)
    search_entry.pack(side="left", padx=8, ipady=4)
    tree = make_tree(
        window,
        ("id", "guest", "phone", "room", "checkin", "checkout", "guests", "extras", "total", "advance", "balance"),
        ("ID", "Guest", "Contact", "Room", "Check-in", "Check-out", "Guests", "Extra services", "Total", "Advance", "Balance"),
        (55, 160, 130, 80, 105, 105, 65, 190, 110, 110, 110),
    )

    def populate(*_args):
        query = search_var.get().strip().casefold()
        for item in tree.get_children():
            tree.delete(item)
        try:
            with connect_db() as connection:
                rows = connection.execute("SELECT * FROM bookings ORDER BY check_in DESC, id DESC").fetchall()
            for row in rows:
                searchable = " ".join(str(row[key] or "") for key in (
                    "id", "customer_name", "phone", "room_name", "check_in", "check_out", "notes", "extras"
                )).casefold()
                if query and query not in searchable:
                    continue
                tree.insert("", "end", iid=str(row["id"]), values=(
                    row["id"], row["customer_name"], row["phone"], row["room_name"],
                    row["check_in"], row["check_out"], row["guests"],
                    (f"{row['extras']} ({money(row['extra_charges'])})" if row["extras"] else "—"),
                    money(row["total_amount"]),
                    money(row["advance_paid"]), money(row["balance"]),
                ))
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", f"Could not load bookings:\n\n{error}", parent=window)

    def selected_booking():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select a Booking", "Select a booking first.", parent=window)
            return None
        with connect_db() as connection:
            return connection.execute("SELECT * FROM bookings WHERE id=?", (int(selected[0]),)).fetchone()

    def edit_selected():
        row = selected_booking()
        if row:
            add_booking(row, populate)

    def delete_selected():
        row = selected_booking()
        if not row:
            return
        if not messagebox.askyesno(
            "Remove Booking", f"Remove the booking for {row['customer_name']} in {row['room_name']}?",
            parent=window,
        ):
            return
        try:
            with connect_db() as connection:
                connection.execute("DELETE FROM bookings WHERE id=?", (row["id"],))
            populate()
            refresh_dashboard()
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", f"Could not remove the booking:\n\n{error}", parent=window)

    search_var.trace_add("write", populate)
    buttons = tk.Frame(window, bg=LIGHT)
    buttons.pack(fill="x", padx=20, pady=(0, 12))
    tk.Button(buttons, text="Add Booking", command=lambda: add_booking(refresh_callback=populate),
              bg=GREEN, fg=WHITE, relief="flat", padx=14, pady=7, cursor="hand2").pack(side="left", padx=(0, 8))
    tk.Button(buttons, text="Edit Selected", command=edit_selected, bg=BLUE, fg=WHITE,
              relief="flat", padx=14, pady=7, cursor="hand2").pack(side="left", padx=4)
    tk.Button(buttons, text="Delete Selected", command=delete_selected, bg=RED, fg=WHITE,
              relief="flat", padx=14, pady=7, cursor="hand2").pack(side="left", padx=4)
    tree.bind("<Double-1>", lambda _event: edit_selected())
    populate()


def open_room_availability():
    window = tk.Toplevel(root)
    window.title("Room Availability")
    window.geometry("850x580")
    window.minsize(720, 460)
    window.configure(bg=LIGHT)
    window.transient(root)
    add_heading(window, "Room Availability", "Check every room for a selected stay. Check-out day is available for a new guest.")
    controls = tk.Frame(window, bg=WHITE, padx=16, pady=14,
                        highlightbackground=BORDER, highlightthickness=1)
    controls.pack(fill="x", padx=20, pady=(0, 6))
    checkin_var = tk.StringVar(value=date.today().isoformat())
    checkout_var = tk.StringVar(value=(date.today() + timedelta(days=1)).isoformat())
    for label, variable in (("Check-in (YYYY-MM-DD)", checkin_var), ("Check-out (YYYY-MM-DD)", checkout_var)):
        tk.Label(controls, text=label, font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).pack(side="left", padx=(0, 6))
        tk.Entry(controls, textvariable=variable, width=14).pack(side="left", padx=(0, 14), ipady=4)
    tree = make_tree(window, ("room", "type", "status"), ("Room", "Room Type", "Availability"), (160, 320, 180), height=10)

    def search():
        try:
            start = parse_date(checkin_var.get(), "Check-in date")
            end = parse_date(checkout_var.get(), "Check-out date")
            if end <= start:
                raise ValueError("Check-out date must be after check-in date.")
            with connect_db() as connection:
                busy_rows = connection.execute("""
                    SELECT DISTINCT room_name FROM bookings
                    WHERE check_in < ? AND check_out > ?
                """, (end.isoformat(), start.isoformat())).fetchall()
                busy = {row[0] for row in busy_rows}
                rooms = connection.execute("SELECT room_name, room_type FROM rooms ORDER BY id").fetchall()
            for item in tree.get_children():
                tree.delete(item)
            for room in rooms:
                available = room["room_name"] not in busy
                tree.insert("", "end", values=(room["room_name"], room["room_type"],
                                                 "Available" if available else "Booked"),
                            tags=("available" if available else "busy",))
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Could Not Check Availability", str(error), parent=window)

    tk.Button(controls, text="Check", command=search, bg=BLUE, fg=WHITE, relief="flat",
              padx=16, pady=5, cursor="hand2").pack(side="left")
    search()


def open_expenses():
    window = tk.Toplevel(root)
    window.title("Expenses")
    window.geometry("900x640")
    window.minsize(720, 500)
    window.configure(bg=LIGHT)
    window.transient(root)
    add_heading(window, "Expenses", "Record operating costs and review saved expenses.")

    form = tk.Frame(window, bg=WHITE, padx=16, pady=14, highlightbackground=BORDER, highlightthickness=1)
    form.pack(fill="x", padx=20, pady=(0, 8))
    date_var = tk.StringVar(value=date.today().isoformat())
    description_var = tk.StringVar()
    amount_var = tk.StringVar()
    tk.Label(form, text="Date (YYYY-MM-DD)", font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).grid(row=0, column=0, sticky="w")
    tk.Label(form, text="Description", font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).grid(row=0, column=1, sticky="w", padx=10)
    tk.Label(form, text="Amount (Rs.)", font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).grid(row=0, column=2, sticky="w", padx=10)
    tk.Entry(form, textvariable=date_var, width=16).grid(row=1, column=0, sticky="ew", pady=(4, 0))
    tk.Entry(form, textvariable=description_var).grid(row=1, column=1, sticky="ew", padx=10, pady=(4, 0))
    tk.Entry(form, textvariable=amount_var, width=15).grid(row=1, column=2, sticky="ew", padx=10, pady=(4, 0))
    form.columnconfigure(1, weight=1)
    tree = make_tree(window, ("id", "date", "description", "amount"),
                     ("ID", "Date", "Description", "Amount"), (60, 150, 470, 160), height=10)
    total_label = tk.Label(window, text="Total shown: Rs. 0.00", font=(FONT, 11, "bold"), bg=LIGHT, fg=NAVY)
    total_label.pack(anchor="e", padx=22, pady=(0, 5))

    def populate():
        for item in tree.get_children():
            tree.delete(item)
        try:
            with connect_db() as connection:
                rows = connection.execute("SELECT * FROM expenses ORDER BY expense_date DESC, id DESC").fetchall()
            for row in rows:
                tree.insert("", "end", iid=str(row["id"]), values=(row["id"], row["expense_date"],
                            row["description"], money(row["amount"])))
            total_label.config(text=f"Total shown: {money(sum(float(row['amount']) for row in rows))}")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", f"Could not load expenses:\n\n{error}", parent=window)

    def save_expense():
        description = description_var.get().strip()
        try:
            expense_date = parse_date(date_var.get(), "Expense date")
            amount = parse_amount(amount_var.get(), "Amount")
            if not description:
                raise ValueError("Description is required.")
            with connect_db() as connection:
                connection.execute(
                    "INSERT INTO expenses (expense_date, description, amount) VALUES (?, ?, ?)",
                    (expense_date.isoformat(), description, float(amount)),
                )
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Could Not Save Expense", str(error), parent=window)
            return
        description_var.set("")
        amount_var.set("")
        populate()

    def delete_expense():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select an Expense", "Select an expense first.", parent=window)
            return
        row = tree.item(selected[0], "values")
        if not messagebox.askyesno("Remove Expense", f"Remove '{row[2]}' dated {row[1]}?", parent=window):
            return
        try:
            with connect_db() as connection:
                connection.execute("DELETE FROM expenses WHERE id=?", (int(selected[0]),))
            populate()
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", f"Could not remove the expense:\n\n{error}", parent=window)

    buttons = tk.Frame(form, bg=WHITE)
    buttons.grid(row=1, column=3, padx=(8, 0), sticky="e")
    tk.Button(buttons, text="Save Expense", command=save_expense, bg=GREEN, fg=WHITE,
              relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left", padx=(0, 6))
    tk.Button(buttons, text="Delete Selected", command=delete_expense, bg=RED, fg=WHITE,
              relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left")
    populate()


def open_reports(period):
    is_monthly = period == "month"
    title = "Monthly Reports" if is_monthly else "Yearly Reports"
    window = tk.Toplevel(root)
    window.title(title)
    window.geometry("1080x720")
    window.minsize(800, 560)
    window.configure(bg=LIGHT)
    window.transient(root)
    add_heading(window, title, "Booking income is grouped by check-in date; expenses are grouped by expense date.")

    filters = tk.Frame(window, bg=WHITE, padx=14, pady=12, highlightbackground=BORDER, highlightthickness=1)
    filters.pack(fill="x", padx=20, pady=(0, 12))
    current_year = date.today().year
    years = [str(year) for year in range(current_year - 10, current_year + 2)]
    tk.Label(filters, text="Year", font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).pack(side="left", padx=(0, 6))
    year_combo = ttk.Combobox(filters, state="readonly", width=8, values=years)
    year_combo.set(str(current_year))
    year_combo.pack(side="left", padx=(0, 14))
    month_combo = None
    if is_monthly:
        tk.Label(filters, text="Month", font=(FONT, 9, "bold"), bg=WHITE, fg=NAVY).pack(side="left", padx=(0, 6))
        month_combo = ttk.Combobox(filters, state="readonly", width=14,
                                   values=[f"{number:02d} - {datetime(2000, number, 1):%B}" for number in range(1, 13)])
        month_combo.set(f"{date.today().month:02d} - {date.today():%B}")
        month_combo.pack(side="left", padx=(0, 14))

    summary = tk.Frame(window, bg=LIGHT)
    summary.pack(fill="x", padx=14, pady=(0, 8))
    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=20, pady=(0, 18))
    booking_tab = tk.Frame(notebook, bg=LIGHT)
    expense_tab = tk.Frame(notebook, bg=LIGHT)
    notebook.add(booking_tab, text="Bookings")
    notebook.add(expense_tab, text="Expenses")
    booking_tree = make_tree(booking_tab,
        ("id", "guest", "room", "checkin", "checkout", "extra", "total", "advance", "balance"),
        ("ID", "Guest", "Room", "Check-in", "Check-out", "Extra Charges", "Total Income", "Advance", "Balance"),
        (50, 140, 75, 100, 100, 115, 115, 100, 100), height=12)
    expense_tree = make_tree(expense_tab, ("date", "description", "amount"),
        ("Date", "Description", "Amount"), (160, 500, 160), height=12)

    def refresh():
        year = year_combo.get()
        if not year:
            return
        if is_monthly:
            month = month_combo.get()[:2]
            key = f"{year}-{month}"
            booking_condition = "substr(check_in, 1, 7) = ?"
            expense_condition = "substr(expense_date, 1, 7) = ?"
            params = (key,)
        else:
            key = year
            booking_condition = "substr(check_in, 1, 4) = ?"
            expense_condition = "substr(expense_date, 1, 4) = ?"
            params = (key,)
        try:
            with connect_db() as connection:
                bookings = connection.execute(
                    f"SELECT * FROM bookings WHERE {booking_condition} ORDER BY check_in, id", params
                ).fetchall()
                expenses = connection.execute(
                    f"SELECT * FROM expenses WHERE {expense_condition} ORDER BY expense_date, id", params
                ).fetchall()
            room_income = sum(
                float(row["total_amount"]) - float(row["extra_charges"] or 0)
                for row in bookings
            )
            extra_charges = sum(float(row["extra_charges"] or 0) for row in bookings)
            booking_income = room_income + extra_charges
            collected = sum(float(row["advance_paid"]) for row in bookings)
            outstanding = sum(float(row["balance"]) for row in bookings)
            expense_total = sum(float(row["amount"]) for row in expenses)
            for child in summary.winfo_children():
                child.destroy()
            report_values = (
                ("Room Income", money(room_income), BLUE),
                ("Extra Charges", money(extra_charges), "#8B6A3E"),
                ("Total Income", money(booking_income), NAVY),
                ("Advance Collected", money(collected), GREEN),
                ("Outstanding", money(outstanding), NAVY),
                ("Expenses", money(expense_total), RED),
                ("Total Profit", money(booking_income - expense_total), GREEN if booking_income >= expense_total else RED),
            )
            for heading, value, color in report_values:
                card = tk.Frame(summary, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, padx=12, pady=9)
                card.pack(side="left", fill="both", expand=True, padx=5)
                tk.Label(card, text=heading, font=(FONT, 9), bg=WHITE, fg=MUTED).pack(anchor="w")
                tk.Label(card, text=value, font=(FONT, 12, "bold"), bg=WHITE, fg=color).pack(anchor="w", pady=(4, 0))
            for tree in (booking_tree, expense_tree):
                for item in tree.get_children():
                    tree.delete(item)
            for row in bookings:
                booking_tree.insert("", "end", values=(row["id"], row["customer_name"], row["room_name"],
                    row["check_in"], row["check_out"], money(row["extra_charges"]), money(row["total_amount"]),
                    money(row["advance_paid"]), money(row["balance"])))
            for row in expenses:
                expense_tree.insert("", "end", values=(row["expense_date"], row["description"], money(row["amount"])))
        except sqlite3.Error as error:
            messagebox.showerror("Report Error", f"Could not create the report:\n\n{error}", parent=window)

    tk.Button(filters, text="Refresh Report", command=refresh, bg=BLUE, fg=WHITE,
              relief="flat", padx=14, pady=6, cursor="hand2").pack(side="left")
    refresh()


create_menu_button(menu, "Add Booking", add_booking, 0, 0, GREEN)
create_menu_button(menu, "All Bookings", open_all_bookings, 0, 1, BLUE)
create_menu_button(menu, "Room Availability", open_room_availability, 0, 2, BLUE)
create_menu_button(menu, "Expenses", open_expenses, 1, 0, RED)
create_menu_button(menu, "Monthly Reports", lambda: open_reports("month"), 1, 1, NAVY)
create_menu_button(menu, "Yearly Reports", lambda: open_reports("year"), 1, 2, NAVY)

footer = tk.Label(root, text="Wellampitiya Rest | Kataragama, Sri Lanka", font=(FONT, 9),
                  bg=LIGHT, fg=MUTED, pady=10)
footer.pack(side="bottom", fill="x")

refresh_dashboard()
root.mainloop()
