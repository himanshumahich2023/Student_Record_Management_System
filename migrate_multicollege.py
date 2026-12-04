
import os
import psycopg

DATABASE_URL = os.environ.get("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is missing")

conn = psycopg.connect(DATABASE_URL)

try:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS colleges (
                id SERIAL PRIMARY KEY,
                college_name TEXT NOT NULL,
                login_id TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'approved', 'rejected', 'disabled')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                college_id INTEGER NOT NULL
                    REFERENCES colleges(id) ON DELETE CASCADE,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'college_admin',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            ALTER TABLE students
            ADD COLUMN IF NOT EXISTS college_id INTEGER
            REFERENCES colleges(id)
        """)

        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_students_college_id
            ON students(college_id)
        """)

    conn.commit()
    print("Multi-College database structure created successfully.")
    print("Existing student records have been preserved.")
    print("Old records still need to be assigned to their correct colleges.")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
