
import tkinter as tk
from tkinter import messagebox

from login import LoginPage
from customer import CustomerPage
from driver import DriverPage
from admin import AdminPage


class TaxiBookingApp:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("GoWheels - Taxi Booking System")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="white")

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

        self.login_page = None
        self.current_dashboard = None

        self.show_login()

    # ---------------- LOGIN PAGE ----------------

    def show_login(self):

        self.clear_screen()

        self.root.configure(bg="white")
        self.root.title("GoWheels - Login")

        self.login_page = LoginPage(
            self.root,
            self.open_dashboard
        )

    # ---------------- OPEN DASHBOARD ----------------
    def open_dashboard(self, user):
        self.clear_screen()
        role = user["role"]
        self.root.title(
            f"GoWheels - {role} Dashboard"
        )
        if role == "Customer":
            self.current_dashboard = CustomerPage(
                self.root,
                self,
                user
            )
            self.current_dashboard.pack(
                fill="both",
                expand=True
            )
        elif role == "Driver":
            self.current_dashboard = DriverPage(
                self.root,
                user,
                self.show_login
            )
        elif role == "Admin":
            self.current_dashboard = AdminPage(
                self.root,
                user,
                self.show_login
            )
        else:
            messagebox.showerror(
                "Login Error",
                "Invalid dashboard role."
            )
            self.show_login()

    # ---------------- CLEAR SCREEN ----------------

    def clear_screen(self):

        for widget in self.root.winfo_children():
            widget.destroy()

        self.current_dashboard = None
        self.login_page = None

    # ---------------- CLOSE APPLICATION ----------------

    def close_app(self):

        if messagebox.askyesno(
            "Exit GoWheels",
            "Are you sure you want to exit?"
        ):
            self.root.destroy()

    # ---------------- RUN APPLICATION ----------------

    def run(self):

        self.root.mainloop()


if __name__ == "__main__":

    app = TaxiBookingApp()
    app.run()
