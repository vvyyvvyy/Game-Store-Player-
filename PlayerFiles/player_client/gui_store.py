import tkinter as tk
from tkinter import ttk, messagebox
import binascii
import os
import threading
from player_client.protocol import *
from player_client.theme import *

DOWNLOADS_DIR = "downloads"

class ReviewListDialog(tk.Toplevel):
    def __init__(self, parent, game_name, reviews):
        super().__init__(parent)
        self.title(f"Reviews for {game_name}")
        self.geometry("500x400")
        self.configure(bg=BG_COLOR)
        
        self.setup_ui(reviews)
        
    def setup_ui(self, reviews):
        tk.Label(self, text="Reviews", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(pady=10)
        
        container = tk.Frame(self, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=10, pady=5)
        
        canvas = tk.Canvas(container, bg=BG_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=BG_COLOR)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_withtag("all")[0], width=event.width)
            
        scrollable_frame.bind("<Configure>", on_frame_configure)
        canvas.bind("<Configure>", on_canvas_configure)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        if not reviews:
            tk.Label(scrollable_frame, text="No reviews yet.", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(pady=20)
        else:
            for review in reviews:
                self.create_review_item(scrollable_frame, review)
                
    def create_review_item(self, parent, review):
        frame = tk.Frame(parent, bg=ENTRY_BG, pady=5, padx=5)
        frame.pack(fill="x", pady=5)
        
        header = tk.Frame(frame, bg=ENTRY_BG)
        header.pack(fill="x")
        
        tk.Label(header, text=f"{review['username']}", font=("Helvetica", 10, "bold"), bg=ENTRY_BG, fg=HEADER_FG).pack(side="left")
        tk.Label(header, text=f"Rating: {review['rating']}/5", font=("Helvetica", 10, "bold"), bg=ENTRY_BG, fg=BTN_PRIMARY).pack(side="right")
        
        tk.Label(frame, text=review['comment'], font=FONT_MAIN, bg=ENTRY_BG, fg=ENTRY_FG, wraplength=400, justify="left").pack(fill="x", pady=2)
        tk.Label(frame, text=review['created_at'], font=("Helvetica", 8), bg=ENTRY_BG, fg="#888888").pack(anchor="e")

class StoreFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        setup_style()
        self.configure(bg=BG_COLOR)
        
        self.setup_ui()
        self.refresh_games()

    def setup_ui(self):
        header_frame = tk.Frame(self, bg=BG_COLOR)
        header_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(header_frame, text="Game Store", font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(side="left")
        ttk.Button(header_frame, text="Logout", style="Secondary.TButton", command=self.controller.logout).pack(side="right", padx=5)
        ttk.Button(header_frame, text="My Library", style="Secondary.TButton", command=self.controller.show_library).pack(side="right", padx=5)
        ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_games).pack(side="right", padx=5)
        
        # Game List
        columns = ("id", "name", "type", "rating", "players")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", style="Treeview")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("type", text="Type")
        self.tree.heading("rating", text="Rating")
        self.tree.heading("players", text="Max Players")
        
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=200)
        self.tree.column("type", width=80, anchor="center")
        self.tree.column("rating", width=80, anchor="center")
        self.tree.column("players", width=80, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Action Buttons
        btn_frame = tk.Frame(self, bg=BG_COLOR)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="View Details", style="Secondary.TButton", command=self.view_details).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Check Reviews", style="Secondary.TButton", command=self.check_reviews).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Download", style="Success.TButton", command=self.download_game).pack(side="left", padx=5)

    def refresh_games(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        msg = {"command": CMD_LIST_GAMES, "payload": {}}
        send_msg(self.controller.sock, msg)
        response = recv_msg(self.controller.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            for game in response['games']:
                avg_rating = game.get('avg_rating')
                rating_str = f"{avg_rating:.1f}" if avg_rating else "N/A"
                self.tree.insert("", "end", values=(game['id'], game['name'], game['game_type'], rating_str, game['max_players']))
        else:
            messagebox.showerror("Error", "Failed to fetch games")

    def get_selected_game_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a game")
            return None
        item = self.tree.item(selection[0])
        return item['values'][0]

    def view_details(self):
        game_id = self.get_selected_game_id()
        if not game_id:
            return
            
        msg = {"command": CMD_GAME_DETAILS, "payload": {"game_id": game_id}}
        send_msg(self.controller.sock, msg)
        response = recv_msg(self.controller.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            game = response['data']['game']
            version = response['data']['latest_version']
            
            details_win = tk.Toplevel(self)
            details_win.title(game['name'])
            details_win.geometry("400x350")
            details_win.configure(bg=BG_COLOR)
            
            tk.Label(details_win, text=game['name'], font=FONT_HEADER, bg=BG_COLOR, fg=HEADER_FG).pack(pady=10)
            tk.Label(details_win, text=f"By {game['developer_name']}", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack()
            tk.Label(details_win, text=f"Type: {game['game_type']} | Max Players: {game['max_players']}", font=FONT_SMALL, bg=BG_COLOR, fg=FG_COLOR).pack(pady=5)
            
            desc_frame = tk.LabelFrame(details_win, text="Description", bg=BG_COLOR, fg=FG_COLOR, font=FONT_MAIN)
            desc_frame.pack(fill="both", expand=True, padx=10, pady=5)
            tk.Label(desc_frame, text=game['description'], wraplength=350, justify="left", bg=BG_COLOR, fg=FG_COLOR, font=FONT_MAIN).pack(anchor="nw", padx=5, pady=5)
            
            if version:
                tk.Label(details_win, text=f"Version: {version['version']}", bg=BG_COLOR, fg=FG_COLOR).pack(pady=5)
            else:
                tk.Label(details_win, text="No version available", bg=BG_COLOR, fg="red").pack(pady=10)
        else:
            messagebox.showerror("Error", response.get('message', 'Failed to get details'))

    def check_reviews(self):
        game_id = self.get_selected_game_id()
        if not game_id:
            return
            
        selection = self.tree.selection()
        game_name = self.tree.item(selection[0])['values'][1]

        msg = {"command": CMD_GET_REVIEWS, "payload": {"game_id": game_id}}
        send_msg(self.controller.sock, msg)
        response = recv_msg(self.controller.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            ReviewListDialog(self, game_name, response['reviews'])
        else:
            messagebox.showerror("Error", response.get('message', 'Failed to get reviews'))

    def download_game(self):
        game_id = self.get_selected_game_id()
        if not game_id:
            return
            
        msg = {"command": CMD_DOWNLOAD_GAME, "payload": {"game_id": game_id}}
        send_msg(self.controller.sock, msg)
        
        # Handle response in a thread to avoid freezing UI during large downloads
        threading.Thread(target=self._handle_download_response, daemon=True).start()
        
    def _handle_download_response(self):
        response = recv_msg(self.controller.sock)
        if response and response['status'] == STATUS_SUCCESS:
            import binascii
            try:
                file_data = binascii.unhexlify(response['file_data_hex'])
                filename = response['filename']
                
                # Save to downloads/<username>/<game_name>/
                # We need game name, let's get it from treeview in main thread or just use filename
                # Ideally we should have passed game name to this thread.
                # For now, let's just use a generic folder or try to get name safely.
                # Actually, we can't access treeview safely from thread.
                # Let's just save to downloads/<username>/<filename_without_ext>/
                
                game_folder_name = os.path.splitext(filename)[0]
                save_dir = os.path.join("downloads", self.controller.username, game_folder_name)
                os.makedirs(save_dir, exist_ok=True)
                
                save_path = os.path.join(save_dir, filename)
                with open(save_path, "wb") as f:
                    f.write(file_data)
                    
                self.controller.after(0, lambda: messagebox.showinfo("Success", f"Game downloaded to {save_path}"))
            except Exception as e:
                self.controller.after(0, lambda: messagebox.showerror("Error", f"Failed to save game: {e}"))
        else:
            msg = response.get('message', 'Download failed') if response else "No response"
            self.controller.after(0, lambda: messagebox.showerror("Error", msg))
