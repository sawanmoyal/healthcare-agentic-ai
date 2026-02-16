# agent.py

import re
import json
import os

from tools import ResourceChecker, Scheduler
from transformers import T5Tokenizer, T5ForConditionalGeneration


class HealthcarePlannerAgent:

    def __init__(self):

        self.resource_checker = ResourceChecker()
        self.scheduler = Scheduler()

        # Load FLAN-T5
        self.tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-base")
        self.model = T5ForConditionalGeneration.from_pretrained(
            "google/flan-t5-base"
        )

        # Memory file
        self.memory_file = "memory.json"

        # Load memory
        self.memory = self.load_memory()


    # =========================
    # MEMORY SYSTEM
    # =========================
    def load_memory(self):

        if os.path.exists(self.memory_file):

            with open(self.memory_file, "r") as f:
                return json.load(f)

        return {}


    def save_to_memory(self, goal, tasks):

        self.memory[goal] = tasks

        with open(self.memory_file, "w") as f:
            json.dump(self.memory, f, indent=4)


    # =========================
    # AI GENERATION
    # =========================
    def generate_tasks_with_ai(self, goal):

        prompt = f"""
You are a healthcare planning assistant.

Create a step-by-step medical plan for:

{goal}

Rules:
- Give 6 to 8 steps
- Numbered format
- Practical medical tasks
- No explanations

Example:
1. Check symptoms
2. Review history
3. Perform tests
4. Consult doctor
5. Prescribe medicine
6. Follow-up

Now generate:
"""

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            max_length=512,
            truncation=True
        )

        outputs = self.model.generate(
            **inputs,
            max_new_tokens=200,
            do_sample=False
        )

        text = self.tokenizer.decode(
            outputs[0],
            skip_special_tokens=True
        )

        tasks = []

        parts = re.split(r"\d+\.\s*", text)

        for part in parts:

            part = part.strip()

            if len(part) > 5:
                tasks.append(part)

        return tasks


    # =========================
    # OPTIMIZATION ENGINE
    # =========================
    def optimize_and_order_tasks(self, tasks):

        priority_rules = {
            "check": 1,
            "measure": 1,
            "diagnose": 1,

            "review": 2,
            "history": 2,

            "test": 3,
            "blood": 3,

            "consult": 4,
            "discuss": 4,

            "prescribe": 5,
            "medicine": 5,

            "schedule": 6,
            "follow": 6
        }

        def priority(task):

            task = task.lower()

            for k, v in priority_rules.items():

                if k in task:
                    return v

            return 10


        # Remove duplicates
        tasks = list(dict.fromkeys(tasks))

        # Sort
        tasks.sort(key=priority)

        return tasks


    # =========================
    # QUALITY CHECK
    # =========================
    def validate_plan_quality(self, tasks):

        # Minimum tasks
        if len(tasks) < 4:
            return False

        keywords = ["test", "consult", "prescribe", "review"]

        score = 0

        for t in tasks:

            for k in keywords:

                if k in t.lower():
                    score += 1

        # Need at least 2 medical steps
        if score < 2:
            return False

        return True


    # =========================
    # MAIN AGENT LOOP
    # =========================
    def run(self, goal):

        print("\n[Agent] Processing goal...")

        # Step 1: Check memory
        if goal in self.memory:

            print("[Agent] Using memory...")

            tasks = self.memory[goal]

        else:

            print("[Agent] Generating new plan...")

            # Step 2: AI generation
            tasks = self.generate_tasks_with_ai(goal)

            # Step 3: Optimization
            tasks = self.optimize_and_order_tasks(tasks)

            # Step 4: Self-correction
            if not self.validate_plan_quality(tasks):

                print("[Agent] Plan weak, regenerating...")

                tasks = self.generate_tasks_with_ai(goal)
                tasks = self.optimize_and_order_tasks(tasks)

            # Save to memory
            self.save_to_memory(goal, tasks)


        print("[Agent] Final Tasks:")

        for t in tasks:
            print(" -", t)


        # Step 5: Resource validation
        print("\n[Agent] Validating Resources...")

        available_tasks = self.resource_checker.check(tasks)


        # Step 6: Scheduling
        print("\n[Agent] Creating Schedule...")

        plan = self.scheduler.schedule(available_tasks)

        return plan
