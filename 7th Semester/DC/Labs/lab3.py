# # Q1
# import time
# import os

# N = 100_000_000

# start_time = time.perf_counter()
# total = sum(range(1, N + 1))
# end_time = time.perf_counter()
# execution_time = end_time - start_time

# print("Single-Threaded Program")
# print("-----------------------")
# print(f"Sum = {total}")
# print(f"Execution Time = {execution_time:.4f} seconds")
# print(f"CPU Cores Available = {os.cpu_count()}")


# # Q2
# import threading
# import time

# N = 100_000_000
# NUM_THREADS = 4
# partial_sums = [0] * NUM_THREADS

# def calculate_sum(thread_id, start, end):
#     partial_sums[thread_id] = sum(range(start, end + 1))


# # Divide the workload
# chunk_size = N // NUM_THREADS
# threads = []
# start_time = time.perf_counter()

# for i in range(NUM_THREADS):
#     start = i * chunk_size + 1
#     if i == NUM_THREADS - 1:
#         end = N
#     else:
#         end = (i + 1) * chunk_size

#     thread = threading.Thread(target=calculate_sum,args=(i, start, end))
#     threads.append(thread)
#     thread.start()

# # Wait for all threads
# for thread in threads:
#     thread.join()

# total = sum(partial_sums)

# end_time = time.perf_counter()
# execution_time = end_time - start_time

# print("Four-Threaded Program")
# print("---------------------")
# print(f"Partial Sums = {partial_sums}")
# print(f"Total Sum = {total}")
# print(f"Execution Time = {execution_time:.4f} seconds")


# # Q3, 4 with disabling comments.
# import threading
# import time

# counter = 0
# # lock = threading.Lock()  # Fix so that only 1-thread can read → modify → write counter at a time.

# def increment_counter():
#     global counter

#     for _ in range(100_000):
#         # with lock:   # Acquire this lock before entering this block, and release it automatically when leaving the block.
#             temp = counter
#             time.sleep(0)  # Encourage context switching
#             # # counter += 1 # No deliberately forced switch between read/write
#             counter = temp + 1


# thread1 = threading.Thread(target=increment_counter)
# thread2 = threading.Thread(target=increment_counter)

# thread1.start()
# thread2.start()

# thread1.join()
# thread2.join()

# print("Expected Counter:", 200_000)
# print("Actual Counter:", counter)


# # Q5
# import threading
# import time
# import random

# def print_messages(thread_id):
#     for i in range(5):
#         print(f"Thread {thread_id}: Message {i + 1}")

#         # Random delay to demonstrate different scheduling
#         time.sleep(random.uniform(0.01, 0.1))

# threads = []
# for i in range(5):
#     thread = threading.Thread(target=print_messages,args=(i,))
#     threads.append(thread)
#     thread.start()

# for thread in threads:
#     thread.join()

# print("All threads completed.")


# Q6
# import threading
# import time

# FILE_NAME = "lab3_sample.txt"
# NUM_THREADS = 4

# def read_file(thread_id):
#     with open(FILE_NAME, "r") as file:
#         data = file.read()

#     print(f"Thread {thread_id} read {len(data)} characters")


# # Sequential reading
# start_time = time.perf_counter()

# for i in range(NUM_THREADS):
#     with open(FILE_NAME, "r") as file:
#         data = file.read()

# end_time = time.perf_counter()
# sequential_time = end_time - start_time
# print(f"Sequential Reading Time: {sequential_time:.6f} seconds")

# # Multithreaded reading
# threads = []
# start_time = time.perf_counter()

# for i in range(NUM_THREADS):
#     thread = threading.Thread(target=read_file,args=(i,))
#     threads.append(thread)
#     thread.start()

# for thread in threads:
#     thread.join()

# end_time = time.perf_counter()
# threaded_time = end_time - start_time
# print(f"Multithreaded Reading Time: {threaded_time:.6f} seconds")


# # Q7
# import threading
# import queue
# import time

# q = queue.Queue()
# NUM_ITEMS = 10

# def producer():
#     for i in range(1, NUM_ITEMS + 1):
#         print(f"Producer produced: {i}")
#         q.put(i)
#         time.sleep(0.05)

#     # Special value indicating that production is complete
#     q.put(None)


# def consumer():
#     while True:
#         item = q.get()
#         if item is None:
#             q.task_done()
#             break

#         print(f"Consumer consumed: {item}")
#         time.sleep(0.1)
#         q.task_done()


# producer_thread = threading.Thread(target=producer)
# consumer_thread = threading.Thread(target=consumer)

# producer_thread.start()
# consumer_thread.start()

# producer_thread.join()

# # task_done() and join() allow the program to wait until all queued work has been completed.
# # Wait until all queued items have been processed
# q.join()
# consumer_thread.join()
# print("Producer-consumer execution completed.")


# Q8
from concurrent.futures import ThreadPoolExecutor
import time

def task(number):
    print(f"Task {number} started")
    time.sleep(1)
    print(f"Task {number} completed")
    return number * number


start_time = time.perf_counter()

with ThreadPoolExecutor(max_workers=4) as executor: # Auto thread-management
    futures = [
        executor.submit(task, i)
        for i in range(1, 9)
    ]
    results = [future.result() for future in futures]

end_time = time.perf_counter()

print("\nResults:")
print(results)
print(f"\nExecution Time: {end_time - start_time:.2f} seconds")
