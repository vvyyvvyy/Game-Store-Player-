import os
import binascii
from player_client.protocol import *

DOWNLOADS_DIR = "downloads"

class StoreBrowser:
    def __init__(self, sock, auth_client):
        self.sock = sock
        self.auth_client = auth_client

    def list_games(self):
        msg = {
            "command": CMD_LIST_GAMES,
            "payload": {}
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            games = response['games']
            print("\n=== Game Store ===")
            print(f"{'ID':<5} {'Name':<20} {'Type':<10} {'Rating':<10}")
            print("-" * 50)
            for game in games:
                rating = f"{game['avg_rating']:.1f}" if game['avg_rating'] else "N/A"
                print(f"{game['id']:<5} {game['name']:<20} {game['game_type']:<10} {rating:<10}")
            return games
        else:
            print("Failed to retrieve game list.")
            return []

    def view_game_details(self):
        game_id = input("Enter Game ID: ")
        try:
            game_id = int(game_id)
        except ValueError:
            print("Invalid ID.")
            return

        msg = {
            "command": CMD_GAME_DETAILS,
            "payload": {"game_id": game_id}
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            data = response['data']
            game = data['game']
            version = data['latest_version']
            
            print(f"\n=== {game['name']} ===")
            print(f"Description: {game['description']}")
            print(f"Developer: {game['developer_name']}")
            print(f"Type: {game['game_type']}")
            print(f"Max Players: {game['max_players']}")
            if version:
                print(f"Latest Version: {version['version']} (Uploaded: {version['upload_time']})")
            else:
                print("No version available.")
            
            action = input("\n1. Download\n2. Back\nSelect: ")
            if action == '1':
                self.download_game(game_id, game['name'])
        else:
            print(f"Error: {response.get('message', 'Game not found')}")

    def download_game(self, game_id, game_name):
        msg = {
            "command": CMD_DOWNLOAD_GAME,
            "payload": {"game_id": game_id}
        }
        print("Downloading...")
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            try:
                file_data = binascii.unhexlify(response['file_data_hex'])
                filename = response['filename']
                
                # Save to downloads/<PlayerName>/<game_name>/
                player_dir = os.path.join(DOWNLOADS_DIR, self.auth_client.username, game_name)
                os.makedirs(player_dir, exist_ok=True)
                file_path = os.path.join(player_dir, filename)
                
                with open(file_path, "wb") as f:
                    f.write(file_data)
                    
                print(f"Download successful! Saved to {file_path}")
            except Exception as e:
                print(f"Error saving file: {e}")
        else:
            print(f"Download failed: {response.get('message', 'Unknown error')}")
