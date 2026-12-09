"""CLI script to idempotently seed the AeroQ database with sample disaster scenarios."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from aeroq.database.seed import seed_database


def main() -> None:
    inserted = seed_database()
    print(f"Seeded {inserted} new scenario(s).")


if __name__ == "__main__":
    main()
