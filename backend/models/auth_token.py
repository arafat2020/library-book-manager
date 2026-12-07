from sqlalchemy import ForeignKey, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class AuthToken(Base):
    """Stores hashed bearer tokens for authenticated user sessions."""

    __tablename__ = "auth_tokens"
    __table_args__ = (
        Index("ix_auth_tokens_user_id", "user_id"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("(strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))")
    )
    expires_at: Mapped[str] = mapped_column(Text)
