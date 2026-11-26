import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from collections import deque

def get_disk_input():
    size = int(input("Enter disk size (number of cylinders): "))
    head = int(input("Enter initial head position: "))
    requests = list(map(int, input("Enter request queue separated by spaces: ").split()))
    direction = input("Enter direction (left/right): ").strip().lower()

    if size < 2:
        raise ValueError("Disk size must be at least 2.")
    if not 0 <= head < size:
        raise ValueError("Head position must be inside the disk range.")
    if not requests:
        raise ValueError("Request queue cannot be empty.")
    if any(value < 0 or value >= size for value in requests):
        raise ValueError("Every request must be inside the disk range.")
    if direction not in ("left", "right"):
        raise ValueError("Direction must be left or right.")

    return size, head, requests, direction

def disk_fcfs(head, requests, size, direction):
    return [head] + requests[:]

def disk_sstf(head, requests, size, direction):
    remaining = requests[:]
    order = [head]
    current = head

    while remaining:
        chosen = min(remaining, key=lambda value: abs(value - current))
        order.append(chosen)
        remaining.remove(chosen)
        current = chosen

    return order

def disk_scan(head, requests, size, direction):
    left = sorted([value for value in requests if value < head])
    right = sorted([value for value in requests if value >= head])
    order = [head]

    if direction == "right":
        order += right
        if order[-1] != size - 1:
            order.append(size - 1)
        order += left[::-1]
    else:
        order += left[::-1]
        if order[-1] != 0:
            order.append(0)
        order += right

    return order

def disk_cscan(head, requests, size, direction):
    left = sorted([value for value in requests if value < head])
    right = sorted([value for value in requests if value >= head])
    order = [head]

    if direction == "right":
        order += right
        if order[-1] != size - 1:
            order.append(size - 1)
        order.append(0)
        order += left
    else:
        order += left[::-1]
        if order[-1] != 0:
            order.append(0)
        order.append(size - 1)
        order += right[::-1]

    return order

def disk_look(head, requests, size, direction):
    left = sorted([value for value in requests if value < head])
    right = sorted([value for value in requests if value >= head])
    if direction == "right":
        return [head] + right + left[::-1]
    return [head] + left[::-1] + right

def movement(order):
    return sum(abs(order[i] - order[i - 1]) for i in range(1, len(order)))

def show_disk_steps(name, order):
    positions = list(range(len(order)))
    fig, ax = plt.subplots(figsize=(10, 4))
    plt.subplots_adjust(bottom=0.25)
    current_step = [1]

    def draw():
        ax.clear()
        shown = current_step[0]
        ax.plot(positions[:shown + 1], order[:shown + 1], marker="o", linewidth=2)
        ax.set_title(f"{name} - Step {shown} of {len(order) - 1}")
        ax.set_xlabel("Request order")
        ax.set_ylabel("Cylinder number")
        ax.set_xticks(positions)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.set_ylim(min(order) - 5, max(order) + 5)
        for i in range(shown + 1):
            ax.annotate(str(order[i]), (positions[i], order[i]), xytext=(0, 8),
                        textcoords="offset points", ha="center")
        fig.canvas.draw_idle()

    def previous(event):
        current_step[0] = max(1, current_step[0] - 1)
        draw()

    def next_step(event):
        current_step[0] = min(len(order) - 1, current_step[0] + 1)
        draw()

    def autoplay(event):
        for step in range(current_step[0] + 1, len(order)):
            current_step[0] = step
            draw()
            plt.pause(0.55)

    previous_ax = plt.axes([0.18, 0.07, 0.18, 0.09])
    next_ax = plt.axes([0.41, 0.07, 0.18, 0.09])
    auto_ax = plt.axes([0.64, 0.07, 0.18, 0.09])
    previous_button = Button(previous_ax, "Previous")
    next_button = Button(next_ax, "Next")
    auto_button = Button(auto_ax, "Auto Play")
    previous_button.on_clicked(previous)
    next_button.on_clicked(next_step)
    auto_button.on_clicked(autoplay)
    draw()
    plt.show()

