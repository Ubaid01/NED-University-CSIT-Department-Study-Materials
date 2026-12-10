# # Q1, Q2
# import threading
# import time

# counter = 0
# lock = threading.Lock()  # Fix so that only 1-thread can read → modify → write counter at a time.
# def increment_counter():
#     global counter

#     for _ in range(100_000):
#         with lock:        
#             # Separate read and write operations
#             temp = counter
#             time.sleep(0)
#             counter = temp + 1

# threads = []

# # Create 4 threads
# for i in range(4):
#     thread = threading.Thread(target=increment_counter)
#     threads.append(thread)
#     thread.start()

# # Wait for all threads to finish
# for thread in threads:
#     thread.join()

# expected = 4 * 100_000
# print("Expected Counter:", expected)
# print("Actual Counter:", counter)


# # Q3
# import threading
# import time
# import random

# BUFFER_SIZE = 5
# buffer = []
# empty = threading.Semaphore(BUFFER_SIZE)    # Semaphore counting empty spaces
# full = threading.Semaphore(0)   # Semaphore counting available items
# mutex = threading.Lock()  # Mutex protecting the buffer


# def producer():
#     for item in range(1, 11):
#         empty.acquire()  # Wait for an empty space

#         # Enter critical section
#         with mutex:
#             buffer.append(item)
#             print("Produced:", item)

#         full.release()  # Signal that an item is available
#         time.sleep(random.uniform(0.1, 0.3))


# def consumer():
#     for _ in range(10):
#         full.acquire()   # Wait until an item is available
#         with mutex:
#             item = buffer.pop(0)
#             print("Consumed:", item)

#         empty.release()
#         time.sleep(random.uniform(0.1, 0.3))


# producer_thread = threading.Thread(target=producer)
# consumer_thread = threading.Thread(target=consumer)

# producer_thread.start()
# consumer_thread.start()

# producer_thread.join()
# consumer_thread.join()
# print("Producer-Consumer completed.")


# Q4
# import threading
# import time

# NUM_PHILOSOPHERS = 5
# forks = [threading.Lock() for _ in range(NUM_PHILOSOPHERS)]

# def philosopher(number):
#     left = number
#     right = (number + 1) % NUM_PHILOSOPHERS

#     # This creates circular await.
#     # print(f"Philosopher {number} is thinking.")

#     # forks[left].acquire()  # Pick up left fork
#     # print(f"Philosopher {number} picked up left fork.")
#     # time.sleep(0.1)

#     # forks[right].acquire() # Pick up right fork
#     # print(f"Philosopher {number} picked up right fork.")
#     # print(f"Philosopher {number} is eating.")
#     # time.sleep(1)

#     # forks[right].release()
#     # forks[left].release()

#     # Last philosopher uses reverse order
#     if number == NUM_PHILOSOPHERS - 1:
#         first = right
#         second = left
#     else:
#         first = left
#         second = right

#     print(f"Philosopher {number} is thinking.")

#     with forks[first]:
#         print(f"Philosopher {number} picked up first fork.")
#         time.sleep(0.1)

#         with forks[second]:
#             print(f"Philosopher {number} is eating.")
#             time.sleep(0.5)

#     print(f"Philosopher {number} finished eating.")

# threads = []
# for i in range(NUM_PHILOSOPHERS):
#     thread = threading.Thread(target=philosopher, args=(i,))
#     threads.append(thread)
#     thread.start()

# for thread in threads:
#     thread.join(timeout=2)

# print("Program finished.")


# # Q5
# import threading
# import time
# import random

# shared_data = 0
# read_count = 0
# read_count_lock = threading.Lock()  # Protects read_count
# resource_lock = threading.Lock()    # Prevents writers while readers are active

# def reader(reader_id):
#     global read_count

#     for _ in range(3):
#         with read_count_lock:
#             read_count += 1

#             # First reader locks the resource
#             if read_count == 1:
#                 resource_lock.acquire()

#         print(f"Reader {reader_id} is reading value: {shared_data}")
#         time.sleep(random.uniform(0.1, 0.3))

#         # Decrease reader count
#         with read_count_lock:
#             read_count -= 1

