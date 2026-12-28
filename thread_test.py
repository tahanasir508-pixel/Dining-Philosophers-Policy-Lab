
import threading
import time

def philosopher(philosopher_id):
    print(f"Philosopher {philosopher_id} is thinking.")

    time.sleep(2)

    print(f"Philosopher {philosopher_id} is hungry.")

    time.sleep(1)

    print(f"Philosopher {philosopher_id} is eating.")


threads = []

for i in range(5):
    t = threading.Thread(target=philosopher, args=(i,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

print("All philosophers have finished.")
