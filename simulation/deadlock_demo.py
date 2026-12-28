
import threading
import time


class DeadlockDemo:
    def __init__(self, number=5, on_state_change=None):
        self.number = number
        self.on_state_change = on_state_change

        self.forks = [
            threading.Lock()
            for _ in range(number)
        ]

        self.barrier = threading.Barrier(number)
        self.threads = []
        self.stop_event = threading.Event()

    def update_state(self, philosopher_id, state):
        if self.on_state_change:
            self.on_state_change(philosopher_id, state)

    def philosopher(self, philosopher_id):
        left = philosopher_id
        right = (philosopher_id + 1) % self.number

        self.update_state(philosopher_id, "Hungry")

        # Every philosopher picks up their left fork.
        self.forks[left].acquire()

        self.update_state(philosopher_id, "Holding Left")

        # Wait until every philosopher holds one fork.
        try:
            self.barrier.wait(timeout=5)
        except threading.BrokenBarrierError:
            self.forks[left].release()
            return

        if self.stop_event.is_set():
            self.forks[left].release()
            return

        # Every philosopher now requests their right fork.
        self.update_state(philosopher_id, "Deadlocked")

        self.forks[right].acquire()

        # This should not happen during the demonstration.
        self.update_state(philosopher_id, "Eating")

    def start(self):
        for i in range(self.number):
            thread = threading.Thread(
                target=self.philosopher,
                args=(i,),
                daemon=True
            )
            self.threads.append(thread)
            thread.start()
