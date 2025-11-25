import zmq
import json

# Connect to ZeroMQ
context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5555")

# Register
register_message = [
    b"register",
    json.dumps({
        'username': 'testuser1',
        'password': 'securepass123'
    }).encode('utf-8')
]

# Login
login_message = [
    b"login",
    json.dumps({
        'username': 'testuser1',
        'password': 'securepass123'
    }).encode('utf-8')
]

# Send messages and print response
socket.send_multipart(register_message)
register_response = socket.recv_json()
print(register_response)

socket.send_multipart(login_message)
login_response = socket.recv_json()
print(login_response)