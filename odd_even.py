
import threading
import time

NUMBER_OF_PHILOSOPHERS = 5

forks = [
    threading.Lock()
    for _ in range(NUMBER_OF_PHILOSOPHERS)
]


def philosopher(philosopher_id):

    left_fork = philosopher_id
    right_fork = (philosopher_id + 1) % NUMBER_OF_PHILOSOPHERS

    # Even and odd philosophers use different orders
    if philosopher_id % 2 == 0:
        first_fork = left_fork
        second_fork = right_fork
    else:
        first_fork = right_fork
        second_fork = left_fork

    print(f"Philosopher {philosopher_id} is thinking.")
    time.sleep(1)

    print(f"Philosopher {philosopher_id} is hungry.")

    with forks[first_fork]:
        print(f"Philosopher {philosopher_id} picked up fork {first_fork}.")

        with forks[second_fork]:
            print(f"Philosopher {philosopher_id} picked up fork {second_fork}.")
            print(f"Philosopher {philosopher_id} is eating.")

            time.sleep(2)

        print(f"Philosopher {philosopher_id} released fork {second_fork}.")

    print(f"Philosopher {philosopher_id} released fork {first_fork}.")
    print(f"Philosopher {philosopher_id} finished eating.")


threads = []

for i in range(NUMBER_OF_PHILOSOPHERS):
    thread = threading.Thread(target=philosopher, args=(i,))
    threads.append(thread)

for thread in threads:
    thread.start()

for thread in threads:
    thread.join()

print("\nAll philosophers finished without deadlock!")