def run_disk_part():
    size, head, requests, direction = get_disk_input()
    algorithms = {
        "FCFS": disk_fcfs(head, requests, size, direction),
        "SSTF": disk_sstf(head, requests, size, direction),
        "SCAN": disk_scan(head, requests, size, direction),
        "C-SCAN": disk_cscan(head, requests, size, direction),
        "LOOK": disk_look(head, requests, size, direction)
    }

    totals = {}
    for name, order in algorithms.items():
        total = movement(order)
        totals[name] = total
        print(f"\n{name}")
        print("Service sequence:", " -> ".join(map(str, order)))
        print("Total head movement:", total)

    names = list(totals.keys())
    values = list(totals.values())
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(names, values)
    ax.set_title("Disk Scheduling Head Movement Comparison")
    ax.set_ylabel("Total head movement (cylinders)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()

    selected = input("Enter algorithm to view step-by-step (FCFS/SSTF/SCAN/C-SCAN/LOOK): ").strip().upper()
    if selected in algorithms:
        show_disk_steps(selected, algorithms[selected])
    else:
        print("No step-by-step view selected.")

def get_processes():
    count = int(input("\nHow many processes? "))
    if count < 1:
        raise ValueError("At least one process is required.")

    data = []
    for i in range(count):
        print(f"\nProcess {i + 1}")
        pid = input("Process ID: ").strip()
        arrival = int(input("Arrival time: "))
        burst = int(input("Burst time: "))
        priority = int(input("Priority: "))
        if not pid or arrival < 0 or burst <= 0:
            raise ValueError("Enter a valid ID, non-negative arrival and positive burst time.")
        if any(p["pid"] == pid for p in data):
            raise ValueError("Process IDs must be unique.")
        data.append({"pid": pid, "arrival": arrival, "burst": burst, "priority": priority})
    return data

def cpu_fcfs(data):
    jobs = sorted(data, key=lambda p: p["arrival"])
    time = 0
    timeline = []
    metrics = {}

    for p in jobs:
        if time < p["arrival"]:
            timeline.append(("Idle", time, p["arrival"]))
            time = p["arrival"]
        start = time
        time += p["burst"]
        timeline.append((p["pid"], start, time))
        finish = time
        turnaround = finish - p["arrival"]
        metrics[p["pid"]] = (finish, turnaround, turnaround - p["burst"], start - p["arrival"])

    return timeline, metrics

def cpu_priority(data):
    jobs = sorted(data, key=lambda p: p["arrival"])
    ready = []
    timeline = []
    metrics = {}
    time = 0
    index = 0

    while len(metrics) < len(jobs):
        while index < len(jobs) and jobs[index]["arrival"] <= time:
            ready.append(jobs[index])
            index += 1

        if not ready:
            if index < len(jobs):
                timeline.append(("Idle", time, jobs[index]["arrival"]))
                time = jobs[index]["arrival"]
                continue

        current = min(ready, key=lambda p: (p["priority"], p["arrival"]))
        ready.remove(current)
        start = time
        time += current["burst"]
        timeline.append((current["pid"], start, time))
        finish = time
        turnaround = finish - current["arrival"]
        waiting = turnaround - current["burst"]
        response = start - current["arrival"]
        metrics[current["pid"]] = (finish, turnaround, waiting, response)

    return timeline, metrics

def show_cpu_gantt(timeline, title):
    fig, ax = plt.subplots(figsize=(11, 3))
    palette = ["#4e79a7", "#f28e2b", "#59a14f", "#e15759", "#b07aa1", "#76b7b2"]
    process_ids = list(dict.fromkeys(item[0] for item in timeline if item[0] != "Idle"))
    colors = {pid: palette[i % len(palette)] for i, pid in enumerate(process_ids)}
    colors["Idle"] = "#bdbdbd"
    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title(title)
    ax.set_xlim(0, timeline[-1][2] + 1)
    ax.set_ylim(-0.7, 0.7)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()

    for label, start, end in timeline:
        ax.barh(0, end - start, left=start, height=0.5, color=colors[label], edgecolor="black")
        ax.text((start + end) / 2, 0, label, ha="center", va="center", color="white", weight="bold")
        ax.text(start, -0.38, str(start), ha="center", fontsize=8)
        fig.canvas.draw_idle()
        plt.pause(0.35)

    ax.text(timeline[-1][2], -0.38, str(timeline[-1][2]), ha="center", fontsize=8)
    plt.show()

def print_cpu_metrics(metrics):
    print("\nPROCESS PERFORMANCE")
    print("-" * 72)
    print(f"{'Process':<12}{'Completion':<14}{'Turnaround':<14}{'Waiting':<12}{'Response':<12}")
    for pid, values in metrics.items():
        print(f"{pid:<12}{values[0]:<14}{values[1]:<14}{values[2]:<12}{values[3]:<12}")
    print("-" * 72)
    print("Average turnaround time:", round(sum(v[1] for v in metrics.values()) / len(metrics), 2))
    print("Average waiting time:", round(sum(v[2] for v in metrics.values()) / len(metrics), 2))

def run_cpu_part():
    data = get_processes()
    timeline, metrics = cpu_fcfs(data)
    show_cpu_gantt(timeline, "CPU Scheduling - FCFS")
    print_cpu_metrics(metrics)

    timeline, metrics = cpu_priority(data)
    show_cpu_gantt(timeline, "CPU Scheduling - Priority (Non-preemptive)")
    print_cpu_metrics(metrics)
    print("A smaller priority number represents a higher priority.")

def main():
    print("OPERATING SYSTEM SCHEDULING VISUALIZER")
    print("1. Disk Scheduling")
    print("2. CPU Scheduling")
    choice = input("Choose an option: ").strip()

    try:
        if choice == "1":
            run_disk_part()
        elif choice == "2":
            run_cpu_part()
        else:
            print("Please choose 1 or 2.")
    except ValueError as error:
        print("Input error:", error)

if __name__ == "__main__":
    main()
