from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def initialize_schema(target_engine=engine):
    """Serialize SQLite schema creation with worker startup; no data deletion."""
    with target_engine.connect() as conn:
        if target_engine.dialect.name == "sqlite":
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        Base.metadata.create_all(bind=conn)
        # Additive migration for the development-era defensive-intent table.
        # No existing order, halt or account data is deleted or reset.
        columns = {c['name'] for c in inspect(conn).get_columns('defensive_order_intents')}
        for name, declaration in (
            ('entry_order_id', 'VARCHAR'), ('filled_quantity', 'FLOAT NOT NULL DEFAULT 0'),
            ('fill_price', 'FLOAT')):
            if name not in columns:
                conn.exec_driver_sql(f'ALTER TABLE defensive_order_intents ADD COLUMN {name} {declaration}')
        conn.commit()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- added 2026-12-09 (sqlite-busy-timeout): several bots share this SQLite file; when one is writing, the others now
# wait up to 30 s instead of failing with "database is locked" (the cause of the account observer's crash on 12/02).
from sqlalchemy import event as _sa_event
from sqlalchemy.engine import Engine as _SaEngine


@_sa_event.listens_for(_SaEngine, "connect")
def _sqlite_busy_timeout(dbapi_conn, _record):
    if type(dbapi_conn).__module__.split(".")[0] == "sqlite3":
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA busy_timeout=30000")
        cur.close()
