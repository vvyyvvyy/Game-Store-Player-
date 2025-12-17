import tkinter as tk
from tkinter import ttk, messagebox
import os
import subprocess
import sys
from player_client.protocol import *
from player_client.theme import *

DOWNLOADS_DIR = "downloads"

class ReviewDialog(tk.Toplevel):
    def __init__(self, parent, game_name):
        super().__init__(parent)
        self.title(f"Rate {game_name}")
        self.geometry("400x300")
        self.configure(bg=BG_COLOR)
        self.result = None
        
        self.setup_ui()
        
    def setup_ui(self):
        tk.Label(self, text="Rate this game:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(pady=10)
        
        self.rating_var = tk.IntVar(value=5)
        rating_frame = tk.Frame(self, bg=BG_COLOR)
        rating_frame.pack(pady=5)
        
        for i in range(1, 6):
            tk.Radiobutton(rating_frame, text=str(i), variable=self.rating_var, value=i, 
                          bg=BG_COLOR, fg=FG_COLOR, selectcolor=BG_COLOR).pack(side="left", padx=5)
                          
        tk.Label(self, text="Comment:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(pady=10)
        self.comment_text = tk.Text(self, height=5, width=40, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG)
        self.comment_text.pack(pady=5, padx=10)
        
        ttk.Button(self, text="Submit", style="Success.TButton", command=self.submit).pack(pady=10)
        
    def submit(self):
        self.result = {
            "rating": self.rating_var.get(),
            "comment": self.comment_text.get("1.0", "end-1c")
        }
        self.destroy()

class LibraryFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        setup_style()
        self.configure(bg=BG_COLOR)
        
        self.setup_ui()
        self.refresh_library()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=BG_COLOR)
        header_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(header_frame, text="My Library", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(side="left")
        ttk.Button(header_frame, text="Back to Store", style="Secondary.TButton", command=self.controller.show_store).pack(side="right", padx=5)
        ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_library).pack(side="right", padx=5)
        
        self.listbox = tk.Listbox(self, font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, selectbackground=BTN_PRIMARY)
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)
        
        btn_frame = tk.Frame(self, bg=BG_COLOR)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="Play Selected Game", style="Success.TButton", command=self.play_game).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Rate & Review", style="Primary.TButton", command=self.rate_game).pack(side="left", padx=10)

    def refresh_library(self):
        self.listbox.delete(0, tk.END)
        player_dir = os.path.join(DOWNLOADS_DIR, self.controller.username)
        
        if os.path.exists(player_dir):
            games = [d for d in os.listdir(player_dir) if os.path.isdir(os.path.join(player_dir, d))]
            for game in games:
                self.listbox.insert(tk.END, game)
        else:
            self.listbox.insert(tk.END, "No games downloaded yet.")

    def get_selected_game(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a game")
            return None
            
        game_name = self.listbox.get(selection[0])
        if game_name == "No games downloaded yet.":
            return None
            
        return game_name

    def play_game(self):
        game_name = self.get_selected_game()
        if not game_name:
            return

        game_dir = os.path.join(DOWNLOADS_DIR, self.controller.username, game_name)
        files = [f for f in os.listdir(game_dir) if f.endswith('.py')]
        
        if not files:
            messagebox.showerror("Error", "No executable game file found")
            return
            
        script_path = os.path.join(game_dir, files[0])
        
        try:
            # Run in a separate process
            subprocess.Popen([
                sys.executable, 
                script_path,
                "--player_id", str(self.controller.user_id),
                "--username", self.controller.username
            ])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch game: {e}")

    def rate_game(self):
        game_name = self.get_selected_game()
        if not game_name:
            return
            
        # We need game_id to rate. 
        # Since we only have directory name (game name), we might need to fetch game_id from server or store it locally.
        # For simplicity, let's fetch the game list to find the ID corresponding to the name.
        # Ideally, we should store metadata locally when downloading.
        
        msg = {"command": CMD_LIST_GAMES, "payload": {}}
        send_msg(self.controller.sock, msg)
        response = recv_msg(self.controller.sock)
        
        game_id = None
        if response and response['status'] == STATUS_SUCCESS:
            for game in response['games']:
                if game['name'] == game_name:
                    game_id = game['id']
                    break
        
        if not game_id:
            messagebox.showerror("Error", "Could not find game info on server.")
            return

        dialog = ReviewDialog(self, game_name)
        self.wait_window(dialog)
        
        if dialog.result:
            msg = {
                "command": CMD_RATE_GAME,
                "payload": {
                    "game_id": game_id,
                    "player_id": self.controller.user_id,
                    "rating": dialog.result['rating'],
                    "comment": dialog.result['comment']
                }
            }
            send_msg(self.controller.sock, msg)
            response = recv_msg(self.controller.sock)
            
            if response and response['status'] == STATUS_SUCCESS:
                messagebox.showinfo("Success", "Review submitted!")
            else:
                messagebox.showerror("Error", response.get('message', 'Failed to submit review'))
