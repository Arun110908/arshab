def test_quiz_catalog(client):
    response = client.get("/api/quizzes")
    assert response.status_code == 200

    quizzes = response.json()
    slugs = {quiz["slug"] for quiz in quizzes}

    assert "python-basics" in slugs
    assert "javascript-basics" in slugs


def test_legacy_quiz_questions_hide_answers(client):
    response = client.get("/api/quizzes/python-basics?set_number=1")

    assert response.status_code == 200
    data = response.json()

    assert len(data["questions"]) == 5
    assert data["difficulty"] == "Easy"

    for question in data["questions"]:
        assert "answer" not in question
        assert "explanation" not in question


def test_legacy_quiz_submission_and_history(client):
    answers = {
        1: 1,
        2: 2,
        3: 1,
        4: 1,
        5: 2,
    }

    response = client.post(
        "/api/quizzes/python-basics/submit",
        json={"answers": answers, "set_number": 1},
    )

    assert response.status_code == 200
    result = response.json()

    assert result["score"] == 5
    assert result["total"] == 5
    assert result["percent"] == 100
    assert result["recommended_difficulty"] == "Hard"

    history = client.get("/api/quizzes/history/python-basics")

    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["percent"] == 100


def test_quiz_rejects_incomplete_answers(client):
    response = client.post(
        "/api/quizzes/python-basics/submit",
        json={"answers": {1: 1}, "set_number": 1},
    )

    assert response.status_code == 422


def test_quiz_rejects_invalid_set(client):
    response = client.get("/api/quizzes/python-basics?set_number=4")
    assert response.status_code == 404