#             # Last reader releases resource
#             if read_count == 0:
#                 resource_lock.release()

#         time.sleep(random.uniform(0.1, 0.3))

# def writer(writer_id):
#     global shared_data

#     for _ in range(3):
#         # Writer needs exclusive access
#         with resource_lock:
#             shared_data += 1
#             print(f"Writer {writer_id} updated value to: "f"{shared_data}")
#             time.sleep(0.3)

#         time.sleep(0.2)

# threads = []
# for i in range(3):
#     thread = threading.Thread(target=reader, args=(i,))
#     threads.append(thread)

# for i in range(2):
#     thread = threading.Thread(target=writer, args=(i,))
#     threads.append(thread)

# for thread in threads:
#     thread.start()

# # Wait for all threads
# for thread in threads:
#     thread.join()

# print("Readers-Writers execution completed.")
# print("Final value:", shared_data)


# # Q6
# import threading
# import time
# import random

# NUM_PRINTERS = 3
# NUM_USERS = 10
# printers = threading.Semaphore(NUM_PRINTERS)  # Semaphore represents 3 available printers

# def print_document(user_id):
#     print(f"User {user_id} is waiting for a printer.")

#     printers.acquire()
#     print(f"User {user_id} is using a printer.")
#     time.sleep(random.uniform(1, 2))
#     print(f"User {user_id} finished printing.")

#     printers.release()

# threads = []
# for i in range(NUM_USERS):
#     thread = threading.Thread(target=print_document,args=(i + 1,))
#     threads.append(thread)
#     thread.start()

# for thread in threads:
#     thread.join()

# print("All printing jobs completed.")



# # Q7
# import threading
# import time

# class BankAccount:
#     def __init__(self, balance):
#         self.balance = balance
#         self.lock = threading.Lock()

#     def deposit(self, amount):
#         with self.lock:
#             old_balance = self.balance
#             time.sleep(0.01)
#             self.balance = old_balance + amount
#             print(f"Deposited {amount}. "f"Balance = {self.balance}")

#     def withdraw(self, amount):
#         with self.lock:
#             if self.balance >= amount:
#                 old_balance = self.balance
#                 time.sleep(0.01)
#                 self.balance = old_balance - amount
#                 print(f"Withdrawn {amount}. "f"Balance = {self.balance}")
#             else:
#                 print(f"Withdrawal of {amount} failed. "f"Insufficient balance.")

# account = BankAccount(10_000)

# def deposit_thread():
#     for _ in range(3):
#         account.deposit(1_000)

# def withdraw_thread():
#     for _ in range(3):
#         account.withdraw(500)

# threads = []

# # Three deposit threads
# for _ in range(3):
#     thread = threading.Thread(target=deposit_thread)
#     threads.append(thread)

# # Three withdrawal threads
# for _ in range(3):
#     thread = threading.Thread(target=withdraw_thread)
#     threads.append(thread)

# for thread in threads:
#     thread.start()

# for thread in threads:
#     thread.join()

# print("\nFinal Account Balance:", account.balance)


# Q8
import threading
import time

seats = {
    "A1": False,
    "A2": False,
    "A3": False,
    "A4": False,
    "A5": False
}

# Mutex protecting the seats
seat_lock = threading.Lock()

def book_seat(user_id, seat):
    print(f"User {user_id} wants seat {seat}")
    with seat_lock:
        if not seats[seat]:  # Check whether seat is already booked
            time.sleep(0.1)  # Simulate processing
            seats[seat] = True
            print(f"SUCCESS: User {user_id} booked seat {seat}")
        else:
            print(f"FAILED: User {user_id} could not book "f"seat {seat} - already booked.")

users = [
    (1, "A1"), (2, "A2"),
    (3, "A1"), (4, "A3"),
    (5, "A2"), (6, "A4"),
    (7, "A1"), (8, "A5")
]
threads = []

for user_id, seat in users:
    thread = threading.Thread(target=book_seat,args=(user_id, seat))
    threads.append(thread)
    thread.start()

for thread in threads:
    thread.join()

print("\nFinal Seat Status:\n")
for seat, booked in seats.items():
    status = "Booked" if booked else "Available"
    print(f"{seat}: {status}")
