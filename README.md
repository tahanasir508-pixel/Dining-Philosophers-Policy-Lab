
# Dining Philosophers Policy Lab

 Project Overview

Dining Philosophers Policy Lab is a Python-based multithreading project that demonstrates the classic Dining Philosophers Problem.

The project simulates multiple philosophers sharing forks and compares three synchronization policies to understand how they prevent deadlocks and manage resource contention.

 Objectives

- Understand multithreading and synchronization.
- Demonstrate the Dining Philosophers Problem.
- Prevent deadlocks using different synchronization policies.
- Compare execution time, throughput, waiting time, and fairness.
- Perform correctness testing against a serial baseline.
- Study scalability with different philosopher counts.

Synchronization Policies

 1. Lock Ordering
Philosophers acquire forks in a consistent order based on fork identifiers. This prevents circular waiting and avoids deadlock.

2. Arbitrator
A semaphore-based arbitrator controls access to forks and limits the number of philosophers attempting to acquire them simultaneously.

3. Odd-Even
Even-numbered philosophers acquire forks in one order, while odd-numbered philosophers acquire them in the opposite order. This breaks circular waiting.

 Technologies Used

- Python 3.11.9
- Python threading and synchronization primitives
- VS Code
- Matplotlib
- CSV for benchmark results

 Project Structure

text
Dining-Philosophers-Policy-Lab/
│
├── arbitrator.py
├── benchmark.py
├── check_workload.py
├── dining_simulation.py
├── lock_ordering.py
├── lock_test.py
├── main.py
├── odd_even.py
├── philosopher.py
├── test_correctness.py
├── test_engine.py
├── test_philosopher.py
├── thread_test.py
│
├── simulation/
│   ├── deadlock_demo.py
│   ├── engine.py
│   └── workload.py
│
├── results/
│   ├── benchmark_results.csv
│   ├── scalability_summary.csv
│   └── performance graphs
│
└── README.md


Installation

1. Install Python 3.11.9 or a compatible Python version.
2. Clone this repository:

bash
git clone https://github.com/tahanasir508-pixel/Dining-Philosophers-Policy-Lab.git


3. Open the project directory:

bash
cd Dining-Philosophers-Policy-Lab


4. Install the required dependencies:

bash
pip install matplotlib


 Running the Project

Run the graphical application:

bash
python main.py


Run the correctness test:

bash
python test_correctness.py


Run the performance benchmark:

bash
python benchmark.py

Correctness Testing

The project compares the parallel simulation against a serial baseline.

All three synchronization policies were tested:

- Lock Ordering
- Arbitrator
- Odd-Even

The tests passed with matching meal counts and workload results.

Performance Evaluation

The benchmark evaluates the three policies using different philosopher counts:

- 1 philosopher
- 2 philosophers
- 4 philosophers
- 8 philosophers
- 16 philosophers

Metrics include:

- Execution time
- Throughput
- Average waiting time
- Maximum waiting time
- Fairness
- Speedup and efficiency relative to the one-philosopher baseline

The results and generated graphs are available in the `results/` directory.

**Note:** The benchmark uses simulated eating time to study synchronization behavior. Its speedup measurements are not equivalent to CPU-bound parallel speedup.

Conclusion

Dining Philosophers Policy Lab demonstrates how different synchronization techniques manage shared resources in a multithreaded environment.

It provides a practical comparison of Lock Ordering, Arbitrator, and Odd-Even policies through simulation, correctness testing, and performance evaluation.

Authors

Group Project — 2 Students
