from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..deps import current_user
from ..models import QuizAttempt, LearningEvent, User

router = APIRouter(prefix="/api/quizzes", tags=["quizzes"])

BANK = {
 "python-basics": {"title":"Python Basics","questions":[
  {"id":1,"question":"Which keyword defines a function in Python?","options":["func","def","function","define"],"answer":1,"explanation":"Python uses def to define functions."},
  {"id":2,"question":"Which data type stores True or False?","options":["str","int","bool","list"],"answer":2,"explanation":"bool represents Boolean values."},
  {"id":3,"question":"What does len([1,2,3]) return?","options":["2","3","4","None"],"answer":1,"explanation":"len returns the number of items."},
  {"id":4,"question":"Which symbol starts a comment?","options":["//","#","/*","--"],"answer":1,"explanation":"Python single-line comments start with #."},
  {"id":5,"question":"Which collection is ordered and mutable?","options":["tuple","set","list","frozenset"],"answer":2,"explanation":"Lists preserve order and can be changed."}]},
 "javascript-basics": {"title":"JavaScript Basics","questions":[
  {"id":1,"question":"Which keyword declares a block-scoped variable that can be reassigned?","options":["var","let","const","static"],"answer":1,"explanation":"let declares a reassignable block-scoped variable."},
  {"id":2,"question":"Which operator checks strict equality?","options":["=","==","===","!="],"answer":2,"explanation":"=== compares value and type."},
  {"id":3,"question":"Which method adds an item to the end of an array?","options":["push()","pop()","shift()","slice()"],"answer":0,"explanation":"push appends one or more items."},
  {"id":4,"question":"Which value represents intentional absence?","options":["undefined","null","false","0"],"answer":1,"explanation":"null is an intentional empty value."},
  {"id":5,"question":"Which syntax creates an arrow function?","options":["function =>","->","() =>","<>"],"answer":2,"explanation":"Arrow functions use the => syntax."}]}
}

class Submission(BaseModel):
    answers: dict[int, int]

@router.get("")
def list_quizzes(user: User = Depends(current_user), db: Session = Depends(get_db)):
    history = db.scalars(select(QuizAttempt).where(QuizAttempt.user_id == user.id)).all()
    return [{"slug":slug,"title":q["title"],"questions":len(q["questions"]),
             "attempts":sum(a.quiz_slug == slug for a in history),
             "best_score":max([a.score for a in history if a.quiz_slug == slug], default=0)}
            for slug,q in BANK.items()]

@router.get("/{slug}")
def get_quiz(slug: str, user: User = Depends(current_user)):
    quiz = BANK.get(slug)
    if not quiz:
        raise HTTPException(404, "Quiz not found")
    return {"slug":slug,"title":quiz["title"],"questions":[
        {"id":q["id"],"question":q["question"],"options":q["options"]}
        for q in quiz["questions"]]}

@router.post("/{slug}/submit")
def submit_quiz(slug: str, body: Submission, db: Session = Depends(get_db),
                user: User = Depends(current_user)):
    quiz = BANK.get(slug)
    if not quiz:
        raise HTTPException(404, "Quiz not found")
    questions = quiz["questions"]
    options_by_id = {q["id"]: q["options"] for q in questions}
    valid_ids = set(options_by_id)
    if set(body.answers) != valid_ids or any(
        not isinstance(v, int) or v < 0 or v >= len(options_by_id[qid])
        for qid, v in body.answers.items()
    ):
        raise HTTPException(422, "Submit one valid option for every question")
    score = sum(body.answers[q["id"]] == q["answer"] for q in questions)
    attempt = QuizAttempt(user_id=user.id, quiz_slug=slug, score=score,
                          total=len(questions), answers={str(k):v for k,v in body.answers.items()})
    db.add(attempt)
    db.add(LearningEvent(user_id=user.id, kind="quiz_attempt", seconds=0))
    db.commit()
    return {"attempt_id":attempt.id,"score":score,"total":len(questions),
            "percent":round(score * 100 / len(questions)),
            "results":[{"id":q["id"],"correct":body.answers[q["id"]] == q["answer"],
                        "correct_option":q["answer"],"explanation":q["explanation"]}
                       for q in questions]}

@router.get("/history/{slug}")
def quiz_history(slug: str, db: Session = Depends(get_db),
                 user: User = Depends(current_user)):
    if slug not in BANK:
        raise HTTPException(404, "Quiz not found")
    rows = db.scalars(select(QuizAttempt).where(
        QuizAttempt.user_id == user.id, QuizAttempt.quiz_slug == slug
    ).order_by(QuizAttempt.completed_at.desc())).all()
    return [{"id":r.id,"score":r.score,"total":r.total,"percent":round(r.score*100/r.total),
             "completed_at":r.completed_at} for r in rows]
