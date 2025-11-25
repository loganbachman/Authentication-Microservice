# Authentication Microservice

Register / Login microservice with ZeroMQ

This microservice will save user credentials, and allow login even after the client is closed. Users can:
- Register an account
- Login to their account

To run this microservice:
```bash
python3 -m venv myenv
pip install zmq
pip install bcrypt
```

In your first terminal run:
auth.py

In your second terminal run:
test_client.py

