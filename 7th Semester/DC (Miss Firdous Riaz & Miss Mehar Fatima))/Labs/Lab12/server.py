
import socket
import threading
import os
from datetime import datetime


# Server configuration
HOST = "127.0.0.1"
PORT = 5000

# Connected users:
# username -> socket and lock
clients = {}

clients_lock = threading.Lock()
history_lock = threading.Lock()

server_socket = None


# Send a message safely to one client
def send_message(client_socket, message, lock):
    try:
        with lock:
            client_socket.sendall(
                (message + "\n").encode("utf-8")
            )
        return True

    except OSError:
        return False


# Save messages in chat_history.txt
def save_history(message):
    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with history_lock:
        with open(
            "chat_history.txt",
            "a",
            encoding="utf-8"
        ) as file:
            file.write(f"[{timestamp}] {message}\n")


# Broadcast a message to all connected users
def broadcast(message):
    with clients_lock:
        user_list = list(clients.values())

    for user in user_list:
        send_message(
            user["socket"],
            message,
            user["lock"]
        )


# Handle each connected client
def handle_client(client_socket, address):

    username = None
    reader = client_socket.makefile(
        "r",
        encoding="utf-8"
    )

    try:
        # Exercise 2: Username login
        username = reader.readline().strip()

        if (
            not username
            or len(username) > 20
            or any(character.isspace() for character in username)
            or username.startswith("/")
        ):
            client_socket.sendall(
                b"ERROR: Username must be 1-20 characters, "
                b"with no spaces or starting slash.\n"
            )
            return

        # Check whether username already exists
        with clients_lock:

            if username in clients:
                client_socket.sendall(
                    b"ERROR: Username already taken.\n"
                )
                return

            clients[username] = {
                "socket": client_socket,
                "lock": threading.Lock()
            }

            user_lock = clients[username]["lock"]

        send_message(
            client_socket,
            f"OK: Welcome {username}! You are connected.",
            user_lock
        )

        print(f"{username} connected from {address}")

        broadcast(
            f"SERVER: {username} joined the chat."
        )

        # Receive messages continuously
        while True:

            message = reader.readline()

            if not message:
                break

            message = message.strip()

            if not message:
                continue

            # Exercise 6: Graceful disconnection
            if message == "/exit":
                break

            # Exercise 4: Display online users
            elif message == "/users":

                with clients_lock:
                    usernames = list(clients.keys())

                user_text = ", ".join(usernames)

                send_message(
                    client_socket,
                    f"ONLINE USERS: {user_text}",
                    user_lock
                )

            # Response-time testing
            elif message == "/ping":

                send_message(
                    client_socket,
                    "PONG",
                    user_lock
                )

            # Exercise 3: Private messaging
            elif message.startswith("/msg "):

                parts = message.split(" ", 2)

                if len(parts) < 3 or not parts[2].strip():

                    send_message(
                        client_socket,
                        "Usage: /msg username message",
                        user_lock
                    )
                    continue

                recipient = parts[1]
                private_message = parts[2]

                with clients_lock:
                    recipient_data = clients.get(recipient)

                if recipient_data is None:

                    send_message(
                        client_socket,
                        f"SERVER: {recipient} is not online.",
                        user_lock
                    )

                else:

                    private_text = (
                        f"[PRIVATE] {username}: "
                        f"{private_message}"
                    )

                    send_message(
                        recipient_data["socket"],
                        private_text,
                        recipient_data["lock"]
                    )

                    send_message(
                        client_socket,
                        f"[PRIVATE to {recipient}] "
                        f"{private_message}",
                        user_lock
                    )

                    # Exercise 5: Save private messages
                    save_history(
                        f"PRIVATE: {username} -> "
                        f"{recipient}: {private_message}"
                    )

            # Public message: broadcast to everyone
            else:

                chat_message = f"{username}: {message}"

                print(chat_message)

                broadcast(chat_message)

                # Exercise 5: Save public messages
                save_history(chat_message)

    except Exception as error:
        print(f"Error with {username}: {error}")

    finally:

        # Exercise 6: Remove disconnected user
        if username is not None:

            with clients_lock:

                if (
                    username in clients
                    and clients[username]["socket"] is client_socket
                ):
                    del clients[username]
                    disconnected = True

                else:
                    disconnected = False

            if disconnected:

                print(f"{username} disconnected.")

                broadcast(
                    f"SERVER: {username} left the chat."
                )

        try:
            reader.close()
        except OSError:
            pass

        try:
            client_socket.close()
        except OSError:
            pass


# Main server program
def start_server():

    global server_socket

    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server_socket.bind((HOST, PORT))
    server_socket.listen()

    print(f"Server is running on {HOST}:{PORT}")
    print(f"Server PID: {os.getpid()}")
    print("Waiting for clients...")

    try:

        while True:

            client_socket, address = server_socket.accept()

            print(f"New connection from {address}")

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, address),
                daemon=True
            )

            client_thread.start()

    except KeyboardInterrupt:
        print("\nServer shutting down...")

    finally:

        # Close all connected client sockets
        with clients_lock:
            active_clients = list(clients.values())
            clients.clear()

        for user in active_clients:
            try:
                user["socket"].shutdown(socket.SHUT_RDWR)
                user["socket"].close()
            except OSError:
                pass

        server_socket.close()

        print("Server closed.")


if __name__ == "__main__":
    start_server()

import socket
import threading
import time

HOST = "127.0.0.1"
PORT = 5000


inventory = 5

inventory_lock = threading.Lock()


def handle_client(client_socket, address):
    global inventory
    try:
        request = client_socket.recv(1024).decode()

        if request == "BUY":

            with inventory_lock:

                print("Address entered critical section")

                print(
                    "Address checked stock: {inventory}"
                )

                time.sleep(0.5)

                if inventory > 0:

                    inventory -= 1
                    print(
                        "Address purchase successful. "
                        "Remaining stock: 5"
                    )
                    response = "Purchase successful"
                else:
                    print(
                        "Address purchase rejected. "


                        "Stock unavailable"
                    )
                    response = "Purchase rejected - Out of stock"

            client_socket.send(response.encode())

        else:
            client_socket.send(
                b"Invalid request"
            )

    except Exception as e:
        print("Error handling client")

    finally:
        client_socket.close()

    # Create server socket


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST, PORT))
server.listen(3)

print("Server started...")
print("Inventory:", inventory)
print("Waiting for clients...\n")

while True:
    try:
        client_socket, address = server.accept()

        # Create a thread for every client
        thread = threading.Thread(
            target=handle_client,
            args=(client_socket, address)
        )
        thread.start()

    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.close()
        break

    except Exception as e:
        print("Server error:", e)

import socket
import sys

HOST = "127.0.0.1"
PORT = 5000

try:
    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )
    client.connect((HOST, PORT))
    client.send(b"BUY")
    response = client.recv(1024).decode()
    print("Server response: ", response)
    client.close()

except ConnectionRefusedError:
    print("Error: Server is not running")

except Exception as e:
    print("Client error: ", e)
