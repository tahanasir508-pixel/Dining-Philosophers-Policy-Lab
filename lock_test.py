
import threading
import time

fork = threading.Lock()

def philosopher(philosopher_id):
    print(f"Philosopher {philosopher_id} wants the fork.")

    with fork:
        print(f"Philosopher {philosopher_id} picked up the fork.")
        time.sleep(2)
        print(f"Philosopher {philosopher_id} put down the fork.")

threads = []

for i in range(3):
    t = threading.Thread(target=philosopher, args=(i,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

print("Experiment completed.")
