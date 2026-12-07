from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import Conflict, Unauthorized
from werkzeug.security import check_password_hash, generate_password_hash

from database import database
from models import AuthToken, User


def _hash_token(raw_token):
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _utc_iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _issue_token(db, user_id, ttl_days=7):
    raw_token = secrets.token_urlsafe(32)
    expires_at = _utc_iso(datetime.now(timezone.utc) + timedelta(days=ttl_days))
    db.add(AuthToken(
        user_id=user_id,
        token_hash=_hash_token(raw_token),
        expires_at=expires_at,
    ))
    return raw_token


def register_user(username, password, display_name):
    """Create a new staff user account and return an auth token + user payload."""
    db = database()
    user = User(
        username=username,
        display_name=display_name,
        password_hash=generate_password_hash(password),
    )
    try:
        with db.begin():
            existing = db.scalar(select(User.id).where(User.username == username))
            if existing is not None:
                raise Conflict("Username is already taken")
            db.add(user)
            db.flush()
            token = _issue_token(db, user.id)
            return {"token": token, "user": user.to_dict()}
    except IntegrityError as exc:
        raise Conflict("Username is already taken") from exc


def login_user(username, password):
    """Verify staff credentials and issue a new bearer token."""
    db = database()
    with db.begin():
        user = db.scalar(select(User).where(User.username == username))
        if user is None or not check_password_hash(user.password_hash, password):
            raise Unauthorized("Invalid username or password")
        token = _issue_token(db, user.id)
        return {"token": token, "user": user.to_dict()}


def authenticate_token(raw_token):
    """Validate a raw bearer token and return the associated user dict."""
    db = database()
    token_hash = _hash_token(raw_token)
    expired = False
    user_data = None
    with db.begin():
        row = db.execute(
            select(User, AuthToken)
            .join(AuthToken, AuthToken.user_id == User.id)
            .where(AuthToken.token_hash == token_hash)
        ).first()
        if row is None:
            raise Unauthorized("Authentication required")

        user, token = row
        if token.expires_at <= _utc_iso(datetime.now(timezone.utc)):
            db.execute(delete(AuthToken).where(AuthToken.id == token.id))
            expired = True
        else:
            user_data = user.to_dict()

    if expired:
        raise Unauthorized("Session expired; please sign in again")
    return user_data


def logout_token(raw_token):
    """Revoke a bearer token so it can no longer be used."""
    db = database()
    with db.begin():
        db.execute(delete(AuthToken).where(AuthToken.token_hash == _hash_token(raw_token)))
