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


def test_engine_history_endpoint_returns_saved_attempts(client):
    questions = client.get("/api/quizzes/engine/java?count=5").json()["questions"]
    from app.quiz_engine import QUESTION_BANK
    bank = {q["id"]: q for q in QUESTION_BANK["java"]}
    ids = [q["id"] for q in questions]
    answers = {qid: bank[qid]["answer"] for qid in ids}
    submitted = client.post(
        "/api/quizzes/engine/java/submit",
        json={"question_ids": ids, "answers": answers},
    )
    assert submitted.status_code == 200

    history = client.get("/api/quizzes/history/java-engine")
    assert history.status_code == 200
    items = history.json()
    assert len(items) == 1
    assert items[0]["score"] == 5
    assert items[0]["total"] == 5
    assert items[0]["question_count"] == 5
    assert items[0]["recommended_difficulty"] == "Hard"


def test_each_language_has_twenty_questions_and_all_levels(client):
    from app.quiz_engine import QUESTION_BANK
    for language in ("python", "javascript", "java"):
        questions = QUESTION_BANK[language]
        assert len(questions) == 20
        assert len({question["id"] for question in questions}) == 20
        for level in ("Easy", "Medium", "Hard"):
            response = client.get(
                f"/api/quizzes/engine/{language}?count=5&difficulty={level.lower()}"
            )
            assert response.status_code == 200
            assert response.json()["total"] == 5
            assert all(q["difficulty"] == level for q in response.json()["questions"])
