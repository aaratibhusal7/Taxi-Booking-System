
import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from database import connect_db


class AdminPage:

    def __init__(self, root, user, logout_callback):
        self.root = root
        self.user = user
        self.logout_callback = logout_callback

        self.customers = []
        self.drivers = []
        self.bookings = []

        self.create_dashboard()

    # ---------------- DATABASE FUNCTIONS ----------------

    def fetch_data(self, query, values=()):
        db = None
        cursor = None

        try:
            db = connect_db()

            if db is None or not db.is_connected():
                messagebox.showerror(
                    "Database Error",
                    "Could not connect to MySQL."
                )
                return []

            cursor = db.cursor(dictionary=True)
            cursor.execute(query, values)

            return cursor.fetchall()

        except Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load information:\n{error}"
            )
            return []

        finally:
            if cursor:
                cursor.close()
            if db and db.is_connected():
                db.close()

    def load_customers(self):
        query = """
            SELECT user_id AS id, name, email
            FROM users
            WHERE role = 'Customer'
            ORDER BY user_id DESC
        """
        self.customers = self.fetch_data(query)
        return self.customers

    def load_drivers(self):
        query = """
            SELECT
                u.user_id AS id,
                u.name,
                u.email,
                CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM bookings b
                        WHERE b.driver_id = u.user_id
                        AND b.status = 'Accepted'
                    )
                    THEN 'On Trip'
                    ELSE 'Available'
                END AS status
            FROM users u
            WHERE u.role = 'Driver'
            ORDER BY u.user_id DESC
        """
        self.drivers = self.fetch_data(query)
        return self.drivers

    def load_bookings(self):
        query = """
            SELECT
                b.booking_id AS id,
                u.name AS customer,
                b.pickup_location AS pickup,
                b.dropoff_location AS destination,
                b.vehicle_type AS vehicle,
                b.fare,
                b.status,
                b.booking_date,
                b.distance_km AS distance,
                b.driver_id
            FROM bookings b
            JOIN users u ON b.customer_id = u.user_id
            ORDER BY b.booking_id DESC
        """
        self.bookings = self.fetch_data(query)
        return self.bookings

    # ---------------- MAIN LAYOUT ----------------

    def create_dashboard(self):
        self.root.configure(bg="#FFF8EC")

        self.sidebar = tk.Frame(
            self.root,
            bg="#E63946",
            width=270
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="GoWheels",
            font=("Arial", 24, "bold"),
            bg="#E63946",
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            self.sidebar,
            text="Admin Panel",
            font=("Arial", 12),
            bg="#E63946",
            fg="white"
        ).pack(pady=(0, 35))

        self.add_menu_button("Dashboard", self.show_dashboard)
        self.add_menu_button("Manage Customers", self.show_customers)
        self.add_menu_button("Manage Drivers", self.show_drivers)
        self.add_menu_button("Manage Bookings", self.show_bookings)
        self.add_menu_button("Payments", self.show_payments)

        tk.Button(
            self.sidebar,
            text="Logout",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#E63946",
            relief="flat",
            cursor="hand2",
            command=self.logout_callback
        ).pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=25,
            ipady=8
        )

        self.main_area = tk.Frame(
            self.root,
            bg="#FFF8EC"
        )
        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_dashboard()

    # ---------------- SIDEBAR ----------------

    def add_menu_button(self, text, command):
        tk.Button(
            self.sidebar,
            text=text,
            font=("Arial", 12),
            bg="#E63946",
            fg="white",
            activebackground="#C92F3A",
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=25,
            cursor="hand2",
            command=command
        ).pack(fill="x", pady=5, ipady=10)

    # ---------------- COMMON FUNCTIONS ----------------

    def clear_main(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    def add_header(self, title):
        header = tk.Frame(
            self.main_area,
            bg="white",
            height=75
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=title,
            font=("Arial", 21, "bold"),
            bg="white",
            fg="#333333"
        ).pack(side="left", padx=30, pady=20)

        tk.Label(
            header,
            text=f"Admin: {self.user.get('email', 'Admin')}",
            font=("Arial", 10),
            bg="white",
            fg="#666666"
        ).pack(side="right", padx=20)

    # ---------------- DASHBOARD ----------------

    def show_dashboard(self):
        self.clear_main()
        self.add_header("Admin Dashboard")

        self.load_customers()
        self.load_drivers()
        self.load_bookings()

        tk.Label(
            self.main_area,
            text="Welcome, Admin!",
            font=("Arial", 24, "bold"),
            bg="#FFF8EC",
            fg="#E63946"
        ).pack(anchor="w", padx=30, pady=(30, 5))

        tk.Label(
            self.main_area,
            text="Manage your GoWheels taxi booking system.",
            font=("Arial", 12),
            bg="#FFF8EC",
            fg="#666666"
        ).pack(anchor="w", padx=30, pady=(0, 25))

        total_customers = len(self.customers)
        total_drivers = len(self.drivers)
        total_bookings = len(self.bookings)

        total_revenue = sum(
            float(b["fare"]) for b in self.bookings
            if b["status"] == "Completed"
        )

        cards = tk.Frame(self.main_area, bg="#FFF8EC")
        cards.pack(anchor="w", padx=15)

        self.create_stat_card(
            cards, "Total Customers", total_customers, "#E63946"
        )
        self.create_stat_card(
            cards, "Total Drivers", total_drivers, "#F4A261"
        )
        self.create_stat_card(
            cards, "Total Bookings", total_bookings, "#2A9D8F"
        )
        self.create_stat_card(
            cards, "Revenue", f"Rs. {total_revenue:.2f}", "#457B9D"
        )

        tk.Label(
            self.main_area,
            text="Quick Overview",
            font=("Arial", 17, "bold"),
            bg="#FFF8EC",
            fg="#333333"
        ).pack(anchor="w", padx=30, pady=(35, 15))

        tk.Label(
            self.main_area,
            text="Use the sidebar to manage customers, drivers, bookings and payments.",
            font=("Arial", 12),
            bg="white",
            fg="#555555",
            padx=20,
            pady=20
        ).pack(fill="x", padx=30)

    def create_stat_card(self, parent, title, number, color):
        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#EEEEEE",
            highlightthickness=1,
            width=180,
            height=120
        )
        card.pack(side="left", padx=8, pady=10)
        card.pack_propagate(False)

        tk.Label(
            card,
            text=title,
            font=("Arial", 10),
            bg="white",
            fg="#666666"
        ).pack(pady=(20, 5))

        tk.Label(
            card,
            text=str(number),
            font=("Arial", 20, "bold"),
            bg="white",
            fg=color
        ).pack()

    # ---------------- TABLE FUNCTION ----------------

    def create_table(self, columns, rows):
        frame = tk.Frame(self.main_area, bg="white")
        frame.pack(fill="both", expand=True, padx=30, pady=10)

        table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=15
        )

        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=130, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for row in rows:
            table.insert("", "end", values=row)

        return table

    # ---------------- CUSTOMERS ----------------

    def show_customers(self):
        self.clear_main()
        self.add_header("Manage Customers")

        tk.Label(
            self.main_area,
            text="Customer Information",
            font=("Arial", 18, "bold"),
            bg="#FFF8EC",
            fg="#E63946"
        ).pack(anchor="w", padx=30, pady=20)

        customers = self.load_customers()

        columns = ("ID", "Name", "Email")

        rows = [
            (c["id"], c["name"], c["email"])
            for c in customers
        ]

        self.create_table(columns, rows)

    # ---------------- DRIVERS ----------------

    def show_drivers(self):
        self.clear_main()
        self.add_header("Manage Drivers")

        tk.Label(
            self.main_area,
            text="Driver Information",
            font=("Arial", 18, "bold"),
            bg="#FFF8EC",
            fg="#E63946"
        ).pack(anchor="w", padx=30, pady=20)

        drivers = self.load_drivers()

        columns = ("ID", "Name", "Email", "Availability")

        rows = [
            (d["id"], d["name"], d["email"], d["status"])
            for d in drivers
        ]

        self.create_table(columns, rows)

    # ---------------- BOOKINGS ----------------

    def show_bookings(self):
        self.clear_main()
        self.add_header("Manage Bookings")

        tk.Label(
            self.main_area,
            text="All Taxi Bookings",
            font=("Arial", 18, "bold"),
            bg="#FFF8EC",
            fg="#E63946"
        ).pack(anchor="w", padx=30, pady=20)

        bookings = self.load_bookings()

        columns = (
            "Booking ID",
            "Customer",
            "Pickup",
            "Destination",
            "Vehicle",
            "Fare",
            "Status"
        )

        rows = [
            (
                b["id"],
                b["customer"],
                b["pickup"],
                b["destination"],
                b["vehicle"],
                f"Rs. {float(b['fare']):.2f}",
                b["status"]
            )
            for b in bookings
        ]

        self.create_table(columns, rows)

    # ---------------- PAYMENTS ----------------

    def show_payments(self):
        self.clear_main()
        self.add_header("Payment Management")

        tk.Label(
            self.main_area,
            text="Payment Information",
            font=("Arial", 18, "bold"),
            bg="#FFF8EC",
            fg="#E63946"
        ).pack(anchor="w", padx=30, pady=20)

        bookings = self.load_bookings()

        columns = (
            "Booking ID",
            "Customer",
            "Vehicle",
            "Amount",
            "Payment Status"
        )

        rows = [
            (
                b["id"],
                b["customer"],
                b["vehicle"],
                f"Rs. {float(b['fare']):.2f}",
                "Paid" if b["status"] == "Completed" else "Pending"
            )
            for b in bookings
        ]

        self.create_table(columns, rows)
