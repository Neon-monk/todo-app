from datetime import datetime
import sys

def normalize_name(name):
    return name.strip().casefold()

def find_task(tasks, name):
    name_key = normalize_name(name)
    return next(
        (task for task in tasks if normalize_name(task["name"]) == name_key),
        None,
    )

def main():
    # Initialize task list
    tasks = []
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
            "7. Exit\n",
            sep="\n"
        )

        # Prompt again until user enters an action from 1 to 7
        while True:
            choice = input("What would you like to do?  Enter a number: ").strip()
            if choice in {"1", "2", "3", "4", "5", "6", "7"}:
                action = int(choice)
                break
            print("\nINVALID CHOICE. PLEASE ENTER A NUMBER BETWEEN 1 AND 7.\n")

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
            sys.exit()

# Option functions
# 1. Add task
def add_task(tasks, weekdays):
    task_name = input("Name of task: ").strip().capitalize()

    print(
        "\n1. Monday",
        "2. Tuesday",
        "3. Wednesday",
        "4. Thursday",
        "5. Friday",
        "6. Saturday",
        "7. Sunday\n",
        sep="\n"
    )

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
    tasks.append({"name": task_name, "weekday": task_day, "completed": False})

# 2. Add subtask
def add_subtask(tasks):
    while True:
        task_name = input("Name of task: ").strip().capitalize()
        task = find_task(tasks, task_name)

        if task is not None:
            break

        print("\nTHAT TASK DOES NOT EXIST\n")

    subtasks = task.setdefault("subtask", [])

    while True:
        subtask_name = input("Name of subtask: ").strip().capitalize()

        if normalize_name(subtask_name) not in [
            normalize_name(subtask) for subtask in subtasks
        ]:
            subtasks.append(subtask_name)
            return

        print("\nTHAT SUBTASK ALREADY EXISTS\n")

# 3. Complete task
def complete_task(tasks):
    task_name = input("Name of task: ").strip()
    task = find_task(tasks, task_name)

    if task is None:
        print("\nTHAT TASK DOES NOT EXIST")
        return

    if task["completed"]:
        print(f"\nTHAT TASK WAS ALREADY COMPLETED ON {task.get('completed_at', 'unknown')}")
        return

    task["completed"] = True
    task["completed_at"] = datetime.now().strftime("%m/%d/%y - %I:%M %p")
    print(f"\n{task['name']} marked as complete")


# 4. Remove task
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
    print(f"\n{task['name']} removed")


# 5. View current tasks
def print_current_tasks(tasks, weekdays):
    sorted_current_tasks = sorted(
        (task for task in tasks if not task["completed"]),
        key=lambda task: weekdays.index(task["weekday"]),
    )

    if not sorted_current_tasks:
        print("NO CURRENT TASKS TO DISPLAY")
        return
    
    # Print sorted current tasks
    current_weekday = None
    for task in sorted_current_tasks:
        if task["weekday"] != current_weekday:
            if current_weekday is not None:
                print("--------------------------------")

            current_weekday = task["weekday"]
            print(current_weekday)

        print(f"• {task['name']}")

        for subtask in task.get("subtask", []):
            print(f"  • {subtask}")

    print("--------------------------------")


# 6. View completed tasks
def print_completed_tasks(tasks, weekdays):
    sorted_completed_tasks = sorted(
            (task for task in tasks if task["completed"]),
            key=lambda task: weekdays.index(task["weekday"]),
    )
    
    if not sorted_completed_tasks:
        print("NO COMPLETED TASKS TO DISPLAY")
        return
    
    # Print sorted completed tasks
    for number, task in enumerate(sorted_completed_tasks, start=1):
        print(
            f"TASK #{number}\n"
            f"{task['weekday']}\n"
            f"{task['name']}\n"
            f"Completed: {task.get('completed_at', 'Unknown')}"
        )

        for subtask in task.get("subtask", []):
            print(f"  • {subtask}")

        print("--------------------------------")

if __name__ == "__main__":
    main()