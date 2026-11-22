
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./tickets.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def migrate_ticket_table():

    from sqlalchemy import inspect, text

    inspector = inspect(engine)

    if "tickets" not in inspector.get_table_names():
        return

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("tickets")
    }

    new_columns = {
        "category": "VARCHAR",
        "priority": "VARCHAR",
        "assigned_department": "VARCHAR",
        "resolution": "TEXT",
        "is_valid": "BOOLEAN",
        "validation_feedback": "TEXT",
        "retry_count": "INTEGER DEFAULT 0"
    }

    with engine.begin() as connection:

        for column_name, column_type in new_columns.items():

            if column_name not in existing_columns:

                connection.execute(
                    text(
                        f"ALTER TABLE tickets "
                        f"ADD COLUMN {column_name} {column_type}"
                    )
                )
