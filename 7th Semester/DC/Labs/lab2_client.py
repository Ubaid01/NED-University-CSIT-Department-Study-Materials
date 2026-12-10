# from lab2_server import HOST, PORT # It executes entire file, so
import socket

HOST = "localhost"
PORT = 8000
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

try:
    while True:
        msg = input("Enter message: ")
        client.send(msg.encode())
        reply = client.recv(1024).decode()
        print(f"Message from Server: {reply}")
except KeyboardInterrupt:
    print("\nClient stopped...")
    
client.close()