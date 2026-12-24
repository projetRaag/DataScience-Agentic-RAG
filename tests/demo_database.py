import sqlite3
from contextlib import closing

from database.init_db import DB_PATH


query = """
SELECT
    c.title,
    c.level,
    COUNT(e.id) AS confirmed_enrollments
FROM courses c
JOIN sessions s
    ON c.id = s.course_id
LEFT JOIN enrollments e
    ON s.id = e.session_id
    AND e.status = 'Confirmed'
GROUP BY c.id, c.title, c.level
ORDER BY confirmed_enrollments DESC;
"""


with closing(sqlite3.connect(
    DB_PATH.as_uri() + "?mode=ro",
    uri=True
)) as connection:

    results = connection.execute(query).fetchall()

    print("=== CONFIRMED ENROLLMENTS BY COURSE ===")

    for row in results:

        print(row)