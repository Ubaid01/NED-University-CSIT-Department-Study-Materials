import socket
import threading

HOST = "127.0.0.1"
PORT = 5000

inventory = 5
inventory_lock = threading.Lock()

def handle_client(client_socket, address):
    global inventory
    print(f"Client connected: {address}")

    try:
        request = client_socket.recv(1024).decode().strip()
        if request == "BUY":
            # Lock protects the shared inventory
            with inventory_lock:
                if inventory > 0:
                    inventory -= 1

                    response = (f"Purchase successful! "
                                f"1 item purchased. "
                                f"Remaining stock: {inventory}")

                    print(f"{address} -> BUY accepted | "f"Remaining stock: {inventory}")

                else:
                    response = "Purchase rejected! Product is OUT OF STOCK."
                    print(f"{address} -> BUY rejected | "
                          f"Inventory: {inventory}")

            client_socket.send(response.encode())
        else:
            client_socket.send(b"Invalid request. Use BUY.")
    finally:
        client_socket.close()


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print(f"Server running on {HOST}:{PORT}")
print(f"Initial inventory: {inventory}")

while True:
    client_socket, address = server.accept()
    thread = threading.Thread(target=handle_client,args=(client_socket, address))
    thread.start()
