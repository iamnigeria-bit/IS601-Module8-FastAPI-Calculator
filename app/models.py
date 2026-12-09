
from datetime import datetime

from sqlalchemy import DateTime, Float, String, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# Module 10: Secure User Model
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# Module 11: Calculation Model
class Calculation(Base):
    __tablename__ = "calculations"

    # Module 14: Calculation ownership
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    a: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    b: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    result: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )
