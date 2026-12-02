
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Process:
    name: str
    arrival: int
    burst: int
    priority: int = 0


def read_input(filename="input.txt"):
    processes = []
    quantum = 3

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split()

            if parts[0].lower() == "q":
                quantum = int(parts[1])
            else:
                processes.append(
                    Process(
                        name=parts[0],
                        arrival=int(parts[1]),
                        burst=int(parts[2]),
                        priority=int(parts[3]) if len(parts) > 3 else 0
                    )
                )

    return processes, quantum


def fcfs(processes):
    time = 0
    results = {}
    gantt = []

    for p in sorted(processes, key=lambda x: (x.arrival, x.name)):
        if time < p.arrival:
            gantt.append(("IDLE", time, p.arrival))
            time = p.arrival

        start = time
        time += p.burst

        results[p.name] = {
            "completion": time,
            "turnaround": time - p.arrival,
            "waiting": time - p.arrival - p.burst,
            "response": start - p.arrival
        }

        gantt.append((p.name, start, time))

    return results, gantt


def srtf(processes):
    time = 0
    remaining = {p.name: p.burst for p in processes}
    first_start = {}
    completion = {}
    gantt = []
    current = None
    start_segment = 0

    while len(completion) < len(processes):
        available = [
            p for p in processes
            if p.arrival <= time and remaining[p.name] > 0
        ]

        if not available:
            if current is not None:
                gantt.append((current, start_segment, time))
                current = None

            next_arrival = min(
                p.arrival for p in processes
                if remaining[p.name] > 0
            )

            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival
            continue

        selected = min(
            available,
            key=lambda p: (remaining[p.name], p.arrival, p.name)
        )

        if current != selected.name:
            if current is not None:
                gantt.append((current, start_segment, time))

            current = selected.name
            start_segment = time

        if selected.name not in first_start:
            first_start[selected.name] = time

        remaining[selected.name] -= 1
        time += 1

        if remaining[selected.name] == 0:
            completion[selected.name] = time

    if current is not None:
        gantt.append((current, start_segment, time))

    results = {}

    for p in processes:
        turnaround = completion[p.name] - p.arrival

        results[p.name] = {
            "completion": completion[p.name],
            "turnaround": turnaround,
            "waiting": turnaround - p.burst,
            "response": first_start[p.name] - p.arrival
        }

    return results, gantt


def display_results(title, processes, results, gantt):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    print(
        f"{'Process':<10}{'Arrival':<10}{'Burst':<10}"
        f"{'Completion':<12}{'Turnaround':<12}{'Waiting':<10}"
    )

    for p in processes:
        r = results[p.name]
        print(
            f"{p.name:<10}{p.arrival:<10}{p.burst:<10}"
            f"{r['completion']:<12}{r['turnaround']:<12}"
            f"{r['waiting']:<10}"
        )

    avg_waiting = sum(r["waiting"] for r in results.values()) / len(results)
    avg_turnaround = sum(r["turnaround"] for r in results.values()) / len(results)
    avg_response = sum(r["response"] for r in results.values()) / len(results)

    print("\nAverage Waiting Time:", round(avg_waiting, 2))
    print("Average Turnaround Time:", round(avg_turnaround, 2))
    print("Average Response Time:", round(avg_response, 2))

    print("\nGantt Chart:")
    for name, start, end in gantt:
        print(f"| {name} ", end="")
    print("|")

    if gantt:
        print(gantt[0][1], end="")
        for _, _, end in gantt:
            print(f"{' ' * 3}{end}", end="")
        print()


def main():
    try:
        processes, quantum = read_input()

        if not processes:
            print("No processes found in input.txt")
            return

        if any(p.burst <= 0 or p.arrival < 0 for p in processes):
            print("Invalid process data.")
            return

        print("CPU Scheduling Simulator")
        print("Quantum value:", quantum)

        fcfs_results, fcfs_gantt = fcfs(processes)
        display_results(
            "FCFS Scheduling",
            processes,
            fcfs_results,
            fcfs_gantt
        )

        srtf_results, srtf_gantt = srtf(processes)
        display_results(
            "SRTF Scheduling",
            processes,
            srtf_results,
            srtf_gantt
        )

    except FileNotFoundError:
        print("Error: input.txt file not found.")
    except ValueError:
        print("Error: Please check the input file format.")


if __name__ == "__main__":
    main()
