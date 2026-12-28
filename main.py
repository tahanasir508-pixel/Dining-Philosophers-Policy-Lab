
import customtkinter as ctk
import tkinter as tk
import math
import queue

from simulation.engine import DiningSimulation
from simulation.deadlock_demo import DeadlockDemo

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DiningPhilosophersApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Dining Philosophers Policy Lab")
        self.geometry("1150x850")
        self.minsize(950, 750)

        self.event_queue = queue.Queue()
        self.simulation = None
        self.running = False

        self.states = ["Thinking"] * 5
        self.meals = [0] * 5

        self.colors = {
            "Thinking": "#2563EB",
            "Hungry": "#EAB308",
            "Eating": "#16A34A",
            "Finished": "#22C55E",
            "Holding Left": "#F97316",
            "Deadlocked": "#EF4444"
        }

        self.create_interface()
        self.draw_table()
        self.after(100, self.process_events)

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="DINING PHILOSOPHERS POLICY LAB",
            font=("Arial", 26, "bold")
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            self,
            text="Parallel and Distributed Computing Simulator",
            font=("Arial", 14)
        ).pack(pady=5)

        # Policy selection
        self.policy_menu = ctk.CTkOptionMenu(
            self,
            values=[
                "Lock Ordering",
                "Arbitrator",
                "Odd-Even"
            ],
            width=220
        )
        self.policy_menu.pack(pady=12)

        # Visualization
        self.canvas = tk.Canvas(
            self,
            width=650,
            height=450,
            bg="#151923",
            highlightthickness=0
        )
        self.canvas.pack(pady=10)

        # Controls
        self.controls = ctk.CTkFrame(self)
        self.controls.pack(pady=10)

        ctk.CTkButton(
            self.controls,
            text="Start Simulation",
            command=self.start_simulation
        ).pack(side="left", padx=10, pady=12)

        ctk.CTkButton(
            self.controls,
            text="Stop Simulation",
            fg_color="#DC2626",
            hover_color="#991B1B",
            command=self.stop_simulation
        ).pack(side="left", padx=10, pady=12)

        ctk.CTkButton(
            self.controls,
            text="Reset",
            command=self.reset_simulation
        ).pack(side="left", padx=10, pady=12)

        self.deadlock_button = ctk.CTkButton(
            self.controls,
            text="Demonstrate Deadlock",
            command=self.start_deadlock_demo,
            fg_color="#B91C1C",
            hover_color="#991B1B"
        )
        self.deadlock_button.pack(pady=8)

        # Statistics
        self.stats = ctk.CTkFrame(self)
        self.stats.pack(fill="x", padx=30, pady=15)

        self.meal_label = ctk.CTkLabel(
            self.stats,
            text="Total Meals: 0",
            font=("Arial", 16, "bold")
        )
        self.meal_label.pack(pady=5)

        self.throughput_label = ctk.CTkLabel(
            self.stats,
            text="Throughput: 0.00 meals/sec"
        )
        self.throughput_label.pack(pady=5)

        self.waiting_label = ctk.CTkLabel(
            self.stats,
            text="Average Waiting Time: 0.00 sec"
        )
        self.waiting_label.pack(pady=5)

        self.fairness_label = ctk.CTkLabel(
            self.stats,
            text="Fairness Index: 0.00",
            font=("Arial", 14, "bold")
        )
        self.fairness_label.pack(pady=5)

        self.max_wait_label = ctk.CTkLabel(
            self.stats,
            text="Maximum Waiting Time: 0.00 seconds",
            font=("Arial", 13)
        )
        self.max_wait_label.pack(pady=5)

        self.progress_label = ctk.CTkLabel(
            self.stats,
            text="Individual Progress: P0: 0/5 | P1: 0/5 | P2: 0/5 | P3: 0/5 | P4: 0/5",
            font=("Arial", 13)
        )
        self.progress_label.pack(pady=8)

        self.status_label = ctk.CTkLabel(
            self,
            text="Status: Ready",
            font=("Arial", 15)
        )
        self.status_label.pack(pady=10)
        self.status = self.status_label

    def draw_table(self):

        self.canvas.delete("all")

        cx, cy = 325, 220
        radius = 165

        self.canvas.create_oval(
            cx - 95, cy - 95,
            cx + 95, cy + 95,
            fill="#30394B",
            outline="#64748B",
            width=3
        )

        self.canvas.create_text(
            cx, cy,
            text="DINING\nTABLE",
            fill="white",
            font=("Arial", 18, "bold")
        )

        positions = []

        for i in range(5):

            angle = -math.pi / 2 + 2 * math.pi * i / 5

            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)

            positions.append((x, y))

        for i in range(5):

            x1, y1 = positions[i]
            x2, y2 = positions[(i + 1) % 5]

            fx = (x1 + x2) / 2
            fy = (y1 + y2) / 2

            self.canvas.create_text(
                fx, fy,
                text=f"F{i}",
                fill="#F59E0B",
                font=("Arial", 15, "bold")
            )

        for i, (x, y) in enumerate(positions):

            state = self.states[i]

            self.canvas.create_oval(
                x - 36, y - 36,
                x + 36, y + 36,
                fill=self.colors[state],
                outline="white",
                width=2
            )

            self.canvas.create_text(
                x, y - 8,
                text=f"P{i}",
                fill="white",
                font=("Arial", 13, "bold")
            )

            self.canvas.create_text(
                x, y + 12,
                text=state,
                fill="white",
                font=("Arial", 8)
            )

    def start_deadlock_demo(self):

        if self.running:
            self.stop_simulation()

        self.reset_display()

        self.deadlock_demo = DeadlockDemo(
            number=5,
            on_state_change=lambda pid, state:
                self.event_queue.put(("state", pid, state))
        )

        self.status_label.configure(
            text="Deadlock Demonstration Running!"
        )

        self.deadlock_demo.start()

    def start_simulation(self):

        if self.running:
            return

        self.reset_display()

        policy_name = self.policy_menu.get()

        policies = {
            "Lock Ordering": "ordering",
            "Arbitrator": "arbitrator",
            "Odd-Even": "odd_even"
        }

        self.simulation = DiningSimulation(
            number_of_philosophers=5,
            policy=policies[policy_name],
            meals_per_philosopher=5,
            on_state_change=lambda pid, state:
                self.event_queue.put(("state", pid, state))
        )

        self.running = True

        self.status.configure(
            text=f"Status: Running - {policy_name}"
        )

        self.simulation.start()

        self.after(200, self.update_metrics)

    def process_events(self):

        try:
            while True:

                event = self.event_queue.get_nowait()

                if event[0] == "state":

                    _, pid, state = event

                    self.states[pid] = state

        except queue.Empty:
            pass

        self.draw_table()

        self.after(100, self.process_events)

    def update_metrics(self):

        if not self.running or not self.simulation:
            return

        metrics = self.simulation.get_metrics()

        self.fairness_label.configure(
            text=f"Fairness Index: {metrics['fairness_index']:.2f}"
        )

        self.max_wait_label.configure(
            text=f"Maximum Waiting Time: "
                 f"{metrics['max_waiting_time']:.2f} seconds"
        )

        self.meals = metrics["meal_counts"]

        progress_text = "Individual Progress: " + " | ".join(
            f"P{i}: {count}/5"
            for i, count in enumerate(metrics["meal_counts"])
        )

        self.progress_label.configure(text=progress_text)

        self.meal_label.configure(
            text=f"Total Meals: {metrics['total_meals']}"
        )

        self.throughput_label.configure(
            text=f"Throughput: {metrics['throughput']:.2f} meals/sec"
        )

        self.waiting_label.configure(
            text=f"Average Waiting Time: "
                 f"{metrics['average_waiting_time']:.4f} sec"
        )

        self.status.configure(
            text=f"Status: Running | Meals completed: {metrics['total_meals']}"
        )

        if all(count >= 5 for count in metrics["meal_counts"]):
            self.running = False

            self.status.configure(
                text="Status: Simulation completed successfully!"
            )

            return

        self.after(300, self.update_metrics)

    def stop_simulation(self):

        if self.simulation and self.running:

            self.running = False

            self.simulation.stop()

            self.status.configure(
                text="Status: Simulation stopped"
            )

    def reset_display(self):

        self.states = ["Thinking"] * 5
        self.meals = [0] * 5

        self.meal_label.configure(text="Total Meals: 0")
        self.throughput_label.configure(
            text="Throughput: 0.00 meals/sec"
        )
        self.waiting_label.configure(
            text="Average Waiting Time: 0.00 sec"
        )
        self.fairness_label.configure(
            text="Fairness Index: 0.00"
        )
        self.max_wait_label.configure(
            text="Maximum Waiting Time: 0.00 seconds"
        )

        self.progress_label.configure(
            text="Individual Progress: P0: 0/5 | P1: 0/5 | P2: 0/5 | P3: 0/5 | P4: 0/5"
        )

        self.draw_table()

    def reset_simulation(self):

        self.stop_simulation()

        self.simulation = None

        self.reset_display()

        self.status.configure(text="Status: Ready")


if __name__ == "__main__":

    app = DiningPhilosophersApp()
    app.mainloop()
