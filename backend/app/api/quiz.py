from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.db import get_db
from ..deps import current_user
from ..models import QuizAttempt, LearningEvent, User

router = APIRouter(prefix="/api/quizzes", tags=["quizzes"])

# Three fresh sets per topic. Question IDs are unique within each quiz.
BANK = {
    "python-basics": {
        "title": "Python Basics",
        "sets": [
            [
                {"id": 1, "question": "Which keyword defines a function in Python?", "options": ["func", "def", "function", "define"], "answer": 1, "explanation": "Python uses def to define a function."},
                {"id": 2, "question": "Which data type stores True or False?", "options": ["str", "int", "bool", "list"], "answer": 2, "explanation": "bool stores Boolean values: True or False."},
                {"id": 3, "question": "What does len([1, 2, 3]) return?", "options": ["2", "3", "4", "None"], "answer": 1, "explanation": "len() returns the number of items."},
                {"id": 4, "question": "Which symbol starts a Python comment?", "options": ["//", "#", "/*", "--"], "answer": 1, "explanation": "A Python single-line comment starts with #."},
                {"id": 5, "question": "Which collection is ordered and mutable?", "options": ["tuple", "set", "list", "frozenset"], "answer": 2, "explanation": "Lists preserve order and can be modified."}
            ],
            [
                {"id": 6, "question": "What is the output of 2 ** 3?", "options": ["6", "8", "9", "5"], "answer": 1, "explanation": "** is the exponentiation operator: 2 × 2 × 2 = 8."},
                {"id": 7, "question": "Which keyword handles an exception?", "options": ["catch", "error", "except", "final"], "answer": 2, "explanation": "Python uses try and except to handle exceptions."},
                {"id": 8, "question": "What does range(3) generate?", "options": ["1, 2, 3", "0, 1, 2", "0, 1, 2, 3", "3 only"], "answer": 1, "explanation": "range(3) generates 0, 1, and 2."},
                {"id": 9, "question": "Which method adds an item to a list?", "options": ["append()", "insert_end()", "addLast()", "push()"], "answer": 0, "explanation": "append() adds an item to the end of a list."},
                {"id": 10, "question": "What does a dictionary store?", "options": ["Only numbers", "Key-value pairs", "Only strings", "Sorted indexes"], "answer": 1, "explanation": "A dictionary stores values using unique keys."}
            ],
            [
                {"id": 11, "question": "What is the purpose of __init__ in a class?", "options": ["Destroy an object", "Initialize an object", "Import a module", "Stop a loop"], "answer": 1, "explanation": "__init__ initializes an instance when it is created."},
                {"id": 12, "question": "What does list comprehension create?", "options": ["A new list", "A dictionary only", "A function", "A class"], "answer": 0, "explanation": "List comprehension creates a list from an iterable."},
                {"id": 13, "question": "Which statement about Python tuples is correct?", "options": ["They are mutable", "They are immutable", "They allow only integers", "They are always sorted"], "answer": 1, "explanation": "Tuples cannot be changed after creation."},
                {"id": 14, "question": "What does a decorator commonly do?", "options": ["Deletes a function", "Wraps or extends function behavior", "Converts Python to HTML", "Creates a database"], "answer": 1, "explanation": "A decorator wraps a callable to add or modify behavior."},
                {"id": 15, "question": "Which structure is commonly used to ensure a resource is cleaned up?", "options": ["with statement", "global statement", "lambda", "break"], "answer": 0, "explanation": "A context manager used with 'with' handles setup and cleanup."}
            ]
        ]
    },
    "javascript-basics": {
        "title": "JavaScript Basics",
        "sets": [
            [
                {"id": 1, "question": "Which keyword declares a block-scoped variable that can be reassigned?", "options": ["var", "let", "const", "static"], "answer": 1, "explanation": "let declares a reassignable block-scoped variable."},
                {"id": 2, "question": "Which operator checks strict equality?", "options": ["=", "==", "===", "!="], "answer": 2, "explanation": "=== compares both value and type."},
                {"id": 3, "question": "Which method adds an item to the end of an array?", "options": ["push()", "pop()", "shift()", "slice()"], "answer": 0, "explanation": "push() appends one or more elements."},
                {"id": 4, "question": "Which value represents intentional absence?", "options": ["undefined", "null", "false", "0"], "answer": 1, "explanation": "null represents an intentional absence of a value."},
                {"id": 5, "question": "Which syntax creates an arrow function?", "options": ["function =>", "->", "() =>", "<>"], "answer": 2, "explanation": "Arrow functions use the => syntax."}
            ],
            [
                {"id": 6, "question": "Which array method creates a new array by transforming each element?", "options": ["forEach()", "map()", "push()", "pop()"], "answer": 1, "explanation": "map() returns a new array containing transformed elements."},
                {"id": 7, "question": "What does typeof [] return in JavaScript?", "options": ["array", "list", "object", "undefined"], "answer": 2, "explanation": "Arrays are objects in JavaScript, so typeof [] returns 'object'."},
                {"id": 8, "question": "Which keyword prevents reassignment of a variable binding?", "options": ["let", "var", "const", "static"], "answer": 2, "explanation": "const prevents reassignment of the binding."},
                {"id": 9, "question": "What does JSON.parse() do?", "options": ["Converts an object to JSON text", "Converts JSON text to a JavaScript value", "Deletes JSON", "Sorts an array"], "answer": 1, "explanation": "JSON.parse() parses JSON text into a JavaScript value."},
                {"id": 10, "question": "Which method removes the last array element?", "options": ["shift()", "slice()", "pop()", "unshift()"], "answer": 2, "explanation": "pop() removes and returns the last element."}
            ],
            [
                {"id": 11, "question": "What does Promise.all() do?", "options": ["Runs only one promise", "Waits for all promises to fulfill or one to reject", "Converts promises to callbacks", "Cancels all promises"], "answer": 1, "explanation": "Promise.all() fulfills when all inputs fulfill and rejects if an input rejects."},
                {"id": 12, "question": "What is a closure?", "options": ["A loop that never ends", "A function retaining access to its lexical scope", "A closed browser tab", "A class without methods"], "answer": 1, "explanation": "A closure retains access to variables from its outer lexical scope."},
                {"id": 13, "question": "What does the spread syntax ... do with an array?", "options": ["Deletes it", "Expands its elements", "Sorts it", "Freezes it"], "answer": 1, "explanation": "Spread syntax expands iterable elements into another expression."},
                {"id": 14, "question": "Which method creates a shallow copy of part of an array without changing the original?", "options": ["splice()", "slice()", "sort()", "reverse()"], "answer": 1, "explanation": "slice() returns a shallow copy of a selected range."},
                {"id": 15, "question": "What does async make a function return?", "options": ["A string always", "A Promise", "An array always", "undefined always"], "answer": 1, "explanation": "An async function always returns a Promise."}
            ]
        ]
    }
}

