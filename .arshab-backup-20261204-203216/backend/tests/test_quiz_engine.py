def test_engine_returns_randomized_questions(client):
    response = client.get("/api/quizzes/engine/python?count=5")
    assert response.status_code == 200
    data = response.json()
    assert data["language"] == "python"
    assert data["total"] == 5
    assert len(data["questions"]) == 5
    for question in data["questions"]:
        assert "answer" not in question
        assert "explanation" not in question
        assert question["type"] in {"concept", "output", "debugging"}


def test_engine_supports_all_languages(client):
    for language in ("python", "javascript", "java"):
        response = client.get(f"/api/quizzes/engine/{language}?count=5")
        assert response.status_code == 200
        assert response.json()["total"] == 5


def test_engine_submission_and_history_storage(client):
    questions = client.get("/api/quizzes/engine/python?count=5").json()["questions"]
    from app.quiz_engine import QUESTION_BANK
    bank = {q["id"]: q for q in QUESTION_BANK["python"]}
    ids = [q["id"] for q in questions]
    answers = {qid: bank[qid]["answer"] for qid in ids}

    response = client.post(
        "/api/quizzes/engine/python/submit",
        json={"question_ids": ids, "answers": answers},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["score"] == 5
    assert result["total"] == 5
    assert result["percent"] == 100
    assert result["recommended_difficulty"] == "Hard"
    assert len(result["results"]) == 5


def test_engine_rejects_incomplete_answers(client):
    questions = client.get("/api/quizzes/engine/python?count=5").json()["questions"]
    ids = [q["id"] for q in questions]
    response = client.post(
        "/api/quizzes/engine/python/submit",
        json={"question_ids": ids, "answers": {}},
    )
    assert response.status_code == 422


def test_engine_rejects_unknown_language(client):
    response = client.get("/api/quizzes/engine/ruby")
    assert response.status_code == 404


def test_engine_rejects_invalid_question_count(client):
    response = client.get("/api/quizzes/engine/python?count=25")
    assert response.status_code == 422
