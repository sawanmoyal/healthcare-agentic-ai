# main.py

from agent import HealthcarePlannerAgent


def main():

    print("=== Healthcare Planning Assistant Agent ===\n")

    agent = HealthcarePlannerAgent()

    goal = input("Enter your healthcare goal: ")

    plan = agent.run(goal)

    if plan is None:
        print("ERROR: Agent returned no plan")
        return

    print("\n=== Final Execution Plan ===\n")

    for step in plan:
        print("->", step)


if __name__ == "__main__":
    main()