class Submission(BaseModel):
    answers: dict[int, int]
    set_number: int = Field(default=1, ge=1, le=3)


def get_set(slug: str, set_number: int):
    quiz = BANK.get(slug)
    if not quiz:
        raise HTTPException(404, "Quiz not found")
    if set_number < 1 or set_number > len(quiz["sets"]):
        raise HTTPException(404, "Question set not found")
    return quiz, quiz["sets"][set_number - 1]


def difficulty_for(percent: int) -> str:
    if percent >= 80:
        return "Hard"
    if percent >= 50:
        return "Medium"
    return "Easy"


@router.get("")
def list_quizzes(user: User = Depends(current_user), db: Session = Depends(get_db)):
    history = db.scalars(
        select(QuizAttempt).where(QuizAttempt.user_id == user.id)
    ).all()

    output = []
    for slug, quiz in BANK.items():
        attempts = [a for a in history if a.quiz_slug == slug]
        output.append({
            "slug": slug,
            "title": quiz["title"],
            "questions": len(quiz["sets"][0]),
            "total_sets": len(quiz["sets"]),
            "attempts": len(attempts),
            "best_score": max((a.score for a in attempts), default=0)
        })
    return output


@router.get("/{slug}")
def get_quiz(
    slug: str,
    set_number: int = 1,
    user: User = Depends(current_user)
):
    quiz, questions = get_set(slug, set_number)
    return {
        "slug": slug,
        "title": quiz["title"],
        "set_number": set_number,
        "total_sets": len(quiz["sets"]),
        "difficulty": ["Easy", "Medium", "Hard"][set_number - 1],
        "questions": [
            {
                "id": q["id"],
                "question": q["question"],
                "options": q["options"]
            }
            for q in questions
        ]
    }


