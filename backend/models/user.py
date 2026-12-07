from sqlalchemy import Text, text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class User(Base):
    """Represents a library staff user account."""

    __tablename__ = "users"
    __table_args__ = ({"sqlite_autoincrement": True},)

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(Text(collation="NOCASE"), unique=True)
    display_name: Mapped[str] = mapped_column(Text)
    password_hash: Mapped[str] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("(strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))")
    )

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "display_name": self.display_name,
            "created_at": self.created_at,
        }
