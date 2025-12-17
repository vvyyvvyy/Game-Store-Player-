import json
import struct
import socket

# Constants
PORT = 8888
HOST = 'linux1.cs.nycu.edu.tw'
HEADER_SIZE = 4

# Command Constants
CMD_LOGIN = "LOGIN"
CMD_REGISTER = "REGISTER"
CMD_LOGOUT = "LOGOUT"
CMD_UPLOAD_GAME = "UPLOAD_GAME"
CMD_LIST_GAMES = "LIST_GAMES"
CMD_GAME_DETAILS = "GAME_DETAILS"
CMD_UPDATE_GAME = "UPDATE_GAME"
CMD_DELETE_GAME = "DELETE_GAME"
CMD_DOWNLOAD_GAME = "DOWNLOAD_GAME"
CMD_CREATE_ROOM = "CREATE_ROOM"
CMD_LIST_ROOMS = "LIST_ROOMS"
CMD_DOWNLOAD_GAME = "DOWNLOAD_GAME"
CMD_RATE_GAME = "RATE_GAME"
CMD_GET_REVIEWS = "GET_REVIEWS"

# Multiplayer Game Commands
CMD_CREATE_ROOM = "CREATE_ROOM"
CMD_JOIN_ROOM = "JOIN_ROOM"
CMD_LEAVE_ROOM = "LEAVE_ROOM"
CMD_GAME_ACTION = "GAME_ACTION"
CMD_GET_GAME_STATE = "GET_GAME_STATE"
CMD_LIST_MY_GAMES = "LIST_MY_GAMES"

# Response Status
STATUS_SUCCESS = "SUCCESS"
STATUS_ERROR = "ERROR"

def send_msg(sock, msg_dict):
    """
    Sends a JSON message with a length prefix.
    """
    msg_json = json.dumps(msg_dict).encode('utf-8')
    msg_len = len(msg_json)
    header = struct.pack('!I', msg_len)
    sock.sendall(header + msg_json)

def recv_msg(sock):
    """
    Receives a length-prefixed JSON message.
    Returns the parsed dictionary or None if connection closed.
    """
    try:
        header = recv_all(sock, HEADER_SIZE)
        if not header:
            return None
        msg_len = struct.unpack('!I', header)[0]
        msg_json = recv_all(sock, msg_len)
        if not msg_json:
            return None
        return json.loads(msg_json.decode('utf-8'))
    except Exception as e:
        print(f"Error receiving message: {e}")
        return None

def recv_all(sock, n):
    """
    Helper to receive exactly n bytes.
    """
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data
