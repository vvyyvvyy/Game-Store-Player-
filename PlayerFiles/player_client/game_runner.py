import os
import subprocess
import sys

DOWNLOADS_DIR = "downloads"

class GameRunner:
    def __init__(self, auth_client):
        self.auth_client = auth_client

    def play_game(self):
        # List downloaded games
        player_dir = os.path.join(DOWNLOADS_DIR, self.auth_client.username)
        if not os.path.exists(player_dir):
            print("No games downloaded yet.")
            return

        games = [d for d in os.listdir(player_dir) if os.path.isdir(os.path.join(player_dir, d))]
        if not games:
            print("No games downloaded yet.")
            return

        print("\n=== My Games ===")
        for idx, game in enumerate(games):
            print(f"{idx+1}. {game}")

        choice = input("Select a game to play: ")
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(games):
                game_name = games[idx]
                self._launch_game(game_name)
            else:
                print("Invalid selection.")
        except ValueError:
            print("Invalid input.")

    def _launch_game(self, game_name):
        game_dir = os.path.join(DOWNLOADS_DIR, self.auth_client.username, game_name)
        # Find the python file to run. For now assume it's the only .py file or same name as game
        # But in upload we just saved the file.
        # Let's look for any .py file.
        files = [f for f in os.listdir(game_dir) if f.endswith('.py')]
        if not files:
            print("No executable game file found.")
            return
        
        # Pick the first one or try to match game name
        script_path = os.path.join(game_dir, files[0])
        print(f"Launching {game_name}...")
        
        try:
            # Run in a separate process
            subprocess.run([sys.executable, script_path], check=True)
        except Exception as e:
            print(f"Error running game: {e}")
