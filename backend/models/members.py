from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Text, text, CheckConstraint

from backend.models.base import Base


class Members(Base):
    __tablename__ = "members"
    __table_args__ = (
         CheckConstraint("SELECT COUNT(*) FROM books WHERE borrower_id = id AND is_borrowed = 1 <= 2"),
         {"sqlite_autoincrement": True},
        )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    phone: Mapped[str] = mapped_column(Text, unique=True)
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("(strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))")
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "created_at": self.created_at,
        }