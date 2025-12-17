import tkinter as tk
from tkinter import ttk, messagebox
from developer_client.protocol import *
from developer_client.theme import *

class ManageGamesFrame(tk.Frame):
    def __init__(self, parent, controller, sock):
        super().__init__(parent)
        self.controller = controller
        self.sock = sock
        setup_style()
        self.configure(bg=BG_COLOR)
        
        self.setup_ui()
        self.refresh_games()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=BG_COLOR)
        header_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(header_frame, text="Manage My Games", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(side="left")
        ttk.Button(header_frame, text="Back to Dashboard", style="Secondary.TButton", command=self.controller.show_dashboard).pack(side="right", padx=5)
        ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_games).pack(side="right", padx=5)
        
        # Game List
        self.tree = ttk.Treeview(self, columns=("ID", "Name", "Type", "Version", "Players"), show="headings", height=10)
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Version", text="Latest Version")
        self.tree.heading("Players", text="Max Players")
        
        self.tree.column("ID", width=30)
        self.tree.column("Name", width=150)
        self.tree.column("Type", width=100)
        self.tree.column("Version", width=80)
        self.tree.column("Players", width=80)
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Action Buttons
        btn_frame = tk.Frame(self, bg=BG_COLOR)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Delete Selected Game", style="Danger.TButton", command=self.delete_game).pack(side="left", padx=5)

    def refresh_games(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        msg = {"command": CMD_LIST_MY_GAMES, "payload": {"developer_id": self.controller.user_id}}
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            for game in response['games']:
                version = game.get('latest_version', 'N/A')
                self.tree.insert("", "end", values=(game['id'], game['name'], game['game_type'], version, game['max_players']))
        else:
            messagebox.showerror("Error", "Failed to fetch games")

    def delete_game(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a game to delete")
            return
            
        item = self.tree.item(selection[0])
        game_id = item['values'][0]
        game_name = item['values'][1]
        
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{game_name}'?\nThis action cannot be undone."):
            return
            
        msg = {
            "command": CMD_DELETE_GAME, 
            "payload": {
                "game_id": game_id,
                "developer_id": self.controller.user_id
            }
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            messagebox.showinfo("Success", "Game deleted successfully.")
            self.refresh_games()
        else:
            messagebox.showerror("Error", response.get('message', 'Failed to delete game'))
