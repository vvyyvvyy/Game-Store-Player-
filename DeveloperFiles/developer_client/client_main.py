import tkinter as tk
from tkinter import messagebox
import socket
import sys
import os

# Add project root to path
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from developer_client.protocol import *
from developer_client.gui_auth import AuthFrame
from developer_client.gui_uploader import UploadFrame
from developer_client.gui_manage import ManageGamesFrame

class DeveloperApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Game Store - Developer Client")
        self.geometry("600x500")
        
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

    def show_dashboard(self):
        self._clear_frames()
        frame = UploadFrame(self.container, self, self.sock)
        self.frames["UploadFrame"] = frame
        frame.pack(fill="both", expand=True)

    def show_manage(self):
        self._clear_frames()
        frame = ManageGamesFrame(self.container, self, self.sock)
        self.frames["ManageGamesFrame"] = frame
        frame.pack(fill="both", expand=True)
        
    def _clear_frames(self):
        for frame in self.frames.values():
            frame.destroy()
        self.frames = {}

    def logout(self):
        self.user_id = None
        self.username = None
        if "UploadFrame" in self.frames:
            self.frames["UploadFrame"].pack_forget()
        self.show_auth()

    def on_closing(self):
        try:
            self.sock.close()
        except:
            pass
        self.destroy()

if __name__ == "__main__":
    app = DeveloperApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
