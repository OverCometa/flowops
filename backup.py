"""Copy to a new, private database. Source is opened read-only."""

import argparse, os, sqlite3
from contextlib import closing
from pathlib import Path


def copy_database(source, destination):
    source = Path(source).resolve(strict=True)
    dest = Path(destination)
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src:
        if not src.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone():
            raise ValueError("Empty database")
        os.close(os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        with closing(sqlite3.connect(dest)) as target:
            src.backup(target)
            if (
                target.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or target.execute("PRAGMA foreign_key_check").fetchall()
            ):
                raise ValueError("Invalid copy. Do not use.")
    return dest


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("destination")
    a = p.parse_args()
    print(copy_database(a.source, a.destination))
