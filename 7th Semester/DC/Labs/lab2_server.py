import socket
from threading import Thread

HOST = "localhost"
PORT = 8000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.settimeout(1) # Set timeout so it periodically checks interrupts also, doesn't wait forever/block on accept().
server.bind((HOST, PORT))
server.listen()

print("Server Started...\nWaiting for clients...")

def handle_client(client, addr):
    print(f"Connected by {addr}")
    
    client.settimeout(1)
    try:
        while True: # Keep talking to this client.
            try:
                msg = client.recv(1024).decode()
            except socket.timeout:
                continue

            if not msg:
                break

            print(f"Message from Client {addr}: {msg}")
            # reply = input(">> ")
            # if reply.lower() == "quit":
            #     print("Server stopping...")
            #     raise KeyboardInterrupt

            client.sendall(msg.encode()) # Use this if want to send all of data even if large
            # client.send(msg.encode()) # Use this if want to send one by one
    except ConnectionResetError:
        print(f"Client {addr} disconnected.")
    finally:
        client.close()


try: 
    while True: # Keep accepting clients
        try:
            client, addr = server.accept()
        except socket.timeout:
            continue

        thread = Thread(target=handle_client, args=(client, addr)) # Create a thread for each client connection. (For non-blocking communication)
        thread.start()

except KeyboardInterrupt:
    print("\nServer stopped....")
finally:
    server.close()
    print("Socket closed.")
    