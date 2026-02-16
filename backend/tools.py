# tools.py


class ResourceChecker:

    def __init__(self):

        # Mock hospital resources
        self.resources = {
            "doctor": True,
            "lab": True,
            "medicine": True
        }


    def check(self, tasks):

        valid_tasks = []

        for task in tasks:

            if "doctor" in task.lower() and not self.resources["doctor"]:
                print("Doctor not available:", task)

            elif "test" in task.lower() and not self.resources["lab"]:
                print("Lab not available:", task)

            elif "medicine" in task.lower() and not self.resources["medicine"]:
                print("Medicine unavailable:", task)

            else:
                valid_tasks.append(task)

        return valid_tasks



class Scheduler:

    def schedule(self, tasks):

        schedule = []

        start_time = 9  # 9 AM

        for task in tasks:
            schedule.append(f"{start_time}:00 - {task}")
            start_time += 1

        return schedule
