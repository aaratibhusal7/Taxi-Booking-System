
import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error
from database import connect_db


class DriverPage:

    def __init__(self, root, user, logout_callback):
        self.root = root
        self.user = user
        self.logout_callback = logout_callback
        self.driver_id = user.get("user_id")

        self.bookings = []
        self.current_booking = None

        self.create_dashboard()

    # ---------------- DATABASE FUNCTIONS ----------------

    def get_db_bookings(self, status=None, assigned_only=False):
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

            query = """
                SELECT
                    b.booking_id AS id,
                    u.name AS customer,
                    b.customer_id,
                    b.driver_id,
                    b.pickup_location AS pickup,
                    b.dropoff_location AS destination,
                    b.booking_date,
                    b.vehicle_type AS vehicle,
                    b.distance_km AS distance,
                    b.fare,
                    b.status
                FROM bookings b
                JOIN users u ON b.customer_id = u.user_id
            """

            conditions = []
            values = []

            if assigned_only:
                conditions.append("b.driver_id = %s")
                values.append(self.driver_id)

            if status:
                conditions.append("b.status = %s")
                values.append(status)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY b.booking_id DESC"

            cursor.execute(query, tuple(values))
            return cursor.fetchall()

        except Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load bookings:\n{error}"
            )
            return []

        finally:
            if cursor:
                cursor.close()
            if db and db.is_connected():
                db.close()

    def update_booking_status(self, booking_id, status, assign_driver=False):
        db = None
        cursor = None

        try:
            db = connect_db()

            if db is None or not db.is_connected():
                messagebox.showerror(
                    "Database Error",
                    "Could not connect to MySQL."
                )
                return False

            cursor = db.cursor()

            if assign_driver:
                query = """
                    UPDATE bookings
                    SET status = %s, driver_id = %s
                    WHERE booking_id = %s
                    AND status = 'Pending'
                    AND driver_id IS NULL
                """
                cursor.execute(
                    query,
                    (status, self.driver_id, booking_id)
                )

            elif status == "Rejected":
                query = """
                    UPDATE bookings
                    SET status = %s
                    WHERE booking_id = %s
                    AND status = 'Pending'
                    AND driver_id IS NULL
                """
                cursor.execute(query, (status, booking_id))

            else:
                query = """
                    UPDATE bookings
                    SET status = %s
                    WHERE booking_id = %s
                    AND driver_id = %s
                    AND status = 'Accepted'
                """
                cursor.execute(
                    query,
                    (status, booking_id, self.driver_id)
                )

            db.commit()

            return cursor.rowcount > 0

        except Error as error:
            if db:
                db.rollback()

            messagebox.showerror(
                "Update Error",
                f"Could not update booking:\n{error}"
            )
            return False

        finally:
            if cursor:
                cursor.close()
            if db and db.is_connected():
                db.close()

    # ---------------- MAIN DASHBOARD ----------------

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
            text="🚕 GoWheels",
            font=("Arial", 23, "bold"),
            bg="#E63946",
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            self.sidebar,
            text="Driver Panel",
            font=("Arial", 12),
            bg="#E63946",
            fg="white"
        ).pack(pady=(0, 35))

        self.add_menu_button("Dashboard", self.show_dashboard)
        self.add_menu_button("Booking Requests", self.show_requests)
        self.add_menu_button("Current Trip", self.show_current_trip)
        self.add_menu_button("Completed Trips", self.show_completed)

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
            text=f"Driver: {self.user.get('email', 'Driver')}",
            font=("Arial", 10),
            bg="white",
            fg="#666666"
        ).pack(side="right", padx=20)

    # ---------------- DASHBOARD ----------------

    def show_dashboard(self):
        self.clear_main()
        self.add_header("Driver Dashboard")

        tk.Label(
            self.main_area,
            text="Welcome, Driver! 🚕",
            font=("Arial", 23, "bold"),
            bg="#FFF8EC",
            fg="#E63946"
        ).pack(anchor="w", padx=30, pady=(30, 5))

        tk.Label(
            self.main_area,
            text="Manage your bookings and trips from here.",
            font=("Arial", 12),
            bg="#FFF8EC",
            fg="#666666"
        ).pack(anchor="w", padx=30, pady=(0, 25))

        pending = len(self.get_db_bookings(status="Pending"))
        accepted = len(
            self.get_db_bookings(
                status="Accepted",
                assigned_only=True
            )
        )
        completed = len(
            self.get_db_bookings(
                status="Completed",
                assigned_only=True
            )
        )

        cards_frame = tk.Frame(
            self.main_area,
            bg="#FFF8EC"
        )
        cards_frame.pack(anchor="w", padx=15)

        self.create_stat_card(
            cards_frame, "Booking Requests", pending, "#E63946"
        )
        self.create_stat_card(
            cards_frame, "Current Trips", accepted, "#F4A261"
        )
        self.create_stat_card(
            cards_frame, "Completed Trips", completed, "#2A9D8F"
        )

    def create_stat_card(self, parent, title, number, color):
        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#EEEEEE",
            highlightthickness=1,
            width=210,
            height=120
        )
        card.pack(side="left", padx=15, pady=10)
        card.pack_propagate(False)

        tk.Label(
            card,
            text=title,
            font=("Arial", 11),
            bg="white",
            fg="#666666"
        ).pack(pady=(20, 5))

        tk.Label(
            card,
            text=str(number),
            font=("Arial", 25, "bold"),
            bg="white",
            fg=color
        ).pack()

    # ---------------- BOOKING REQUESTS ----------------

    def show_requests(self):
        self.clear_main()
        self.add_header("Booking Requests")

        tk.Label(
            self.main_area,
            text="Available Booking Requests",
            font=("Arial", 18, "bold"),
            bg="#FFF8EC",
            fg="#333333"
        ).pack(anchor="w", padx=30, pady=20)

        pending_bookings = self.get_db_bookings(status="Pending")

        for booking in pending_bookings:
            self.create_booking_card(booking)

        if not pending_bookings:
            tk.Label(
                self.main_area,
                text="No pending booking requests.",
                font=("Arial", 13),
                bg="#FFF8EC",
                fg="#777777"
            ).pack(pady=30)

    # ---------------- BOOKING CARD ----------------

    def create_booking_card(self, booking):
        card = tk.Frame(
            self.main_area,
            bg="white",
            highlightbackground="#E5E5E5",
            highlightthickness=1
        )
        card.pack(fill="x", padx=30, pady=10)

        top = tk.Frame(card, bg="white")
        top.pack(fill="x", padx=20, pady=(15, 10))

        tk.Label(
            top,
            text=f"Booking #{booking['id']}",
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#E63946"
        ).pack(side="left")

        tk.Label(
            top,
            text="PENDING",
            font=("Arial", 9, "bold"),
            bg="#FFF0D9",
            fg="#C47A00",
            padx=10,
            pady=5
        ).pack(side="right")

        details = tk.Frame(card, bg="#FFF8EC")
        details.pack(fill="x", padx=20, pady=5)

        fields = [
            ("CUSTOMER", booking["customer"]),
            ("PICKUP", booking["pickup"]),
            ("DESTINATION", booking["destination"]),
            ("VEHICLE", booking["vehicle"]),
            ("DISTANCE", f"{booking['distance']} km")
        ]

        for column, (heading, value) in enumerate(fields):
            tk.Label(
                details,
                text=heading,
                font=("Arial", 9, "bold"),
                bg="#FFF8EC",
                fg="#888888"
            ).grid(
                row=0,
                column=column,
                sticky="w",
                padx=10,
                pady=(12, 3)
            )

            tk.Label(
                details,
                text=str(value),
                font=("Arial", 10, "bold"),
                bg="#FFF8EC",
                fg="#333333"
            ).grid(
                row=1,
                column=column,
                sticky="w",
                padx=10,
                pady=(0, 12)
            )

        for column in range(5):
            details.grid_columnconfigure(column, weight=1)

        tk.Label(
            card,
            text=f"Estimated Fare: Rs. {float(booking['fare']):,.2f}",
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#2A9D8F"
        ).pack(anchor="w", padx=20, pady=10)

        buttons = tk.Frame(card, bg="white")
        buttons.pack(anchor="e", padx=20, pady=(5, 15))

        tk.Button(
            buttons,
            text="Accept Booking",
            font=("Arial", 10, "bold"),
            bg="#2A9D8F",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=lambda b=booking: self.accept_booking(b)
        ).pack(side="left", padx=5, ipadx=10, ipady=7)

        tk.Button(
            buttons,
            text="Reject",
            font=("Arial", 10, "bold"),
            bg="#E63946",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=lambda b=booking: self.reject_booking(b)
        ).pack(side="left", padx=5, ipadx=10, ipady=7)

    # ---------------- ACCEPT BOOKING ----------------

    def accept_booking(self, booking):
        active_trips = self.get_db_bookings(
            status="Accepted",
            assigned_only=True
        )

        if active_trips:
            messagebox.showwarning(
                "Current Trip",
                "Please complete your current trip first."
            )
            return

        success = self.update_booking_status(
            booking["id"],
            "Accepted",
            assign_driver=True
        )

        if success:
            messagebox.showinfo(
                "Booking Accepted",
                "You have accepted this booking!"
            )
            self.show_requests()
        else:
            messagebox.showwarning(
                "Booking Unavailable",
                "This booking has already been accepted or updated."
            )
            self.show_requests()

    # ---------------- REJECT BOOKING ----------------

    def reject_booking(self, booking):
        confirm = messagebox.askyesno(
            "Reject Booking",
            "Are you sure you want to reject this booking?"
        )

        if not confirm:
            return

        success = self.update_booking_status(
            booking["id"],
            "Rejected"
        )

        if success:
            messagebox.showinfo(
                "Booking Rejected",
                "The booking request has been rejected."
            )
        else:
            messagebox.showwarning(
                "Booking Unavailable",
                "This booking has already been accepted or updated."
            )

        self.show_requests()

    # ---------------- CURRENT TRIP ----------------

    def show_current_trip(self):
        self.clear_main()
        self.add_header("Current Trip")

        active_trips = self.get_db_bookings(
            status="Accepted",
            assigned_only=True
        )

        if not active_trips:
            tk.Label(
                self.main_area,
                text="You do not have an active trip.",
                font=("Arial", 15),
                bg="#FFF8EC",
                fg="#666666"
            ).pack(pady=60)
            return

        booking = active_trips[0]

        details = (
            f"Booking ID: #{booking['id']}\n\n"
            f"Customer: {booking['customer']}\n\n"
            f"Pickup: {booking['pickup']}\n\n"
            f"Destination: {booking['destination']}\n\n"
            f"Booking Date: {booking['booking_date']}\n\n"
            f"Vehicle: {booking['vehicle']}\n\n"
            f"Distance: {booking['distance']} km\n\n"
            f"Estimated Fare: Rs. {float(booking['fare']):,.2f}\n\n"
            f"Status: {booking['status']}"
        )

        tk.Label(
            self.main_area,
            text=details,
            font=("Arial", 13),
            bg="white",
            fg="#333333",
            justify="left",
            padx=35,
            pady=25
        ).pack(padx=30, pady=25)

        tk.Button(
            self.main_area,
            text="Mark Trip as Completed",
            font=("Arial", 12, "bold"),
            bg="#2A9D8F",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=lambda b=booking: self.complete_trip(b)
        ).pack(pady=10, ipadx=15, ipady=10)

    # ---------------- COMPLETE TRIP ----------------

    def complete_trip(self, booking):
        confirm = messagebox.askyesno(
            "Complete Trip",
            "Are you sure you want to mark this trip as completed?"
        )

        if not confirm:
            return

        success = self.update_booking_status(
            booking["id"],
            "Completed"
        )

        if success:
            messagebox.showinfo(
                "Trip Completed",
                "Your trip has been marked as completed!"
            )
        else:
            messagebox.showerror(
                "Update Error",
                "Could not complete this trip. Please refresh and try again."
            )

        self.show_current_trip()

    # ---------------- COMPLETED TRIPS ----------------

    def show_completed(self):
        self.clear_main()
        self.add_header("Completed Trips")

        tk.Label(
            self.main_area,
            text="Your Completed Trips",
            font=("Arial", 18, "bold"),
            bg="#FFF8EC",
            fg="#333333"
        ).pack(anchor="w", padx=30, pady=20)

        completed = self.get_db_bookings(
            status="Completed",
            assigned_only=True
        )

        if not completed:
            tk.Label(
                self.main_area,
                text="No completed trips yet.",
                font=("Arial", 13),
                bg="#FFF8EC",
                fg="#777777"
            ).pack(pady=30)
            return

        for booking in completed:
            tk.Label(
                self.main_area,
                text=(
                    f"Booking #{booking['id']} | "
                    f"{booking['pickup']} → {booking['destination']} | "
                    f"{booking['vehicle']} | "
                    f"Rs. {float(booking['fare']):,.2f}"
                ),
                font=("Arial", 11),
                bg="white",
                fg="#333333",
                padx=20,
                pady=15
            ).pack(fill="x", padx=30, pady=5)
