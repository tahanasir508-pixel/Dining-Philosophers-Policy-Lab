
import threading
import time

NUMBER_OF_PHILOSOPHERS = 5

forks = [
    threading.Lock()
    for _ in range(NUMBER_OF_PHILOSOPHERS)
]

# Only four philosophers can compete for forks at once
arbitrator = threading.Semaphore(4)


def philosopher(philosopher_id):

    left_fork = philosopher_id
    right_fork = (philosopher_id + 1) % NUMBER_OF_PHILOSOPHERS

    print(f"Philosopher {philosopher_id} is thinking.")
    time.sleep(1)

    print(f"Philosopher {philosopher_id} is hungry.")

    with arbitrator:

        print(f"Philosopher {philosopher_id} entered the dining area.")

        with forks[left_fork]:
            print(f"Philosopher {philosopher_id} picked up fork {left_fork}.")

            with forks[right_fork]:
                print(f"Philosopher {philosopher_id} picked up fork {right_fork}.")
                print(f"Philosopher {philosopher_id} is eating.")

                time.sleep(2)

            print(f"Philosopher {philosopher_id} released fork {right_fork}.")

        print(f"Philosopher {philosopher_id} released fork {left_fork}.")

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
