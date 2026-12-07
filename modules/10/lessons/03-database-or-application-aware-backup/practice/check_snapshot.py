"""Run the SQLite teaching transaction in its own temporary directory."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile


def subjects(connection):
    return [row[0] for row in connection.execute("SELECT subject FROM tickets ORDER BY id")]


def main():
    with tempfile.TemporaryDirectory(prefix="sqlite-lesson-backup-") as temp:
        live, backup = Path(temp)/"app.db", Path(temp)/"app-01.db"
        with closing(sqlite3.connect(live)) as writer, closing(sqlite3.connect(live)) as reader:
            writer.executescript("CREATE TABLE tickets(id INTEGER PRIMARY KEY, subject TEXT NOT NULL); INSERT INTO tickets(subject) VALUES ('first request'), ('second request');")
            base = ["first request", "second request"]
            assert subjects(writer) == subjects(reader) == base
            writer.execute("BEGIN")
            writer.execute("INSERT INTO tickets(subject) VALUES ('uncommitted request')")
            assert subjects(writer) == base + ["uncommitted request"] and subjects(reader) == base
            assert not backup.exists()
            with closing(sqlite3.connect(backup)) as target:
                reader.backup(target)
                assert target.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                assert subjects(target) == base
            writer.commit()
            assert subjects(reader) == base + ["uncommitted request"]
            with closing(sqlite3.connect(backup.as_uri()+"?mode=ro",uri=True)) as target:
                assert target.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                assert subjects(target) == base
            print(f"SQLite {sqlite3.sqlite_version}: writer sees 3 before commit, separate reader and backup see 2; after commit live=3 and archived=2; integrity check ok.")
    print("Only disposable synthetic files; no application, SSH, services or production database accessed.")

if __name__ == "__main__":
    main()
