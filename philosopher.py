
class Philosopher:
    def __init__(self, philosopher_id):
        self.id = philosopher_id
        self.state = "Thinking"

    def think(self):
        self.state = "Thinking"
        print(f"Philosopher {self.id} is thinking.")

    def get_hungry(self):
        self.state = "Hungry"
        print(f"Philosopher {self.id} is hungry.")

    def eat(self):
        self.state = "Eating"
        print(f"Philosopher {self.id} is eating.")
