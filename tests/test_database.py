import sqlite3
import pytest

from contextlib import closing
from database.init_db import init_database


def test_database_creation(tmp_path):

    path = init_database(
        tmp_path / "test.db"
    )

    assert path.exists()

    with closing(sqlite3.connect(path)) as connection:

        courses = connection.execute(
            "SELECT COUNT(*) FROM courses"
        ).fetchone()[0]

        sessions = connection.execute(
            "SELECT COUNT(*) FROM sessions"
        ).fetchone()[0]

        enrollments = connection.execute(
            "SELECT COUNT(*) FROM enrollments"
        ).fetchone()[0]

    assert courses == 7
    assert sessions == 8
    assert enrollments == 12


def test_foreign_key(tmp_path):

    path = init_database(
        tmp_path / "test.db"
    )

    with closing(sqlite3.connect(path)) as connection:

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        with pytest.raises(sqlite3.IntegrityError):

            connection.execute("""
                INSERT INTO sessions
                VALUES (
                    99, 999, '2027-01-01', 10, 100
                )
            """)


def test_read_only_database(tmp_path):

    path = init_database(
        tmp_path / "test.db"
    )

    with closing(sqlite3.connect(
        path.as_uri() + "?mode=ro",
        uri=True
    )) as connection:

        with pytest.raises(sqlite3.OperationalError):

            connection.execute(
                "DELETE FROM courses"
            )