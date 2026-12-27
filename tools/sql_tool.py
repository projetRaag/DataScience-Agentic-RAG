
import re
import time
import sqlite3

from contextlib import closing

from langchain.tools import tool

from config_agentic import (
    DATABASE_PATH,
    MAX_SQL_ROWS
)


ALLOWED_TABLES = {
    "courses",
    "sessions",
    "enrollments"
}

ALLOWED_FUNCTIONS = {
    "count",
    "sum",
    "avg",
    "min",
    "max",
    "round",
    "lower",
    "upper",
    "length",
    "coalesce",
    "ifnull",
    "date",
    "strftime",
    "like",
    "abs"
}


def sql_authorizer(
    action,
    arg1,
    arg2,
    database,
    trigger
):

    if action == sqlite3.SQLITE_SELECT:

        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ:

        if (
            database == "main"
            and arg1 in ALLOWED_TABLES
        ):

            return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_FUNCTION:

        function_name = (arg2 or "").lower()

        if function_name in ALLOWED_FUNCTIONS:

            return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


@tool
def query_database(sql: str) -> dict:
    """
    Exécute une requête SQL de lecture seule
    sur le catalogue de formations.

    Utilise uniquement SELECT ou WITH pour
    consulter courses, sessions et enrollments.
    Retourne la requête et les lignes obtenues.
    """

    sql = sql.strip()

    if not re.match(
        r"^(SELECT|WITH)\b",
        sql,
        re.IGNORECASE
    ):

        return {
            "status": "rejected",
            "message": "Seules les lectures SQL sont autorisees",
            "results": []
        }

    if len(sql) > 8000:

        return {
            "status": "rejected",
            "message": "Requete SQL trop longue",
            "results": []
        }

    if not DATABASE_PATH.exists():

        return {
            "status": "error",
            "message": "Base de donnees introuvable",
            "results": []
        }

    uri = DATABASE_PATH.resolve().as_uri() + "?mode=ro"

    deadline = time.monotonic() + 3

    try:

        with closing(sqlite3.connect(
            uri,
            uri=True,
            timeout=3
        )) as connection:

            connection.row_factory = sqlite3.Row

            connection.execute(
                "PRAGMA query_only = ON"
            )

            connection.set_authorizer(
                sql_authorizer
            )

            connection.set_progress_handler(
                lambda: int(
                    time.monotonic() > deadline
                ),
                1000
            )

            cursor = connection.execute(sql)

            rows = cursor.fetchmany(
                MAX_SQL_ROWS + 1
            )

            truncated = len(rows) > MAX_SQL_ROWS

            results = [
                dict(row)
                for row in rows[:MAX_SQL_ROWS]
            ]

            return {
                "status": "ok" if results else "empty",
                "source": "datascience.db",
                "sql": sql,
                "results": results,
                "returned_rows": len(results),
                "truncated": truncated
            }

    except sqlite3.Error as exc:

        return {
            "status": "error",
            "sql": sql,
            "message": str(exc),
            "results": []
        }
