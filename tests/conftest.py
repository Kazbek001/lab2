import os
import secrets
from pathlib import Path
import pytest
import psycopg
from psycopg import sql


@pytest.fixture
def hotel(monkeypatch):
    if not os.getenv("QAZER_TEST_DB", "").endswith("_test"):
        pytest.skip("Set QAZER_TEST_DB to a separate database ending in _test")
    monkeypatch.setenv("PGDATABASE", os.environ["QAZER_TEST_DB"])
    monkeypatch.setenv("SECRET_KEY", secrets.token_hex(32))
    monkeypatch.setenv("COOKIE_SECURE", "0")
    from app import app

    schema = "test_" + secrets.token_hex(8)
    with psycopg.connect(autocommit=True) as db:
        db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            monkeypatch.setenv("PGOPTIONS", "-c search_path=" + schema)
            db.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            for script in ["schema", "seed"]:
                db.execute(
                    (
                        Path(__file__).parents[1] / "database" / f"{script}.sql"
                    ).read_text(encoding="utf8")
                )
            yield app, db
        finally:
            db.execute("ROLLBACK")
            db.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
