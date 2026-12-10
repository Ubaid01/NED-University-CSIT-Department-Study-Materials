import socket
import threading

HOST = "127.0.0.1"
PORT = 5000
NUM_CLIENTS = 10

def buy_product(client_number):
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((HOST, PORT))
        client.send(b"BUY")

        response = client.recv(1024).decode()
        print(f"Client {client_number}: {response}")
        client.close()
    except Exception as e:
        print(f"Client {client_number} error: {e}")

threads = []
for i in range(1, NUM_CLIENTS + 1):
    thread = threading.Thread(target=buy_product,args=(i,))
    threads.append(thread)
    thread.start()

for thread in threads:
    thread.join()

print("\nAll clients completed.")