@router.post("/{slug}/submit")
def submit_quiz(
    slug: str,
    body: Submission,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    quiz, questions = get_set(slug, body.set_number)

    options_by_id = {q["id"]: q["options"] for q in questions}
    valid_ids = set(options_by_id)

    if set(body.answers) != valid_ids or any(
        not isinstance(value, int)
        or isinstance(value, bool)
        or value < 0
        or value >= len(options_by_id[qid])
        for qid, value in body.answers.items()
    ):
        raise HTTPException(
            422,
            "Answer every question using one valid option."
        )

    score = sum(
        body.answers[q["id"]] == q["answer"]
        for q in questions
    )
    total = len(questions)
    percent = round(score * 100 / total)
    current_difficulty = ["Easy", "Medium", "Hard"][body.set_number - 1]
    recommended = difficulty_for(percent)

    # Metadata is stored inside the existing JSON column.
    # Old quiz attempts remain readable and are not deleted.
    stored_answers = {
        "__meta__": {
            "set_number": body.set_number,
            "difficulty": current_difficulty,
            "recommended_difficulty": recommended,
            "percent": percent
        },
        **{str(k): v for k, v in body.answers.items()}
    }

    attempt = QuizAttempt(
        user_id=user.id,
        quiz_slug=slug,
        score=score,
        total=total,
        answers=stored_answers
    )
    db.add(attempt)
    db.add(LearningEvent(
        user_id=user.id,
        kind="quiz_attempt",
        seconds=0
    ))
    db.commit()
    db.refresh(attempt)

    next_set = body.set_number + 1 if body.set_number < len(quiz["sets"]) else None

    if percent >= 80:
        feedback = "Excellent work! You have a strong understanding of this set."
    elif percent >= 50:
        feedback = "Good progress. Review the explanations and strengthen the concepts."
    else:
        feedback = "Keep practising. Review each explanation before moving to the next set."

    return {
        "attempt_id": attempt.id,
        "score": score,
        "total": total,
        "percent": percent,
        "set_number": body.set_number,
        "difficulty": current_difficulty,
        "recommended_difficulty": recommended,
        "next_set": next_set,
        "feedback": feedback,
        "results": [
            {
                "id": q["id"],
                "correct": body.answers[q["id"]] == q["answer"],
                "correct_option": q["answer"],
                "explanation": q["explanation"]
            }
            for q in questions
        ]
    }


@router.get("/history/{slug}")
def quiz_history(
    slug: str,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    is_engine = slug.endswith("-engine") and slug[:-7] in QUESTION_BANK
    if slug not in BANK and not is_engine:
        raise HTTPException(404, "Quiz not found")

    rows = db.scalars(
        select(QuizAttempt)
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.quiz_slug == slug
        )
        .order_by(QuizAttempt.completed_at.desc())
    ).all()

    history = []
    for row in rows:
        metadata = row.answers.get("__meta__", {}) if isinstance(row.answers, dict) else {}
        levels = metadata.get("difficulty", "Previous attempt")
        if isinstance(levels, list):
            levels = "Mixed" if len(set(levels)) > 1 else (levels[0] if levels else "Mixed")
        history.append({
            "id": row.id,
            "score": row.score,
            "total": row.total,
            "percent": round(row.score * 100 / row.total) if row.total else 0,
            "set_number": metadata.get("set_number", 1),
            "difficulty": levels,
            "recommended_difficulty": metadata.get("recommended_difficulty"),
            "question_count": len(metadata.get("question_ids", [])) or row.total,
            "completed_at": row.completed_at
        })
    return history


# New randomized quiz engine. Legacy endpoints above remain unchanged.
from ..quiz_engine import QUESTION_BANK, select_questions, recommended_difficulty


class EngineSubmission(BaseModel):
    question_ids: list[int]
    answers: dict[int, int]


@router.get("/engine/{language}")
def start_engine_quiz(
    language: str,
    count: int = 5,
    difficulty: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    key = language.lower()
    if key not in QUESTION_BANK:
        raise HTTPException(404, "Quiz language not found")

    if count < 1 or count > 20:
        raise HTTPException(422, "Question count must be between 1 and 20.")

    attempts = db.scalars(
        select(QuizAttempt)
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.quiz_slug == f"{key}-engine",
        )
        .order_by(QuizAttempt.completed_at.desc())
        .limit(3)
    ).all()

    recent_ids = []
    for attempt in attempts:
        meta = attempt.answers.get("__meta__", {})
        recent_ids.extend(meta.get("question_ids", []))

    try:
        questions = select_questions(
            key, count=count, difficulty=difficulty, exclude_ids=recent_ids
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc))

    return {
        "language": key,
        "title": f"{key.title()} Coding Challenge",
        "difficulty": difficulty or "Mixed",
        "total": len(questions),
        "questions": [
            {
                "id": q["id"],
                "topic": q["topic"],
                "difficulty": q["difficulty"],
                "type": q["type"],
                "question": q["question"],
                "options": q["options"],
            }
            for q in questions
        ],
    }


