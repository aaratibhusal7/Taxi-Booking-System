
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date
from mysql.connector import Error
from database import connect_db


class CustomerPage(tk.Frame):

    def __init__(self, parent, controller=None, user=None):
        super().__init__(parent, bg="#f5f5f5")

        self.controller = controller
        self.user = user or {}
        self.bookings = []
        self.current_fare = 0

        self.red = "#d71920"
        self.white = "#ffffff"
        self.dark = "#333333"

        self.create_header()
        self.create_content()

        # Load this customer's bookings from MySQL
        self.load_booking_history()

    def create_header(self):
        header = tk.Frame(self, bg=self.red, height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="GoWheels",
            font=("Arial", 24, "bold"),
            bg=self.red,
            fg=self.white
        ).pack(side="left", padx=25)

        tk.Button(
            header,
            text="Logout",
            bg=self.white,
            fg=self.red,
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.logout
        ).pack(side="right", padx=25)

    def create_content(self):
        title = tk.Label(
            self,
            text="Customer Dashboard",
            font=("Arial", 22, "bold"),
            bg="#f5f5f5",
            fg=self.dark
        )
        title.pack(pady=18)

        form = tk.Frame(self, bg=self.white, padx=25, pady=20)
        form.pack(fill="x", padx=35, pady=5)

        form.grid_columnconfigure(1, weight=1)

        tk.Label(
            form, text="Pickup Location",
            bg=self.white, font=("Arial", 11, "bold")
        ).grid(row=0, column=0, sticky="w", pady=9)

        self.pickup_entry = tk.Entry(form, font=("Arial", 11))
        self.pickup_entry.grid(
            row=0, column=1, sticky="ew", padx=15, pady=9
        )

        tk.Label(
            form, text="Drop-off Location",
            bg=self.white, font=("Arial", 11, "bold")
        ).grid(row=1, column=0, sticky="w", pady=9)

        self.drop_entry = tk.Entry(form, font=("Arial", 11))
        self.drop_entry.grid(
            row=1, column=1, sticky="ew", padx=15, pady=9
        )

        tk.Label(
            form, text="Booking Date",
            bg=self.white, font=("Arial", 11, "bold")
        ).grid(row=2, column=0, sticky="w", pady=9)

        self.date_entry = DateEntry(
            form,
            width=18,
            background=self.red,
            foreground="white",
            borderwidth=2,
            date_pattern="yyyy-mm-dd",
            mindate=date.today()
        )
        self.date_entry.grid(
            row=2, column=1, sticky="w", padx=15, pady=9
        )

        tk.Label(
            form, text="Vehicle Type",
            bg=self.white, font=("Arial", 11, "bold")
        ).grid(row=3, column=0, sticky="w", pady=9)

        self.vehicle_var = tk.StringVar(value="Economy")

        self.vehicle_box = ttk.Combobox(
            form,
            textvariable=self.vehicle_var,
            values=["Economy", "Standard", "Premium"],
            state="readonly",
            font=("Arial", 11)
        )
        self.vehicle_box.grid(
            row=3, column=1, sticky="w", padx=15, pady=9
        )

        tk.Label(
            form, text="Distance (KM)",
            bg=self.white, font=("Arial", 11, "bold")
        ).grid(row=4, column=0, sticky="w", pady=9)

        self.distance_entry = tk.Entry(form, font=("Arial", 11))
        self.distance_entry.grid(
            row=4, column=1, sticky="w", padx=15, pady=9
        )

        self.fare_label = tk.Label(
            form,
            text="Estimated Fare: Rs. 0",
            bg=self.white,
            fg=self.red,
            font=("Arial", 13, "bold")
        )
        self.fare_label.grid(
            row=5, column=0, columnspan=2, pady=15
        )

        buttons = tk.Frame(form, bg=self.white)
        buttons.grid(row=6, column=0, columnspan=2, pady=10)

        tk.Button(
            buttons,
            text="Calculate Fare",
            bg=self.red,
            fg=self.white,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            command=self.calculate_fare
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Book Taxi",
            bg="#333333",
            fg=self.white,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            command=self.book_taxi
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Clear",
            bg="#777777",
            fg=self.white,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            command=self.clear_fields
        ).pack(side="left", padx=8)

        history_title = tk.Label(
            self,
            text="My Booking History",
            font=("Arial", 17, "bold"),
            bg="#f5f5f5",
            fg=self.dark
        )
        history_title.pack(pady=(20, 10))

        table_frame = tk.Frame(self, bg=self.white)
        table_frame.pack(
            fill="both", expand=True, padx=35, pady=(0, 20)
        )

        columns = (
            "Pickup", "Drop-off", "Date",
            "Vehicle", "Distance", "Fare", "Status"
        )

        self.booking_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=7
        )

        for column in columns:
            self.booking_table.heading(column, text=column)
            self.booking_table.column(
                column, width=115, anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.booking_table.yview
        )

        self.booking_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.booking_table.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

    def calculate_fare(self):
        try:
            distance = float(self.distance_entry.get())

            if distance <= 0:
                raise ValueError

            vehicle = self.vehicle_var.get()

            rates = {
                "Economy": (100, 30),
                "Standard": (150, 40),
                "Premium": (200, 60)
            }

            base, per_km = rates[vehicle]
            self.current_fare = base + (distance * per_km)

            self.fare_label.config(
                text=f"Estimated Fare: Rs. {self.current_fare:.2f}"
            )

            return self.current_fare

        except (ValueError, KeyError):
            messagebox.showerror(
                "Invalid Distance",
                "Please enter a valid distance greater than zero."
            )
            return None

    def book_taxi(self):
        customer_id = self.user.get("user_id")

        if not customer_id:
            messagebox.showerror(
                "Customer Error",
                "Customer account information is missing. "
                "Please logout and login again."
            )
            return

        pickup = self.pickup_entry.get().strip()
        dropoff = self.drop_entry.get().strip()

        if not pickup or not dropoff:
            messagebox.showwarning(
                "Missing Information",
                "Please enter pickup and drop-off locations."
            )
            return

        fare = self.calculate_fare()

        if fare is None:
            return

        booking_date = self.date_entry.get_date()
        vehicle = self.vehicle_var.get()
        distance = float(self.distance_entry.get())

        db = None
        cursor = None

        try:
            db = connect_db()

            if db is None or not db.is_connected():
                messagebox.showerror(
                    "Database Error",
                    "Could not connect to MySQL."
                )
                return

            cursor = db.cursor()

            query = """
                INSERT INTO bookings
                (
                    customer_id,
                    pickup_location,
                    dropoff_location,
                    booking_date,
                    vehicle_type,
                    distance_km,
                    fare,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                customer_id,
                pickup,
                dropoff,
                booking_date,
                vehicle,
                distance,
                fare,
                "Pending"
            )

            cursor.execute(query, values)
            db.commit()

            messagebox.showinfo(
                "Booking Successful",
                "Your taxi booking has been saved"
            )

            self.clear_fields()
            self.load_booking_history()

        except Error as error:
            if db:
                db.rollback()

            messagebox.showerror(
                "Booking Error",
                f"Could not save your booking:\n{error}"
            )

        finally:
            if cursor:
                cursor.close()
            if db and db.is_connected():
                db.close()

    def load_booking_history(self):
        customer_id = self.user.get("user_id")

        if not customer_id:
            return

        db = None
        cursor = None

        try:
            db = connect_db()

            if db is None or not db.is_connected():
                messagebox.showerror(
                    "Database Error",
                    "Could not load booking history from MySQL."
                )
                return

            cursor = db.cursor(dictionary=True)

            query = """
                SELECT
                    pickup_location,
                    dropoff_location,
                    booking_date,
                    vehicle_type,
                    distance_km,
                    fare,
                    status
                FROM bookings
                WHERE customer_id = %s
                ORDER BY booking_id DESC
            """

            cursor.execute(query, (customer_id,))
            rows = cursor.fetchall()

            # Clear old rows from the table
            for item in self.booking_table.get_children():
                self.booking_table.delete(item)

            self.bookings = []

            for row in rows:
                booking = {
                    "pickup": row["pickup_location"],
                    "dropoff": row["dropoff_location"],
                    "date": row["booking_date"],
                    "vehicle": row["vehicle_type"],
                    "distance": row["distance_km"],
                    "fare": row["fare"],
                    "status": row["status"]
                }

                self.bookings.append(booking)

                self.booking_table.insert(
                    "",
                    "end",
                    values=(
                        row["pickup_location"],
                        row["dropoff_location"],
                        row["booking_date"],
                        row["vehicle_type"],
                        row["distance_km"],
                        f"Rs. {float(row['fare']):.2f}",
                        row["status"]
                    )
                )

        except Error as error:
            messagebox.showerror(
                "History Error",
                f"Could not load booking history:\n{error}"
            )

        finally:
            if cursor:
                cursor.close()
            if db and db.is_connected():
                db.close()

    def clear_fields(self):
        self.pickup_entry.delete(0, tk.END)
        self.drop_entry.delete(0, tk.END)
        self.distance_entry.delete(0, tk.END)
        self.vehicle_var.set("Economy")
        self.date_entry.set_date(date.today())
        self.fare_label.config(text="Estimated Fare: Rs. 0")
        self.current_fare = 0

    def logout(self):
        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if confirm:
            if self.controller:
                self.controller.show_login()
            else:
                messagebox.showerror(
                    "Logout Error",
                    "Login controller is not connected."
                )
