
import sqlite3

from pathlib import Path
from contextlib import closing


DATABASE_DIR = Path(__file__).resolve().parent

DB_PATH = DATABASE_DIR / "datascience.db"


def init_database(db_path=DB_PATH):

    db_path = Path(db_path)

    schema = (
        DATABASE_DIR / "schema.sql"
    ).read_text(encoding="utf-8")

    seed = (
        DATABASE_DIR / "seed.sql"
    ).read_text(encoding="utf-8")

    with closing(sqlite3.connect(db_path)) as connection:

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        connection.executescript(schema)

        connection.executescript(seed)

        connection.commit()

        print("\n=== DATABASE INITIALIZED ===")

        for table in [
            "courses",
            "sessions",
            "enrollments"
        ]:

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(table, ":", count, "records")

    print("\nDatabase :", db_path)

    return db_path


if __name__ == "__main__":

    init_database()
