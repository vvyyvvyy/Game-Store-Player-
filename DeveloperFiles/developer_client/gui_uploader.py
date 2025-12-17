import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import binascii
from developer_client.protocol import *
from developer_client.theme import *

class UploadFrame(tk.Frame):
    def __init__(self, parent, controller, sock):
        super().__init__(parent)
        self.controller = controller
        self.sock = sock
        setup_style()
        self.configure(bg=BG_COLOR)
        
        self.setup_ui()

    def setup_ui(self):
        tk.Label(self, text="Upload New Game", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(pady=30)
        
        form_frame = tk.Frame(self, bg=BG_COLOR)
        form_frame.pack(pady=10)
        
        # Helper for rows
        def create_row(label_text, row):
            tk.Label(form_frame, text=label_text, font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).grid(row=row, column=0, sticky="e", padx=10, pady=10)

        create_row("Game Name:", 0)
        self.name_entry = tk.Entry(form_frame, width=30, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        create_row("Description:", 1)
        self.desc_entry = tk.Entry(form_frame, width=30, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.desc_entry.grid(row=1, column=1, padx=10, pady=10)
        
        create_row("Type (CLI/GUI):", 2)
        self.type_var = tk.StringVar(value="GUI")
        om = tk.OptionMenu(form_frame, self.type_var, "CLI", "GUI")
        om.config(bg=BTN_SECONDARY, fg=BTN_TEXT, font=FONT_MAIN, activebackground=BTN_SECONDARY)
        om["menu"].config(bg=BG_COLOR, fg=FG_COLOR)
        om.grid(row=2, column=1, sticky="w", padx=10, pady=10)
        
        create_row("Max Players:", 3)
        self.players_entry = tk.Entry(form_frame, width=10, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground="white")
        self.players_entry.insert(0, "1")
        self.players_entry.grid(row=3, column=1, sticky="w", padx=10, pady=10)
        
        create_row("Game File:", 4)
        self.file_path_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.file_path_var, width=20, state="readonly", font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG).grid(row=4, column=1, sticky="w", padx=10, pady=10)
        ttk.Button(form_frame, text="Browse", style="Secondary.TButton", command=self.browse_file).grid(row=4, column=2, padx=5)
        
        ttk.Button(self, text="Upload Game", style="Success.TButton", command=self.upload_game).pack(pady=20)
        ttk.Button(self, text="Manage My Games", style="Primary.TButton", command=self.controller.show_manage).pack(pady=5)
        ttk.Button(self, text="Logout", style="Secondary.TButton", command=self.controller.logout).pack(pady=5)

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("Python Files", "*.py"), ("All Files", "*.*")])
        if filename:
            self.file_path_var.set(filename)

    def upload_game(self):
        name = self.name_entry.get()
        desc = self.desc_entry.get()
        game_type = self.type_var.get()
        file_path = self.file_path_var.get()
        
        try:
            max_players = int(self.players_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Max players must be a number")
            return
            
        if not name or not file_path:
            messagebox.showerror("Error", "Name and File are required")
            return
            
        try:
            with open(file_path, "rb") as f:
                file_data = f.read()
            file_data_hex = binascii.hexlify(file_data).decode('utf-8')
        except Exception as e:
            messagebox.showerror("Error", f"Error reading file: {e}")
            return

        msg = {
            "command": CMD_UPLOAD_GAME,
            "payload": {
                "developer_id": self.controller.user_id,
                "name": name,
                "description": desc,
                "game_type": game_type,
                "max_players": max_players,
                "file_name": os.path.basename(file_path),
                "file_data_hex": file_data_hex
            }
        }
        
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            messagebox.showinfo("Success", "Game uploaded successfully!")
            # Clear form
            self.name_entry.delete(0, tk.END)
            self.desc_entry.delete(0, tk.END)
            self.file_path_var.set("")
        else:
            messagebox.showerror("Error", response.get('message', 'Upload failed'))
