
import socket
import threading
import time


# Server configuration
HOST = "127.0.0.1"
PORT = 5000

# Store ping start time
start_time = [0]


# Receive messages from server
def receive_messages(reader):

    try:

        while True:

            message = reader.readline()

            if not message:
                print("\nDisconnected from server.")
                break

            message = message.strip()

            # Display response time
            if message == "PONG":

                end_time = time.perf_counter()

                response_time = (
                    end_time - start_time[0]
                ) * 1000

                print(
                    f"\nResponse Time: "
                    f"{response_time:.2f} ms"
                )

            else:
                print("\n" + message)

    except OSError:
        print("\nConnection closed.")


# Create client socket
client_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

reader = None

try:

    # Connect to server
    client_socket.connect((HOST, PORT))

    reader = client_socket.makefile(
        "r",
        encoding="utf-8"
    )

    print("Connected to chat server.")

    # Exercise 2: Username login
    username = input("Enter your username: ").strip()

    client_socket.sendall(
        (username + "\n").encode("utf-8")
    )

    # Receive login response
    response = reader.readline().strip()

    if not response.startswith("OK:"):

        print(response)
        raise SystemExit

    print(response)

    # Start receiving messages in another thread
    receive_thread = threading.Thread(
        target=receive_messages,
        args=(reader,),
        daemon=True
    )

    receive_thread.start()

    # Display available commands
    print("\n========== CHAT COMMANDS ==========")

    print("/users                 - Show online users")
    print("/msg username message  - Send private message")
    print("/ping                  - Measure response time")
    print("/exit                  - Leave the chat")

    print("Type any other message to broadcast it.")

    print("===================================\n")

    # Send messages
    while True:

        message = input()

        if not message.strip():
            continue

        if message == "/ping":

            start_time[0] = time.perf_counter()

        client_socket.sendall(
            (message + "\n").encode("utf-8")
        )

        if message == "/exit":
            print("Leaving chat...")
            break

except ConnectionRefusedError:

    print(
        "Could not connect. "
        "Make sure the server is running."
    )

except KeyboardInterrupt:

    print("\nClosing client...")

except OSError as error:

    print(f"Connection error: {error}")

finally:

    try:
        client_socket.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass

    client_socket.close()
