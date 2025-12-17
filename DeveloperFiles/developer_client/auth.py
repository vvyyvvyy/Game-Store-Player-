from developer_client.protocol import *

class AuthClient:
    def __init__(self, sock):
        self.sock = sock
        self.user_id = None
        self.username = None

    def login(self):
        print("\n=== Developer Login ===")
        username = input("Username: ")
        password = input("Password: ")
        
        msg = {
            "command": CMD_LOGIN,
            "payload": {
                "username": username,
                "password": password,
                "role": "developer"
            }
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            self.user_id = response['user_id']
            self.username = username
            print(f"Login successful! Welcome, {username}.")
            return True
        else:
            print(f"Login failed: {response.get('message', 'Unknown error')}")
            return False

    def register(self):
        print("\n=== Developer Registration ===")
        username = input("Username: ")
        password = input("Password: ")
        
        msg = {
            "command": CMD_REGISTER,
            "payload": {
                "username": username,
                "password": password,
                "role": "developer"
            }
        }
        send_msg(self.sock, msg)
        response = recv_msg(self.sock)
        
        if response and response['status'] == STATUS_SUCCESS:
            print("Registration successful! Please login.")
            return True
        else:
            print(f"Registration failed: {response.get('message', 'Unknown error')}")
            return False
