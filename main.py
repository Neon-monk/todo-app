import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

@dataclass
class Task:
    name: str
    weekday: str
    completed: bool = False
    completed_at: str | None = None
    subtasks: list[str] = field(default_factory=list)

TASKS_FILE = Path(__file__).with_name("tasks.json")

def load_tasks():
    try:
        with TASKS_FILE.open(encoding="utf-8") as file:
            task_data = json.load(file)
            return [Task(**item) for item in task_data]
    except FileNotFoundError:
        return []

def save_tasks(tasks):
    with TASKS_FILE.open("w", encoding="utf-8") as file:
        task_data = []
        for task in tasks:
            task_data.append(asdict(task))

        json.dump(task_data, file, indent=2)

# Removes spaces and converts to lowercase (case-insensitive comparison)
def normalize_name(name):
    return name.strip().casefold()

def find_task(tasks, name):
    name_key = normalize_name(name)
    return next(
    (task for task in tasks if normalize_name(task.name) == name_key),
    None,
)

def main():
    # Initialize task list
    tasks = load_tasks()
    WEEKDAYS = (
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    )
    
    # Automatically display tasks at start
    print_current_tasks(tasks, WEEKDAYS)
    
    while True:
        # Prompt user for next action
        print(
            "\n1. Add task",
            "2. Add subtask",
            "3. Complete task",
            "4. Remove task",
            "5. View current tasks",
            "6. View completed tasks",
            "7. Edit task (change weekday)",
            "8. Exit\n",
            sep="\n"
        )

        # Prompt again until user enters an action from 1 to 8
        while True:
            choice = input("What would you like to do?  Enter a number: ").strip()
            if choice in {"1", "2", "3", "4", "5", "6", "7", "8"}:
                action = int(choice)
                break
            print("\nINVALID CHOICE. PLEASE ENTER A NUMBER BETWEEN 1 AND 8.\n")

        print()

        if action == 1:
            add_task(tasks, WEEKDAYS)
        elif action == 2:
            add_subtask(tasks)
        elif action == 3:
            complete_task(tasks)
        elif action == 4:
            remove_task(tasks)
        elif action == 5:
            print_current_tasks(tasks, WEEKDAYS)
        elif action == 6:
            print_completed_tasks(tasks, WEEKDAYS)
        elif action == 7:
            edit_task(tasks, WEEKDAYS)
        elif action == 8:
            sys.exit()

        if action in {1, 2, 3, 4, 7}:
            save_tasks(tasks)

# Option functions
# 1
def add_task(tasks, weekdays):
    while True:
        task_name = input("Name of task: ").strip()
        if task_name:
            task_name = task_name.capitalize()
            break
        print("Task name cannot be blank. Please try again.")

    print("\nChoose a weekday:")
    for number, day in enumerate(weekdays, start=1):
        print(f"{number}. {day}")
        
    print()

    # Prompt for weekday number or name and check if valid
    while True:
        weekday_input = input("Weekday: ").strip()
        if weekday_input.isdigit() and 1 <= int(weekday_input) <= len(weekdays):
            task_day = weekdays[int(weekday_input) - 1]
        else:
            task_day = next(
                (day for day in weekdays if day.casefold() == weekday_input.casefold()),
                None,
            )

        if task_day is not None:
            break
        print("\nINVALID WEEKDAY. ENTER A NUMBER OR NAME, SUCH AS 1 OR Monday.\n")

    # Add to tasks
    tasks.append(Task(name=task_name, weekday=task_day))

# 2
def add_subtask(tasks):
    while True:
        task_name = input("Name of task: ").strip().capitalize()
        task = find_task(tasks, task_name)

        if task is not None:
            break

        print("\nTHAT TASK DOES NOT EXIST\n")

    subtasks = task.subtasks

    while True:
        subtask_name = input("Name of subtask: ").strip().capitalize()

        if normalize_name(subtask_name) not in [
            normalize_name(subtask) for subtask in subtasks
        ]:
            subtasks.append(subtask_name)
            return

        print("\nTHAT SUBTASK ALREADY EXISTS\n")

# 3
def complete_task(tasks):
    task_name = input("Name of task: ").strip()
    task = find_task(tasks, task_name)

    if task is None:
        print("\nTHAT TASK DOES NOT EXIST")
        return

    if task.completed:
        print(f"\nTHAT TASK WAS ALREADY COMPLETED ON {task.completed_at or 'unknown'}")
        return

    task.completed = True
    task.completed_at = datetime.now().strftime("%m/%d/%y - %I:%M %p")
    print(f"\n{task.name} marked as complete")

# 4
def remove_task(tasks):
    if not tasks:
        print("\nNO TASKS TO REMOVE")
        return

    task_name = input("Name of task: ").strip()

    task = find_task(tasks, task_name)
    if task is None:
        print("\nTHAT TASK DOES NOT EXIST")
        return

    tasks.remove(task)
    print(f"\n{task.name} removed")

# 5
def edit_task(tasks, weekdays):
    if not tasks:
        print("\nNO TASKS TO EDIT")
        return

    task_name = input("Name of task to edit: ").strip()
    task = find_task(tasks, task_name)

    if task is None:
        print("\nTHAT TASK DOES NOT EXIST")
        return

    while True:
        weekday_input = input("New weekday (number or name): ").strip()

        if weekday_input.isdigit() and 1 <= int(weekday_input) <= len(weekdays):
            task.weekday = weekdays[int(weekday_input) - 1]
            break

        new_weekday = next(
            (day for day in weekdays if day.casefold() == weekday_input.casefold()),
            None,
        )
        if new_weekday is not None:
            task.weekday = new_weekday
            break

        print("\nINVALID WEEKDAY. ENTER A NUMBER OR NAME.\n")

    print(f"\n{task.name} is now scheduled for {task.weekday}")

# 6
def print_current_tasks(tasks, weekdays):
    sorted_current_tasks = sorted(
        (task for task in tasks if not task.completed),
        key=lambda task: weekdays.index(task.weekday),
    )

    if not sorted_current_tasks:
        print("NO CURRENT TASKS TO DISPLAY")
        return
    
    # Print sorted current tasks
    current_weekday = None
    for task in sorted_current_tasks:
        if task.weekday != current_weekday:
            if current_weekday is not None:
                print("--------------------------------")

            current_weekday = task.weekday
            print(current_weekday)

        print(f"• {task.name}")

        for subtask in task.subtasks:
            print(f"  • {subtask}")

    print("--------------------------------")

# 7
def print_completed_tasks(tasks, weekdays):
    sorted_completed_tasks = sorted(
            (task for task in tasks if task.completed),
            key=lambda task: weekdays.index(task.weekday),
    )
    
    if not sorted_completed_tasks:
        print("NO COMPLETED TASKS TO DISPLAY")
        return
    
    # Print sorted completed tasks
    for number, task in enumerate(sorted_completed_tasks, start=1):
        print(
            f"TASK #{number}\n"
            f"{task.weekday}\n"
            f"{task.name}\n"
            f"Completed: {task.completed_at or 'Unknown'}"
        )

        for subtask in task.subtasks:
            print(f"  • {subtask}")

        print("--------------------------------")

if __name__ == "__main__":
    main()