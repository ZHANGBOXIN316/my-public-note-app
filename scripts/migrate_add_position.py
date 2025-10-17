"""Simple migration script to add `position` column to notes table and populate initial positions.

This script assumes the project uses SQLite database at `database/app.db` (default for this repo).
It will:
 - Add an INTEGER `position` column to the `note` table if it doesn't exist
 - Populate `position` values based on current ordering (updated_at desc -> position 0..N-1)

Run: python scripts/migrate_add_position.py
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'app.db')
DB_PATH = os.path.abspath(DB_PATH)

def column_exists(conn, table, column):
    cur = conn.execute(f"PRAGMA table_info({table});")
    cols = [r[1] for r in cur.fetchall()]
    return column in cols


def main():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        if not column_exists(conn, 'note', 'position'):
            print('Adding position column to note table...')
            conn.execute('ALTER TABLE note ADD COLUMN position INTEGER;')
            conn.commit()
        else:
            print('position column already exists')

        # Fetch notes ordered by updated_at desc (most recent first)
        rows = conn.execute('SELECT id FROM note ORDER BY updated_at DESC;').fetchall()
        if not rows:
            print('No notes to populate')
            return

        print('Populating position values...')
        for idx, r in enumerate(rows):
            note_id = r['id']
            # We want smaller position => higher in the list, so idx 0 gets position 0
            conn.execute('UPDATE note SET position = ? WHERE id = ?;', (idx, note_id))
        conn.commit()
        print('Migration completed.')
    finally:
        conn.close()

if __name__ == '__main__':
    main()
