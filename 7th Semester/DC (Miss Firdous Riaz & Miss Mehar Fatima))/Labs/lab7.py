# # Exp_1 (Static Pool):
# from multiprocessing import Pool
# import time

# def process_task(task):
#     print(f"Processing task {task}")
#     time.sleep(1)
#     return task * task

# #  put the pool inside if __name__ == "__main__": to avoid multiprocessing startup problems.
# if __name__ == "__main__":
#     tasks = list(range(1, 11))

#     with Pool(processes=4) as pool:
#         results = pool.map(process_task, tasks)
#     print("Results:", results)

# # Exp_2 (Dynamic Pool):
# from multiprocessing import Pool
# import time
# import random

# def process_task(task):
#     duration = random.randint(1, 5)
#     print(f"Task {task} running for {duration} seconds")
#     time.sleep(duration)
#     return f"Task {task} completed"

# if __name__ == "__main__":
#     tasks = range(1, 11)
#     with Pool(processes=4) as pool:
#         for result in pool.imap_unordered(process_task, tasks):
#             print(result)


# Exp_3
from multiprocessing import Pool
import time
import os

# Task durations in seconds (10 tasks)
tasks = [1, 1, 1, 1, 5, 5, 5, 5, 2, 2]


def process_task(task_info):
    task_id, duration = task_info
    print(f"Task {task_id} started - Duration: {duration}s")
    start = time.perf_counter()
    time.sleep(duration)
    execution_time = time.perf_counter() - start
    print(f"Task {task_id} completed by process {os.getpid()} "
          f"in {execution_time:.2f}s")
    return task_id, duration


def process_static_group(group):
    start = time.perf_counter()
    for task_id, duration in group:
        print(f"Worker {os.getpid()} processing Task {task_id} ({duration}s)")
        time.sleep(duration)
    return time.perf_counter() - start


def static_load_balancing():
    print("\n" + "=" * 60)
    print("STATIC LOAD BALANCING")
    print("=" * 60)

    # Four fixed groups for four workers
    worker_groups = [
        [(1, 1), (2, 1), (3, 1)],   # Worker 1 -> 3 s
        [(4, 1), (5, 5), (6, 5)],   # Worker 2 -> 11 s
        [(7, 5), (8, 5)],           # Worker 3 -> 10 s
        [(9, 2), (10, 2)],          # Worker 4 -> 4 s
    ]

    print("\nFixed task assignment:")
    for i, group in enumerate(worker_groups, start=1):
        durations = [d for _, d in group]
        print(f"Worker {i}: {durations} -> Total = {sum(durations)} seconds")

    start = time.perf_counter()
    with Pool(processes=4) as pool:
        results = pool.map(process_static_group, worker_groups)
    end = time.perf_counter()

    print("\nWorker completion times:")
    for i, t in enumerate(results, start=1):
        print(f"Worker {i}: {t:.2f} seconds")

    print(f"\nTotal static execution time: {end - start:.2f} seconds")
    print("\nBottleneck: Worker 2 (1 + 5 + 5 = 11 seconds)")
    print("Other workers finish earlier and remain idle.")


def dynamic_load_balancing():
    print("\n" + "=" * 60)
    print("DYNAMIC LOAD BALANCING")
    print("=" * 60)

    task_list = list(enumerate(tasks, start=1))
    print("\nTasks:")
    print(task_list)

    start = time.perf_counter()
    with Pool(processes=4) as pool:
        # chunksize=1 -> each task is handed out individually
        results = pool.imap_unordered(process_task, task_list, chunksize=1)
        for task_id, duration in results:
            print(f"Result received -> Task {task_id} ({duration}s)")
    end = time.perf_counter()

    print(f"\nTotal dynamic execution time: {end - start:.2f} seconds")

if __name__ == "__main__":
    static_load_balancing()
    dynamic_load_balancing()