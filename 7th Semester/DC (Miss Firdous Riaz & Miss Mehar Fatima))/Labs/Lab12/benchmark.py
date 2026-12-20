
import socket
import threading
import time
import psutil
import queue
import os


# Server configuration
HOST = "127.0.0.1"
PORT = 5000

# Number of clients to test
CLIENT_COUNTS = [2, 5, 10, 20]

# Ping requests from each client
PINGS_PER_CLIENT = 10


# Receive messages from server
def receive_messages(reader, response_queue):

    try:

        while True:

            message = reader.readline()

            if not message:
                break

            message = message.strip()

            if message == "PONG":
                response_queue.put(time.perf_counter())

    except OSError:
        pass


# Create a benchmark client
def create_client(number, total_clients):

    client_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    client_socket.connect((HOST, PORT))

    reader = client_socket.makefile(
        "r",
        encoding="utf-8"
    )

    username = (
        f"B{os.getpid() % 10000}_{total_clients}_{number}"
    )

    client_socket.sendall(
        (username + "\n").encode("utf-8")
    )

    response = reader.readline().strip()

    if not response.startswith("OK:"):
        client_socket.close()
        raise Exception(f"Login failed: {response}")

    response_queue = queue.Queue()

    receiver = threading.Thread(
        target=receive_messages,
        args=(reader, response_queue),
        daemon=True
    )

    receiver.start()

    return client_socket, reader, response_queue


# Monitor server CPU and memory
def monitor_resources(server_process, stop_event, results):

    cpu_samples = []
    memory_samples = []

    # Initialize CPU measurement
    server_process.cpu_percent(interval=None)

    while not stop_event.is_set():

        time.sleep(0.2)

        try:

            cpu = server_process.cpu_percent(interval=None)

            memory = (
                server_process.memory_info().rss
                / (1024 * 1024)
            )

            cpu_samples.append(cpu)
            memory_samples.append(memory)

        except psutil.Error:
            break

    results["cpu"] = (
        sum(cpu_samples) / len(cpu_samples)
        if cpu_samples else 0
    )

    results["memory"] = (
        max(memory_samples)
        if memory_samples else 0
    )


# Test one client group
def run_benchmark(number_of_clients, server_process):

    clients = []
    response_times = []

    stop_event = threading.Event()
    resource_results = {}

    print(
        f"\nStarting test with "
        f"{number_of_clients} clients..."
    )

    monitor_thread = None

    try:

        # Connect all clients
        for i in range(number_of_clients):

            client = create_client(
                i + 1,
                number_of_clients
            )

            clients.append(client)

        # Allow clients to finish connecting
        time.sleep(1)

        # Start resource monitoring
        monitor_thread = threading.Thread(
            target=monitor_resources,
            args=(
                server_process,
                stop_event,
                resource_results
            )
        )

        monitor_thread.start()

        # Send ping requests from all clients
        for ping_number in range(PINGS_PER_CLIENT):

            for (
                client_socket,
                reader,
                response_queue
            ) in clients:

                start_time = time.perf_counter()

                client_socket.sendall(b"/ping\n")

                try:

                    end_time = response_queue.get(
                        timeout=5
                    )

                    response_time = (
                        end_time - start_time
                    ) * 1000

                    response_times.append(response_time)

                except queue.Empty:

                    print("Warning: Ping timed out.")

        # Allow final resource samples
        time.sleep(0.5)

        stop_event.set()
        monitor_thread.join()

        # Calculate average response time
        average_response = (
            sum(response_times) / len(response_times)
            if response_times else 0
        )

        return (
            average_response,
            resource_results["cpu"],
            resource_results["memory"]
        )

    finally:

        stop_event.set()

        if monitor_thread is not None:
            monitor_thread.join()

        # Disconnect all test clients
        for client_socket, reader, response_queue in clients:

            try:
                client_socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

            try:
                client_socket.close()
                reader.close()
            except OSError:
                pass

        # Allow server to remove disconnected users
        time.sleep(1)


# Main benchmark program
print("=" * 65)
print("DISTRIBUTED CHAT APPLICATION")
print("PERFORMANCE BENCHMARK - EXERCISE 1")
print("=" * 65)

try:

    server_pid = int(
        input("Enter the Server PID: ")
    )

    server_process = psutil.Process(server_pid)

    if not server_process.is_running():
        raise Exception("Server is not running.")

except Exception as error:

    print(f"Unable to access server: {error}")
    raise SystemExit


results = []

# Test 2, 5, 10 and 20 clients
for number in CLIENT_COUNTS:

    try:

        avg_response, cpu, memory = run_benchmark(
            number,
            server_process
        )

        results.append(
            (number, avg_response, cpu, memory)
        )

        print(
            f"Completed test with {number} clients."
        )

    except Exception as error:

        print(f"Benchmark failed: {error}")
        break

    time.sleep(2)


# Display final performance table
print("\n")
print("=" * 70)
print("                  PERFORMANCE RESULTS")
print("=" * 70)

print(
    f"{'Clients':<12}"
    f"{'Response (ms)':<20}"
    f"{'CPU (%)':<15}"
    f"{'Memory (MB)':<15}"
)

print("-" * 70)

for clients, response, cpu, memory in results:

    print(
        f"{clients:<12}"
        f"{response:<20.2f}"
        f"{cpu:<15.2f}"
        f"{memory:<15.2f}"
    )

print("=" * 70)
print("Benchmark completed.")
