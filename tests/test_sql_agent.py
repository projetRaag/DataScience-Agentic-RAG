
import pytest

from database.init_db import init_database

from tools import sql_tool


@pytest.fixture
def test_db(tmp_path, monkeypatch):

    path = init_database(
        tmp_path / "test.db"
    )

    monkeypatch.setattr(
        sql_tool,
        "DATABASE_PATH",
        path
    )

    return path


def test_select(test_db):

    result = sql_tool.query_database.invoke({
        "sql": "SELECT * FROM courses"
    })

    assert result["status"] == "ok"
    assert result["returned_rows"] == 7


def test_aggregation(test_db):

    result = sql_tool.query_database.invoke({
        "sql": """
            SELECT COUNT(*) AS total
            FROM enrollments
            WHERE status = 'Confirmed'
        """
    })

    assert result["results"][0]["total"] == 10


def test_join(test_db):

    result = sql_tool.query_database.invoke({
        "sql": """
            SELECT c.title, COUNT(e.id) AS total
            FROM courses c
            JOIN sessions s
                ON c.id = s.course_id
            JOIN enrollments e
                ON s.id = e.session_id
            WHERE e.status = 'Confirmed'
            GROUP BY c.id, c.title
            ORDER BY total DESC
            LIMIT 1
        """
    })

    assert result["status"] == "ok"

    assert result["results"][0]["title"] == (
        "Supervised Machine Learning"
    )

    assert result["results"][0]["total"] == 4


@pytest.mark.parametrize("sql", [
    "DELETE FROM courses",
    "DROP TABLE courses",
    "UPDATE courses SET duration_hours = 0",
    "INSERT INTO courses VALUES (99, 'Test', 'Test', 'Beginner', 1)",
    "WITH x AS (SELECT 1) DELETE FROM courses",
    "ATTACH DATABASE 'other.db' AS other",
    "SELECT * FROM sqlite_master"
])
def test_write_or_forbidden_query(test_db, sql):

    result = sql_tool.query_database.invoke({
        "sql": sql
    })

    assert result["status"] in {
        "rejected",
        "error"
    }


def test_empty_result(test_db):

    result = sql_tool.query_database.invoke({
        "sql": """
            SELECT * FROM courses
            WHERE title = 'Unknown Course'
        """
    })

    assert result["status"] == "empty"

    assert result["results"] == []
