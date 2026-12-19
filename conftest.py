import pytest
 
import taskem_all.database as db
 
 
@pytest.fixture
def fresh_db():
    db.init_db(":memory:")
    yield
    if db.engine is not None:
        db.engine.dispose()
 
