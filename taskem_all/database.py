import collections.abc
import contextlib
import pathlib
import sys

import sqlalchemy as sa
import sqlalchemy.orm as saorm


def get_dir() -> pathlib.Path:
    if getattr(sys, "frozen", False):
        return pathlib.Path(sys.executable).resolve().parent
    
    return pathlib.Path(__file__).resolve().parent.parent

DEFAULT_PATH = get_dir() / ".taskem-all" / "taskem.db"

engine: sa.engine.Engine | None = None
session: saorm.sessionmaker | None = None

class Base(saorm.DeclarativeBase):
    """Parent of every model."""

def init_db(path: str | None = None) -> None:
    """Create a new engine and prepares the session of the databse"""
    
    global engine, session
    
    if engine is not None:
        engine.dispose()
        
    if path == ":memory:":
        engine_in = sa.create_engine("sqlite://",
            poolclass=sa.pool.StaticPool,
            connect_args={"check_same_thread": False})

    else:
        db_path = pathlib.Path(path) if path else DEFAULT_PATH
        db_path.parent.mkdir(parents=True, exist_ok=True)
        engine_in = sa.create_engine(f"sqlite:///{db_path}")
        
    sa.event.listen(engine_in, "connect", allow_foreign)
    
    import taskem_all.models  # noqa: F401

    Base.metadata.create_all(engine_in)
    
    engine = engine_in
    session = saorm.sessionmaker(bind=engine_in, expire_on_commit=False)
 
def allow_foreign(connection, connection_record) -> None:
    db_cursor = connection.cursor()
    db_cursor.execute("PRAGMA foreign_keys=ON")
    db_cursor.close()       

@contextlib.contextmanager
def session_scope() -> collections.abc.Iterator[saorm.Session]:
    """Gives a session for one unit of work, as a context manager
    Raises an error if the database has not been initialized
    """
    
    if session is None:
        raise RuntimeError("DB not initialized")
    
    sesh = session()
    try:
        yield sesh
        sesh.commit()
    except Exception:
        sesh.rollback()
        raise
    finally:
        sesh.close()