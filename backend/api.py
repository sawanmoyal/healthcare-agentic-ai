# api.py

from fastapi import FastAPI
from pydantic import BaseModel

from agent import HealthcarePlannerAgent


# Create FastAPI app
app = FastAPI(title="Healthcare Planning Assistant Agent")


# Initialize agent
agent = HealthcarePlannerAgent()


# Request model
class GoalRequest(BaseModel):
    goal: str


# Home route
@app.get("/")
def home():
    return {"message": "Healthcare AI Agent is running"}


# Main planning endpoint
@app.post("/plan")
def create_plan(request: GoalRequest):

    goal = request.goal

    plan = agent.run(goal)

    return {
        "goal": goal,
        "execution_plan": plan
    }
