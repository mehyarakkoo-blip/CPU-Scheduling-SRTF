
from dataclasses import dataclass


@dataclass
class Process:
    name: str
    arrival: int
    burst: int
    priority: int = 0


processes = [
    Process("P1", 0, 5, 3),
    Process("P2", 1, 3, 1),
    Process("P3", 3, 8, 2)
]


def show_results(title, results, gantt):
    print("\n" + "=" * 45)
    print(title)
    print("=" * 45)

    print("Process | Completion | Turnaround | Waiting | Response")

    for name, r in results.items():
        print(
            name, "|",
            r["completion"], "|",
            r["turnaround"], "|",
            r["waiting"], "|",
            r["response"]
        )

    print("\nAverage Waiting:",
          round(sum(r["waiting"] for r in results.values()) / len(results), 2))

    print("Average Turnaround:",
          round(sum(r["turnaround"] for r in results.values()) / len(results), 2))

    print("Average Response:",
          round(sum(r["response"] for r in results.values()) / len(results), 2))

    print("\nGantt Chart:")
    for name, start, end in gantt:
        print(f"| {name} ", end="")
    print("|")

    print(gantt[0][1], end="")
    for _, _, end in gantt:
        print("    ", end=str(end))
    print()


def fcfs():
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


def srtf():
    time = 0
    remaining = {p.name: p.burst for p in processes}
    first_start = {}
    completion = {}
    gantt = []
    current = None
    segment_start = 0

    while len(completion) < len(processes):
        available = [
            p for p in processes
            if p.arrival <= time and remaining[p.name] > 0
        ]

        if not available:
            if current is not None:
                gantt.append((current, segment_start, time))
                current = None

            next_time = min(
                p.arrival for p in processes
                if remaining[p.name] > 0
            )
            gantt.append(("IDLE", time, next_time))
            time = next_time
            continue

        selected = min(
            available,
            key=lambda p: (remaining[p.name], p.arrival, p.name)
        )

        if current != selected.name:
            if current is not None:
                gantt.append((current, segment_start, time))

            current = selected.name
            segment_start = time

        if selected.name not in first_start:
            first_start[selected.name] = time

        remaining[selected.name] -= 1
        time += 1

        if remaining[selected.name] == 0:
            completion[selected.name] = time

    if current is not None:
        gantt.append((current, segment_start, time))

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


print("CPU SCHEDULING SIMULATOR")
print("Processes: P1, P2, P3")

fcfs_results, fcfs_gantt = fcfs()
show_results("FCFS SCHEDULING", fcfs_results, fcfs_gantt)

srtf_results, srtf_gantt = srtf()
show_results("SRTF SCHEDULING", srtf_results, srtf_gantt)