@router.post("/engine/{language}/submit")
def submit_engine_quiz(
    language: str,
    body: EngineSubmission,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    key = language.lower()
    if key not in QUESTION_BANK:
        raise HTTPException(404, "Quiz language not found")

    if not body.question_ids or len(body.question_ids) > 20:
        raise HTTPException(422, "Invalid question list.")

    if len(set(body.question_ids)) != len(body.question_ids):
        raise HTTPException(422, "Duplicate question IDs are not allowed.")

    bank = {q["id"]: q for q in QUESTION_BANK[key]}
    if any(qid not in bank for qid in body.question_ids):
        raise HTTPException(422, "Unknown question ID.")

    if set(body.answers) != set(body.question_ids):
        raise HTTPException(422, "Answer every question before submitting.")

    for qid, answer in body.answers.items():
        if (
            not isinstance(answer, int)
            or isinstance(answer, bool)
            or answer < 0
            or answer >= len(bank[qid]["options"])
        ):
            raise HTTPException(422, "Invalid answer option.")

    questions = [bank[qid] for qid in body.question_ids]
    score = sum(body.answers[q["id"]] == q["answer"] for q in questions)
    total = len(questions)
    percent = round(score * 100 / total)
    recommendation = recommended_difficulty(percent)

    metadata = {
        "question_ids": body.question_ids,
        "topics": [q["topic"] for q in questions],
        "difficulty": [q["difficulty"] for q in questions],
        "question_types": [q["type"] for q in questions],
        "recommended_difficulty": recommendation,
        "percent": percent,
    }

    attempt = QuizAttempt(
        user_id=user.id,
        quiz_slug=f"{key}-engine",
        score=score,
        total=total,
        answers={
            "__meta__": metadata,
            **{str(k): v for k, v in body.answers.items()},
        },
    )
    db.add(attempt)
    db.add(LearningEvent(user_id=user.id, kind="quiz_attempt", seconds=0))
    db.commit()
    db.refresh(attempt)

    return {
        "attempt_id": attempt.id,
        "score": score,
        "total": total,
        "percent": percent,
        "set_number": 1,
        "difficulty": metadata["difficulty"],
        "recommended_difficulty": recommendation,
        "next_set": None,
        "feedback": (
            "Excellent work!" if percent >= 80
            else "Good progress. Review the explanations." if percent >= 50
            else "Keep practising and review each explanation."
        ),
        "results": [
            {
                "id": q["id"],
                "topic": q["topic"],
                "correct": body.answers[q["id"]] == q["answer"],
                "correct_option": q["answer"],
                "explanation": q["explanation"],
            }
            for q in questions
        ],
    }
