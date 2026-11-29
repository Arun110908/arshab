from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..deps import current_user
from ..models import ProjectTaskProgress, User, LearningEvent

router = APIRouter(prefix="/api/projects", tags=["projects"])

PROJECTS = [
("python-expense-tracker","Python Expense Tracker","Beginner","Python, JSON, CLI","Build a command-line app to record expenses and calculate spending summaries.",["Plan the expense data structure","Add and validate expense entries","Save and load expenses using JSON","Generate category-wise spending reports"]),
("weather-dashboard","Weather Dashboard","Beginner","Python, APIs, HTML, CSS","Create a dashboard that displays weather information from a public API.",["Understand HTTP requests and JSON","Fetch weather data from an API","Handle loading and error states","Display weather details in a responsive UI"]),
("student-management-api","Student Management API","Beginner","Python, FastAPI, SQLite","Build a REST API to manage student records.",["Design student data fields","Create CRUD API endpoints","Add input validation and error handling","Test endpoints and document the API"]),
("portfolio-website","Developer Portfolio","Beginner","HTML, CSS, JavaScript","Create a responsive portfolio to present skills and projects.",["Build the page structure","Create responsive styling","Add project and contact sections","Test accessibility and mobile layout"]),
("ecommerce-backend","E-commerce Backend","Intermediate","Python, FastAPI, PostgreSQL","Build backend services for products, carts and orders.",["Design product and order models","Create product and cart endpoints","Implement order validation","Write API tests and documentation"]),
("data-analysis-dashboard","Data Analysis Dashboard","Intermediate","Python, Pandas, Matplotlib","Analyze a dataset and communicate insights through charts.",["Choose and inspect a dataset","Clean missing and inconsistent values","Analyze useful trends","Create charts and explain findings"]),
("house-price-predictor","House Price Predictor","Intermediate","Python, Pandas, Scikit-learn","Train and evaluate a regression model on housing data.",["Explore and prepare the dataset","Create training and test sets","Train a regression model","Evaluate errors and explain limitations"]),
("spam-classifier","Spam Message Classifier","Intermediate","Python, NLP, Scikit-learn","Classify text messages as spam or legitimate.",["Prepare and label text data","Transform text into numerical features","Train and evaluate a classifier","Review false positives and false negatives"]),
("image-classifier","Image Classification App","Advanced","Python, PyTorch, Computer Vision","Train an image classifier and build a simple prediction interface.",["Organize and inspect image data","Prepare transformations and data loaders","Train and evaluate a model","Build an image prediction interface"]),
("sentiment-analyzer","Sentiment Analysis Tool","Advanced","Python, NLP, Transformers","Analyze sentiment in text and summarize model performance.",["Prepare a text dataset","Build a baseline sentiment model","Evaluate results across classes","Create an interface for text analysis"]),
("rag-document-assistant","RAG Document Assistant","Advanced","Python, Embeddings, Vector Search, LLM","Build a question-answering assistant grounded in supplied documents.",["Extract and clean document text","Split text into useful chunks","Create embeddings and retrieve relevant chunks","Generate answers with source references"]),
("ai-agent-workflow","AI Agent Workflow","Advanced","Python, LangGraph, Tool Calling","Create a controlled multi-step AI workflow with tool use.",["Define workflow state and objectives","Create bounded tools and validation","Connect workflow steps and error handling","Test outputs and add traceable logs"]),
]

def make_project(row):
    slug,title,level,stack,description,tasks = row
    return {"slug":slug,"title":title,"level":level,"stack":stack,"description":description,
            "outcome":"A working project with documented implementation and tests.",
            "prerequisites":"Complete the relevant fundamentals and review the project requirements.",
            "tasks":[{"id":i+1,"title":t} for i,t in enumerate(tasks)]}

@router.get("")
def list_projects(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.scalars(select(ProjectTaskProgress).where(ProjectTaskProgress.user_id == user.id)).all()
    done = {(r.project_slug, r.task_id) for r in rows}
    result = []
    for row in PROJECTS:
        p = make_project(row)
        completed = sum((p["slug"], t["id"]) in done for t in p["tasks"])
        result.append({**p, "completed_tasks":completed,
                       "progress":round(completed*100/len(p["tasks"]))})
    return result

@router.get("/{slug}")
def get_project(slug: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = next((x for x in PROJECTS if x[0] == slug), None)
    if row is None:
        raise HTTPException(404, "Project not found")
    p = make_project(row)
    rows = db.scalars(select(ProjectTaskProgress).where(
        ProjectTaskProgress.user_id == user.id,
        ProjectTaskProgress.project_slug == slug)).all()
    done = {r.task_id for r in rows}
    p["tasks"] = [{**t, "completed":t["id"] in done} for t in p["tasks"]]
    p["completed_tasks"] = len(done)
    p["progress"] = round(len(done)*100/len(p["tasks"]))
    return p

@router.post("/{slug}/tasks/{task_id}/complete")
def complete_project_task(slug: str, task_id: int, db: Session = Depends(get_db),
                          user: User = Depends(current_user)):
    row = next((x for x in PROJECTS if x[0] == slug), None)
    if row is None:
        raise HTTPException(404, "Project not found")
    task_ids = {i+1 for i in range(len(row[5]))}
    if task_id not in task_ids:
        raise HTTPException(404, "Project task not found")
    existing = db.scalar(select(ProjectTaskProgress).where(
        ProjectTaskProgress.user_id == user.id,
        ProjectTaskProgress.project_slug == slug,
        ProjectTaskProgress.task_id == task_id))
    if existing is None:
        db.add(ProjectTaskProgress(user_id=user.id, project_slug=slug, task_id=task_id))
        db.add(LearningEvent(user_id=user.id, kind="project_task_completed", seconds=0))
        db.commit()
    completed = db.scalars(select(ProjectTaskProgress).where(
        ProjectTaskProgress.user_id == user.id,
        ProjectTaskProgress.project_slug == slug)).all()
    return {"completed":True,"completed_tasks":len(completed),
            "total_tasks":len(row[5]),"progress":round(len(completed)*100/len(row[5]))}
