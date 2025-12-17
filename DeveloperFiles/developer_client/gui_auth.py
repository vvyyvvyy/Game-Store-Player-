import tkinter as tk
from tkinter import ttk, messagebox
from developer_client.protocol import *
from developer_client.theme import *

class AuthFrame(tk.Frame):
    def __init__(self, parent, controller, sock):
        super().__init__(parent)
        self.controller = controller
        self.sock = sock
        
        setup_style()
        self.configure(bg=BG_COLOR)
        
        self.login_frame = tk.Frame(self, bg=BG_COLOR)
        self.register_frame = tk.Frame(self, bg=BG_COLOR)
        
        self.setup_login_ui()
        self.setup_register_ui()
        
        self.show_login()

    def setup_login_ui(self):
        tk.Label(self.login_frame, text="Developer Login", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(pady=30)
        
        tk.Label(self.login_frame, text="Username:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", padx=50)
        self.login_user = tk.Entry(self.login_frame, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.login_user.pack(pady=5, padx=50, fill="x")
        
        tk.Label(self.login_frame, text="Password:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", padx=50)
        self.login_pass = tk.Entry(self.login_frame, show="*", font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.login_pass.pack(pady=5, padx=50, fill="x")
        
        ttk.Button(self.login_frame, text="Login", style="Primary.TButton", command=self.login).pack(pady=20, padx=50, fill="x")
        ttk.Button(self.login_frame, text="Go to Register", style="Secondary.TButton", command=self.show_register).pack(pady=5)

    def setup_register_ui(self):
        tk.Label(self.register_frame, text="Developer Registration", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(pady=30)
        
        tk.Label(self.register_frame, text="Username:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", padx=50)
        self.reg_user = tk.Entry(self.register_frame, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.reg_user.pack(pady=5, padx=50, fill="x")
        
        tk.Label(self.register_frame, text="Password:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", padx=50)
        self.reg_pass = tk.Entry(self.register_frame, show="*", font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.reg_pass.pack(pady=5, padx=50, fill="x")
        
        ttk.Button(self.register_frame, text="Register", style="Success.TButton", command=self.register).pack(pady=20, padx=50, fill="x")
        ttk.Button(self.register_frame, text="Back to Login", style="Secondary.TButton", command=self.show_login).pack(pady=5)

    def show_login(self):
        self.register_frame.pack_forget()
        self.login_frame.pack(expand=True, fill="both")

    def show_register(self):
        self.login_frame.pack_forget()
        self.register_frame.pack(expand=True, fill="both")

    def login(self):
        username = self.login_user.get()
        password = self.login_pass.get()
        
        msg = {
            "command": CMD_LOGIN,
            "payload": {
                "username": username,
                "password": password,
                "role": "developer"
            }
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            self.controller.user_id = response['user_id']
            self.controller.username = username
            messagebox.showinfo("Success", "Login successful!")
            self.controller.show_dashboard()
        else:
            messagebox.showerror("Error", response.get('message', 'Login failed'))

    def register(self):
        username = self.reg_user.get()
        password = self.reg_pass.get()
        
        msg = {
            "command": CMD_REGISTER,
            "payload": {
                "username": username,
                "password": password,
                "role": "developer"
            }
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            messagebox.showinfo("Success", "Registration successful! Please login.")
            self.show_login()
        else:
            messagebox.showerror("Error", response.get('message', 'Registration failed'))
