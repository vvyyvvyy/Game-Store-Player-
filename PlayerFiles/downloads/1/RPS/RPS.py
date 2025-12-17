
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import socket
import json
import struct
import threading
import sys
import argparse
import time

try:
    from player_client.protocol import *
except ImportError:
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        from player_client.protocol import *
    except ImportError:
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

class RPSApp:
    def __init__(self, player_id, username):
        self.player_id = int(player_id)
        self.username = username
        self.room_id = None
        self.sock = None
        
        self.root = tk.Tk()
        self.root.title(f"RPS - {username}")
        self.root.geometry("300x300")
        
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
        
        # Game Area
        self.frame_game = tk.Frame(self.root)
        self.frame_game.pack(pady=20, fill="both", expand=True)
        
        tk.Label(self.frame_game, text="Choose your move:", font=("Arial", 12)).pack(pady=5)
        
        btn_frame = tk.Frame(self.frame_game)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="ROCK", command=lambda: self.make_move("ROCK"), width=10).pack(side="left", padx=5)
        tk.Button(btn_frame, text="PAPER", command=lambda: self.make_move("PAPER"), width=10).pack(side="left", padx=5)
        tk.Button(btn_frame, text="SCISSORS", command=lambda: self.make_move("SCISSORS"), width=10).pack(side="left", padx=5)
        
        self.lbl_result = tk.Label(self.frame_game, text="", font=("Arial", 14, "bold"), fg="blue")
        self.lbl_result.pack(pady=20)
        
        tk.Button(self.frame_game, text="Play Again (Reset)", command=self.reset_game).pack(pady=5)

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            self.lbl_status.config(text="Connected to Server", fg="green")
            threading.Thread(target=self.poll_state, daemon=True).start()
        except Exception as e:
            self.lbl_status.config(text=f"Connection Failed: {e}", fg="red")

    def create_room(self):
        msg = {"command": CMD_CREATE_ROOM, "payload": {"game_type": "RPS", "player_id": self.player_id}}
        send_msg(self.sock, msg)
        resp = recv_msg(self.sock)
        if resp and resp.get('status') == STATUS_SUCCESS:
            self.room_id = resp['room_id']
            messagebox.showinfo("Room Created", f"Room ID: {self.room_id}\nShare with friend!")
            self.root.title(f"RPS - Room: {self.room_id}")
        else:
            messagebox.showerror("Error", resp.get('message', 'Failed'))

    def join_room_dialog(self):
        room_id = simpledialog.askstring("Join Room", "Enter Room ID:")
        if room_id:
            msg = {"command": CMD_JOIN_ROOM, "payload": {"room_id": room_id, "player_id": self.player_id}}
            send_msg(self.sock, msg)
            resp = recv_msg(self.sock)
            if resp and resp.get('status') == STATUS_SUCCESS:
                self.room_id = room_id
                self.root.title(f"RPS - Room: {self.room_id}")
                messagebox.showinfo("Success", "Joined Room!")
            else:
                messagebox.showerror("Error", resp.get('message', 'Failed'))

    def make_move(self, move):
        if not self.room_id:
            messagebox.showwarning("Warning", "Join/Create a room first")
            return
            
        msg = {
            "command": CMD_GAME_ACTION,
            "payload": {
                "room_id": self.room_id, 
                "player_id": self.player_id, 
                "action": {"type": "MOVE", "move": move}
            }
        }
        send_msg(self.sock, msg)
        resp = recv_msg(self.sock)
        if resp and resp.get('status') == STATUS_SUCCESS:
            self.lbl_result.config(text=f"You picked {move}. Waiting...", fg="orange")
        else:
            messagebox.showerror("Error", resp.get('message', 'Move failed'))

    def reset_game(self):
        if not self.room_id: return
        msg = {
            "command": CMD_GAME_ACTION,
            "payload": {
                "room_id": self.room_id, 
                "player_id": self.player_id, 
                "action": {"type": "RESET"}
            }
        }
        send_msg(self.sock, msg)
        recv_msg(self.sock)

    def poll_state(self):
        while True:
            if self.room_id and self.sock:
                try:
                    msg = {
                        "command": CMD_GET_GAME_STATE,
                        "payload": {"room_id": self.room_id, "player_id": self.player_id}
                    }
                    send_msg(self.sock, msg)
                    resp = recv_msg(self.sock)
                    
                    if resp and resp.get('status') == STATUS_SUCCESS:
                        self.root.after(0, self.update_ui, resp['state'])
                except:
                    break
            time.sleep(1)

    def update_ui(self, state):
        moves = state.get('moves', {})
        round_winner = state.get('round_winner')
        
        my_move = moves.get(str(self.player_id))
        
        if round_winner:
            text = ""
            if round_winner == "DRAW":
                text = "It's a DRAW!"
                color = "gray"
            elif round_winner == self.player_id:
                text = "YOU WIN!"
                color = "green"
            else:
                text = "YOU LOSE!"
                color = "red"
            
            # Show opponent move if available logic (but we hid it in server)
            # Actually server hides it UNTIL round end? No, server logic:
            # "moves": visible_moves if len(self.moves) == 2 else ...
            # So if round_winner is set, moves should be fully populated? 
            # Wait, IDs in JSON are strings. `self.player_id` is int.
            # `moves.get(str(self.player_id))` needs string key.
            # Server returns dict with keys as they were stored? Python keys are consistent but JSON converts keys to strings.
            # The server stored integer player_ids? `auth` returns user_id (int).
            # So JSON will stringify them.
            
            # Opponent move
            opp_move = "Unknown"
            for pid, m in moves.items():
                if str(pid) != str(self.player_id):
                    opp_move = m
            
            self.lbl_result.config(text=f"{text}\nOpponent pick: {opp_move}", fg=color)
        else:
            if my_move == "COMMITTED" or (my_move and my_move != "COMMITTED"): # If I moved
                # Check status of opponent
                opp_status = "Waiting..."
                count = 0
                for pid, m in moves.items():
                    if m == "COMMITTED" or m: count += 1
                
                if count == 2:
                    pass # Should have winner
                elif count == 1 and my_move: 
                     self.lbl_result.config(text="Waiting for opponent...", fg="orange")
                else: 
                     self.lbl_result.config(text="Make your move!", fg="black")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--player_id", required=True)
    parser.add_argument("--username", required=True)
    args = parser.parse_args()
    
    app = RPSApp(args.player_id, args.username)
    app.root.mainloop()
