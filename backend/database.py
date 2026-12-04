from pathlib import Path

from flask import current_app, g
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session

from models import Base


def init_database(app):
    db_path = Path(app.config["DATABASE"])
    db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(URL.create("sqlite", database=str(db_path)))
    Base.metadata.create_all(engine)
    app.extensions["library_engine"] = engine
    app.teardown_appcontext(close_database)


def database():
    if "db" not in g:
        g.db = Session(current_app.extensions["library_engine"])
    return g.db


def close_database(_error):
    session = g.pop("db", None)
    if session is not None:
        session.close()
