import os
import binascii
from developer_client.protocol import *

class GameUploader:
    def __init__(self, sock, auth_client):
        self.sock = sock
        self.auth_client = auth_client

    def upload_game(self):
        if not self.auth_client.user_id:
            print("You must be logged in to upload a game.")
            return

        print("\n=== Upload New Game ===")
        name = input("Game Name: ")
        description = input("Description: ")
        game_type = input("Game Type (CLI/GUI): ")
        try:
            max_players = int(input("Max Players: "))
        except ValueError:
            print("Invalid number.")
            return

        file_path = input("Game File Path (e.g., games/my_game.py): ")
        if not os.path.exists(file_path):
            print("File does not exist.")
            return

        try:
            with open(file_path, "rb") as f:
                file_data = f.read()
            file_data_hex = binascii.hexlify(file_data).decode('utf-8')
        except Exception as e:
            print(f"Error reading file: {e}")
            return

        msg = {
            "command": CMD_UPLOAD_GAME,
            "payload": {
                "developer_id": self.auth_client.user_id,
                "name": name,
                "description": description,
                "game_type": game_type,
                "max_players": max_players,
                "file_name": os.path.basename(file_path),
                "file_data_hex": file_data_hex
            }
        }
        
        print("Uploading...")
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            print("Game uploaded successfully!")
        else:
            print(f"Upload failed: {response.get('message', 'Unknown error')}")

    def list_my_games(self):
        # For MVP, we just list all games and filter client side or server side?
        # The server has get_developer_games but we didn't expose a specific command for it yet in server_main.
        # Let's just use LIST_GAMES for now and filter, or add a new command.
        # Actually, let's just use LIST_GAMES and show all for now to keep it simple, 
        # or I can quickly add CMD_LIST_MY_GAMES.
        # Let's stick to the plan: MVP. LIST_GAMES is enough to verify.
        pass
