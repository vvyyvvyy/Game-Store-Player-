
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import socket
import json
import struct
import threading
import sys
import argparse
import time

# We need the protocol. Ideally we import from player_client, but we might be running independently.
# Assuming proper PYTHONPATH or structure.
try:
    from player_client.protocol import *
except ImportError:
    # If running from downloads/..., try adding root to path
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        from player_client.protocol import *
    except ImportError:
        # Fallback for standalone dev
        HOST = 'linux1.cs.nycu.edu.tw'
        PORT = 8888
        CMD_CREATE_ROOM = "CREATE_ROOM"
        CMD_JOIN_ROOM = "JOIN_ROOM"
        CMD_GAME_ACTION = "GAME_ACTION"
        CMD_GET_GAME_STATE = "GET_GAME_STATE"
        STATUS_SUCCESS = "SUCCESS"
        
        def send_msg(sock, msg_dict):
            msg_json = json.dumps(msg_dict).encode('utf-8')
            msg_len = len(msg_json)
            header = struct.pack('!I', msg_len)
            sock.sendall(header + msg_json)

        def recv_msg(sock):
            def recv_all(sock, n):
                data = b''
                while len(data) < n:
                    packet = sock.recv(n - len(data))
                    if not packet: return None
                    data += packet
                return data
            try:
                header = recv_all(sock, 4)
                if not header: return None
                msg_len = struct.unpack('!I', header)[0]
                msg_json = recv_all(sock, msg_len)
                if not msg_json: return None
                return json.loads(msg_json.decode('utf-8'))
            except: return None

class TicTacToeApp:
    def __init__(self, player_id, username):
        self.player_id = int(player_id)
        self.username = username
        self.room_id = None
        self.sock = None
        self.game_over = False
        
        self.root = tk.Tk()
        self.root.title(f"TicTacToe - {username}")
        self.root.geometry("300x400")
        
        self.setup_ui()
        self.connect()
        
    def setup_ui(self):
        # Header
        frame_top = tk.Frame(self.root)
        frame_top.pack(fill="x", pady=5)
        self.lbl_status = tk.Label(frame_top, text="Connecting...", font=("Arial", 10))
        self.lbl_status.pack()
        
        # Menu
        frame_menu = tk.Frame(self.root)
        frame_menu.pack(pady=5)
        tk.Button(frame_menu, text="Create Room", command=self.create_room).pack(side="left", padx=5)
        tk.Button(frame_menu, text="Join Room", command=self.join_room_dialog).pack(side="left", padx=5)
        
        # Board
        frame_board = tk.Frame(self.root)
        frame_board.pack(pady=10)
        
        self.buttons = []
        for i in range(9):
            btn = tk.Button(frame_board, text="", font=("Arial", 20, "bold"), width=3, height=1,
                            command=lambda pos=i: self.make_move(pos))
            btn.grid(row=i//3, column=i%3, padx=2, pady=2)
            self.buttons.append(btn)
            
        self.lbl_info = tk.Label(self.root, text="", font=("Arial", 10), fg="blue")
        self.lbl_info.pack(pady=10)

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            self.lbl_status.config(text="Connected to Server", fg="green")
            # Start polling thread
            threading.Thread(target=self.poll_state, daemon=True).start()
        except Exception as e:
            self.lbl_status.config(text=f"Connection Failed: {e}", fg="red")

    def create_room(self):
        msg = {
            "command": CMD_CREATE_ROOM,
            "payload": {"game_type": "TicTacToe", "player_id": self.player_id}
        }
        send_msg(self.sock, msg)
        resp = recv_msg(self.sock)
        if resp and resp.get('status') == STATUS_SUCCESS:
            self.room_id = resp['room_id']
            messagebox.showinfo("Room Created", f"Room ID: {self.room_id}\nShare this with friend!")
            self.root.title(f"TicTacToe - Room: {self.room_id}")
        else:
            messagebox.showerror("Error", resp.get('message', 'Failed'))

    def join_room_dialog(self):
        room_id = simpledialog.askstring("Join Room", "Enter Room ID:")
        if room_id:
            msg = {
                "command": CMD_JOIN_ROOM,
                "payload": {"room_id": room_id, "player_id": self.player_id}
            }
            send_msg(self.sock, msg)
            resp = recv_msg(self.sock)
            if resp and resp.get('status') == STATUS_SUCCESS:
                self.room_id = room_id
                self.root.title(f"TicTacToe - Room: {self.room_id}")
                messagebox.showinfo("Success", "Joined Room!")
            else:
                messagebox.showerror("Error", resp.get('message', 'Failed'))

    def make_move(self, position):
        if not self.room_id:
            messagebox.showwarning("Warning", "Join/Create a room first")
            return
            
        msg = {
            "command": CMD_GAME_ACTION,
            "payload": {
                "room_id": self.room_id,
                "player_id": self.player_id,
                "action": {"type": "MOVE", "position": position}
            }
        }
        send_msg(self.sock, msg)
        # Verify immediate response (success/fail)
        resp = recv_msg(self.sock)
        if resp and resp.get('status') != STATUS_SUCCESS:
            messagebox.showerror("Error", resp.get('message', 'Move invalid'))

    def poll_state(self):
        while True:
            if self.room_id and self.sock:
                try:
                    msg = {
                        "command": CMD_GET_GAME_STATE,
                        "payload": {"room_id": self.room_id, "player_id": self.player_id}
                    }
                    send_msg(self.sock, msg)
                    resp = recv_msg(self.sock) # This is synchronous and blocking on Main Server request/response
                    
                    if resp and resp.get('status') == STATUS_SUCCESS:
                        state = resp['state']
                        self.root.after(0, self.update_ui, state)
                    else:
                        # Maybe room closed or error
                        pass
                except:
                    break
            time.sleep(1) # Poll every second

    def update_ui(self, state):
        board = state.get('board', [""]*9)
        for i, val in enumerate(board):
            self.buttons[i].config(text=val)
            
        winner = state.get('winner')
        current_turn = state.get('current_turn')
        
        if winner:
            if not self.game_over:
                self.game_over = True
                msg = "Draw!" if winner == "DRAW" else f"Winner: {'You' if winner == self.player_id else 'Opponent'}!"
                messagebox.showinfo("Game Over", msg)
                self.lbl_info.config(text=msg)
        else:
            self.game_over = False
            if current_turn == self.player_id:
                self.lbl_info.config(text="Your Turn", fg="green")
            else:
                self.lbl_info.config(text="Opponent's Turn", fg="red")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--player_id", required=True)
    parser.add_argument("--username", required=True)
    args = parser.parse_args()
    
    app = TicTacToeApp(args.player_id, args.username)
    app.root.mainloop()
