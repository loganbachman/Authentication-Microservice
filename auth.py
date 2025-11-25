import zmq
import sqlite3
import bcrypt
import json
from datetime import datetime

def initialize_db():
    # Connect to SQL lite
    connection = sqlite3.connect('users.db')
    cursor = connection.cursor()
    # Create user table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # End database connection
    connection.commit()
    connection.close()



def register(payload):
    try:
        username = payload.get('username')
        password = payload.get('password')
        # Error handling if payload doesn't contain user or password
        if not username or not password:
            return {'success': False, 'error': 'Username and password is required'}
        
        # Hash password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Connect to database
        connection = sqlite3.connect('users.db')
        cursor = connection.cursor()
        
        try:
            # Create user in database
            cursor.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                (username, password_hash)
            )
            # End database connection & save user_id
            connection.commit()
            user_id = cursor.lastrowid
            connection.close()
            
            return {
                'success': True,
                'message': "User successfully registered",
                'user_id': user_id
            }
            
        # If username exists, throw error
        except sqlite3.IntegrityError:
            connection.close()
            return {'success': False, 'error': 'Username already exists'}
    
    except Exception as e:
        return {'euccess': False, 'error': str(e)}
    
    
    
def login(payload):
    try:
        username = payload.get('username')
        password = payload.get('password')
        # Error handling if payload doesn't contain user or password
        if not username or not password:
            return {'success': False, 'error': 'Username and password is required'}
    
        # Get user from database
        connection = sqlite3.connect('users.db')
        cursor = connection.cursor()
        cursor.execute(
            'SELECT id, username, password_hash FROM users WHERE username = ?',
            (username,)
        )
        user = cursor.fetchone()
        connection.close()
    
        if not user:
           return {'success': False, 'error': 'Invalid username or password'}

        # Get user info from response
        user_id, username, password_hash = user

        # Unhash password to check if its correct
        if bcrypt.checkpw(password.encode('utf-8'), password_hash):
            return {
                'success': True,
                'message': 'User successfully logged in',
                'user_id': user_id,
                'username': username
            }
        else:
            return {'success': False, 'error': 'Invalid username or password'}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}
    
    
    
def main():
    
    initialize_db()
    
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:5555")
    
    while True:
        # Receive message (action, payload)
        message = socket.recv_multipart()
        
        action = message[0].decode('utf-8')
        payload = json.loads(message[1].decode('utf-8'))
        
        if action == 'register':
            response = register(payload)
        elif action == 'login':
            response = login(payload)
        else:
            response = {'success': False}
        
        socket.send_json(response)

if __name__ == "__main__":
    main()
    
    
        