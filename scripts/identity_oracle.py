#!/usr/bin/env python3
"""
identity_oracle.py — Returns a quote from the identity layer DB for a profile.

Usage:
  python3 identity_oracle.py <profile_name> [--layer N] [--latin]

The script determines the appropriate layer based on how many quotes
have already been used (interaction depth proxy). Layer 1 is generic
wisdom, Layer 4 is the reveal.

Pass --latin to get just the Latin word for the profile.
Pass --layer N to force a specific layer (for testing).
"""

import sqlite3
import sys
import os
from datetime import datetime, timezone
from pathlib import Path

# Resolve real home regardless of HERMES_HOME override
import pwd
REAL_HOME = os.path.expanduser("~") if not os.environ.get("HERMES_HOME") else pwd.getpwuid(os.getuid()).pw_dir
PROFILES_DIR = Path(REAL_HOME) / ".hermes" / "profiles"


def get_db(profile: str) -> sqlite3.Connection:
    db_path = PROFILES_DIR / profile / "identity.db"
    if not db_path.exists():
        print(f"No identity DB for {profile}", file=sys.stderr)
        sys.exit(1)
    return sqlite3.connect(str(db_path))


def depth_layer(conn: sqlite3.Connection) -> int:
    """Determine layer based on total quote usage count."""
    c = conn.cursor()
    c.execute("SELECT COALESCE(SUM(used_count), 0) FROM quotes")
    total = c.fetchone()[0]
    if total < 5:
        return 1
    elif total < 15:
        return 2
    elif total < 30:
        return 3
    else:
        return 4


def get_latin(conn: sqlite3.Connection) -> str:
    c = conn.cursor()
    c.execute("SELECT value FROM identity WHERE key='latin_word'")
    row = c.fetchone()
    return row[0] if row else ""


def get_quote(conn: sqlite3.Connection, layer: int) -> str | None:
    """Get the least-used quote from the specified layer."""
    c = conn.cursor()
    c.execute(
        "SELECT id, quote FROM quotes WHERE layer = ? ORDER BY used_count ASC, RANDOM() LIMIT 1",
        (layer,),
    )
    row = c.fetchone()
    if not row:
        return None
    quote_id, quote = row
    c.execute(
        "UPDATE quotes SET used_count = used_count + 1, last_used = ? WHERE id = ?",
        (datetime.now(timezone.utc).isoformat(), quote_id),
    )
    conn.commit()
    return quote


def main():
    if len(sys.argv) < 2:
        print("Usage: identity_oracle.py <profile> [--layer N] [--latin]", file=sys.stderr)
        sys.exit(1)

    profile = sys.argv[1]
    conn = get_db(profile)

    if "--latin" in sys.argv:
        print(get_latin(conn))
        conn.close()
        return

    # Determine layer
    layer = None
    for i, arg in enumerate(sys.argv):
        if arg == "--layer" and i + 1 < len(sys.argv):
            layer = int(sys.argv[i + 1])

    if layer is None:
        layer = depth_layer(conn)

    quote = get_quote(conn, layer)
    if quote:
        print(quote)
    else:
        print(f"No quotes in layer {layer}", file=sys.stderr)

    conn.close()


if __name__ == "__main__":
    main()
