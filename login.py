
import tkinter as tk
from tkinter import messagebox
import os
import mysql.connector

from database import connect_db


class LoginPage:

    def __init__(self, root, open_dashboard):
        self.root = root
        self.open_dashboard = open_dashboard

        self.red = "#E51E2A"
        self.dark_red = "#BD1520"
        self.white = "#FFFFFF"
        self.dark = "#292929"
        self.grey = "#777777"
        self.background = "#FFF5F2"

        self.frame = tk.Frame(root, bg=self.background)
        self.frame.pack(fill="both", expand=True)

        self.create_page()

    # =========================
    # COMMON PAGE DESIGN
    # =========================

    def create_page_layout(self):

        for widget in self.frame.winfo_children():
            widget.destroy()

        self.frame.columnconfigure(0, weight=11)
        self.frame.columnconfigure(1, weight=9)
        self.frame.rowconfigure(0, weight=1)

        left = tk.Frame(self.frame, bg="#FCEBE7")
        left.grid(row=0, column=0, sticky="nsew")

        image_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "gowheels_taxi_panel (1).png"
        )

        try:
            original_image = tk.PhotoImage(file=image_path)

            self.taxi_image = original_image.subsample(2, 1)

            tk.Label(
                left,
                image=self.taxi_image,
                bg="#FCEBE7",
                bd=0
            ).place(relx=0.5, rely=0.5, anchor="center")

        except tk.TclError:
            tk.Label(
                left,
                text="GoWheels\n\nTaxi image not found!",
                font=("Arial", 22, "bold"),
                bg="#FCEBE7",
                fg=self.red
            ).place(relx=0.5, rely=0.5, anchor="center")

        right = tk.Frame(self.frame, bg=self.background)
        right.grid(row=0, column=1, sticky="nsew")

        return right

    def create_card(self, right, padx=35, pady=25):

        card = tk.Frame(
            right,
            bg=self.white,
            padx=padx,
            pady=pady,
            highlightbackground="#F3B4B4",
            highlightthickness=2
        )

        card.place(relx=0.5, rely=0.5, anchor="center")

        return card

    def add_label(self, parent, text):

        tk.Label(
            parent,
            text=text,
            font=("Arial", 10, "bold"),
            bg=self.white,
            fg=self.dark
        ).pack(anchor="w")

    def create_entry(self, parent, show=None):

        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            width=32,
            bd=1,
            relief="solid",
            fg=self.dark,
            show=show if show else ""
        )

        entry.pack(fill="x", ipady=9, pady=(6, 13))

        return entry

    # =========================
    # LOGIN PAGE
    # =========================

    def create_page(self):

        right = self.create_page_layout()
        card = self.create_card(right)

        tk.Label(
            card,
            text="🚕",
            font=("Arial", 35),
            bg=self.white
        ).pack(pady=(0, 5))

        tk.Label(
            card,
            text="Welcome Back!",
            font=("Arial", 26, "bold"),
            bg=self.white,
            fg=self.dark
        ).pack()

        tk.Label(
            card,
            text="Login to continue your GoWheels journey",
            font=("Arial", 10),
            bg=self.white,
            fg=self.grey
        ).pack(pady=(5, 22))

        self.add_label(card, "Email Address")
        self.email_entry = self.create_entry(card)

        self.add_label(card, "Password")
        self.password_entry = self.create_entry(card, show="*")

        self.show_password = tk.BooleanVar(value=False)

        tk.Checkbutton(
            card,
            text="Show Password",
            variable=self.show_password,
            command=self.toggle_password,
            font=("Arial", 9),
            bg=self.white,
            activebackground=self.white,
            fg=self.dark
        ).pack(anchor="w", pady=(0, 13))

        self.add_label(card, "Login As")

        self.role = tk.StringVar(value="Customer")

        role_menu = tk.OptionMenu(
            card,
            self.role,
            "Customer",
            "Driver",
            "Admin"
        )

        role_menu.config(
            font=("Arial", 11),
            bg="#FFF0F0",
            fg=self.dark,
            width=27,
            bd=1,
            relief="solid",
            highlightthickness=0
        )

        role_menu.pack(fill="x", pady=(6, 20), ipady=5)

        tk.Button(
            card,
            text="➜   LOGIN",
            font=("Arial", 14, "bold"),
            bg=self.red,
            fg=self.white,
            activebackground=self.dark_red,
            activeforeground=self.white,
            cursor="hand2",
            relief="flat",
            bd=0,
            command=self.login
        ).pack(fill="x", ipady=12)

        register_frame = tk.Frame(card, bg=self.white)
        register_frame.pack(pady=(20, 0))

        tk.Label(
            register_frame,
            text="New here?",
            font=("Arial", 10),
            bg=self.white,
            fg=self.dark
        ).pack(side="left")

        tk.Button(
            register_frame,
            text="Register Now",
            font=("Arial", 10, "bold"),
            bg=self.white,
            fg=self.red,
            activebackground=self.white,
            activeforeground=self.dark_red,
            cursor="hand2",
            relief="flat",
            bd=0,
            command=self.register
        ).pack(side="left", padx=4)

        self.email_entry.focus()

        self.root.unbind("<Return>")
        self.root.bind("<Return>", lambda event: self.login())

    # =========================
    # SHOW / HIDE PASSWORD
    # =========================

    def toggle_password(self):

        if self.show_password.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    # =========================
    # LOGIN FUNCTION - MYSQL
    # =========================

    def login(self):

        email = self.email_entry.get().strip().lower()
        password = self.password_entry.get()
        role = self.role.get()

        if not email or not password:
            messagebox.showwarning(
                "Missing Details",
                "Please enter your email and password."
            )
            return

        db = connect_db()

        if db is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database."
            )
            return

        cursor = db.cursor()

        try:
            cursor.execute(
                """
                SELECT user_id, name, email, role
                FROM users
                WHERE email = %s
                AND password = SHA2(%s, 256)
                AND role = %s
                """,
                (email, password, role)
            )

            account = cursor.fetchone()

            if account:

                self.root.unbind("<Return>")

                self.open_dashboard({
                    "user_id": account[0],
                    "name": account[1],
                    "email": account[2],
                    "role": account[3]
                })

            else:
                messagebox.showerror(
                    "Login Failed",
                    "Invalid email, password or account role."
                )

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            cursor.close()
            db.close()

    # =========================
    # REGISTRATION PAGE
    # =========================

    def register(self):

        right = self.create_page_layout()
        card = self.create_card(right, padx=35, pady=18)

        tk.Label(
            card,
            text="🚕",
            font=("Arial", 30),
            bg=self.white
        ).pack(pady=(0, 2))

        tk.Label(
            card,
            text="Create Account",
            font=("Arial", 23, "bold"),
            bg=self.white,
            fg=self.dark
        ).pack()

        tk.Label(
            card,
            text="Join GoWheels today!",
            font=("Arial", 10),
            bg=self.white,
            fg=self.grey
        ).pack(pady=(3, 12))

        self.add_label(card, "Full Name")
        self.name_entry = self.create_entry(card)

        self.add_label(card, "Email Address")
        self.reg_email_entry = self.create_entry(card)

        self.add_label(card, "Phone Number")
        self.phone_entry = self.create_entry(card)

        self.add_label(card, "Password")
        self.reg_password_entry = self.create_entry(card, show="*")

        self.add_label(card, "Confirm Password")
        self.confirm_password_entry = self.create_entry(card, show="*")

        self.add_label(card, "Register As")

        self.reg_role = tk.StringVar(value="Customer")

        role_menu = tk.OptionMenu(
            card,
            self.reg_role,
            "Customer",
            "Driver"
        )

        role_menu.config(
            font=("Arial", 11),
            bg="#FFF0F0",
            fg=self.dark,
            width=27,
            bd=1,
            relief="solid",
            highlightthickness=0
        )

        role_menu.pack(fill="x", pady=(6, 15), ipady=5)

        tk.Button(
            card,
            text="CREATE ACCOUNT",
            font=("Arial", 13, "bold"),
            bg=self.red,
            fg=self.white,
            activebackground=self.dark_red,
            activeforeground=self.white,
            cursor="hand2",
            relief="flat",
            bd=0,
            command=self.create_account
        ).pack(fill="x", ipady=10)

        bottom = tk.Frame(card, bg=self.white)
        bottom.pack(pady=(12, 0))

        tk.Label(
            bottom,
            text="Already have an account?",
            font=("Arial", 9),
            bg=self.white,
            fg=self.dark
        ).pack(side="left")

        tk.Button(
            bottom,
            text="Login",
            font=("Arial", 10, "bold"),
            bg=self.white,
            fg=self.red,
            activebackground=self.white,
            cursor="hand2",
            relief="flat",
            bd=0,
            command=self.back_to_login
        ).pack(side="left", padx=4)

        self.root.unbind("<Return>")
        self.root.bind(
            "<Return>",
            lambda event: self.create_account()
        )

    # =========================
    # CREATE ACCOUNT - MYSQL
    # =========================

    def create_account(self):

        name = self.name_entry.get().strip()
        email = self.reg_email_entry.get().strip().lower()
        phone = self.phone_entry.get().strip()
        password = self.reg_password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        role = self.reg_role.get()

        if not all([name, email, phone, password, confirm_password]):
            messagebox.showwarning(
                "Missing Details",
                "Please fill in all the fields."
            )
            return

        if "@" not in email or "." not in email:
            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid email address."
            )
            return

        if not phone.isdigit() or len(phone) < 7:
            messagebox.showwarning(
                "Invalid Phone Number",
                "Please enter a valid phone number."
            )
            return

        if len(password) < 6:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 6 characters."
            )
            return

        if password != confirm_password:
            messagebox.showerror(
                "Password Mismatch",
                "Passwords do not match."
            )
            return

        db = connect_db()

        if db is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database."
            )
            return

        cursor = db.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO users
                (name, email, phone, password, role)
                VALUES (%s, %s, %s, SHA2(%s, 256), %s)
                """,
                (name, email, phone, password, role)
            )

            db.commit()

            messagebox.showinfo(
                "Registration Successful",
                "Your account has been created successfully!"
            )

            self.back_to_login()

            self.email_entry.insert(0, email)
            self.role.set(role)

        except mysql.connector.IntegrityError:
            messagebox.showerror(
                "Account Exists",
                "An account with this email already exists."
            )

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            cursor.close()
            db.close()

    # =========================
    # BACK TO LOGIN
    # =========================

    def back_to_login(self):

        self.root.unbind("<Return>")
        self.create_page()
