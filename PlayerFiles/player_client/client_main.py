import tkinter as tk
from tkinter import messagebox
import socket
import sys
import os

# Add project root to path
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from player_client.protocol import *
from player_client.gui_auth import AuthFrame
from player_client.gui_store import StoreFrame
from player_client.gui_library import LibraryFrame

class PlayerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Game Store - Player Client")
        self.geometry("800x600")
        
        self.user_id = None
        self.username = None
        
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
        except ConnectionRefusedError:
            messagebox.showerror("Error", f"Could not connect to server at {HOST}:{PORT}")
            self.destroy()
            return

        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        
        self.frames = {}
        
        self.show_auth()

    def show_auth(self):
        self._clear_frames()
        frame = AuthFrame(self.container, self, self.sock)
        self.frames["AuthFrame"] = frame
        frame.pack(fill="both", expand=True)

    def show_store(self):
        self._clear_frames()
        frame = StoreFrame(self.container, self)
        self.frames["StoreFrame"] = frame
        frame.pack(fill="both", expand=True)

    def show_library(self):
        self._clear_frames()
        frame = LibraryFrame(self.container, self)
        self.frames["LibraryFrame"] = frame
        frame.pack(fill="both", expand=True)

    def _clear_frames(self):
        for frame in self.frames.values():
            frame.destroy()
        self.frames = {}

    def logout(self):
        self.user_id = None
        self.username = None
        self.show_auth()

    def on_closing(self):
        try:
            self.sock.close()
        except:
            pass
        self.destroy()

if __name__ == "__main__":
    app = PlayerApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
