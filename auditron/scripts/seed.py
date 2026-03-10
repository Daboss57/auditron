"""Seed the database with realistic demo data for the Ledger dashboard."""

from ledger_api.database import Base, SessionLocal, engine
from ledger_api.demo import seed_demo_workspace


def seed(action_count: int = 60) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        result = seed_demo_workspace(db, action_count=action_count)
        if result["seeded"]:
            print(
                f"Seeded {result['action_count']} actions into "
                f"'{result['workspace_slug']}'"
            )
        else:
            print(
                f"Workspace '{result['workspace_slug']}' already has "
                f"{result['action_count']} actions"
            )
    finally:
        db.close()


if __name__ == "__main__":
    seed()
