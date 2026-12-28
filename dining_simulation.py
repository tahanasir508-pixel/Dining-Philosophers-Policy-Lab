
import threading
import time

NUMBER_OF_PHILOSOPHERS = 5

# Create five shared fork locks
forks = [
    threading.Lock()
    for _ in range(NUMBER_OF_PHILOSOPHERS)
]


def philosopher(philosopher_id):

    left_fork = philosopher_id
    right_fork = (philosopher_id + 1) % NUMBER_OF_PHILOSOPHERS

    print(f"Philosopher {philosopher_id} is thinking.")
    time.sleep(1)

    print(f"Philosopher {philosopher_id} is hungry.")

    # Pick up the left fork
    forks[left_fork].acquire()
    print(f"Philosopher {philosopher_id} picked up fork {left_fork}.")

    time.sleep(1)

    # Pick up the right fork
    print(f"Philosopher {philosopher_id} is waiting for fork {right_fork}.")
    forks[right_fork].acquire()

    print(f"Philosopher {philosopher_id} is eating.")

    time.sleep(2)

    # Release both forks
    forks[right_fork].release()
    forks[left_fork].release()

    print(f"Philosopher {philosopher_id} finished eating.")


threads = []

for i in range(NUMBER_OF_PHILOSOPHERS):
    thread = threading.Thread(target=philosopher, args=(i,))
    threads.append(thread)

for thread in threads:
    thread.start()

for thread in threads:
    thread.join()

print("Simulation completed.")
