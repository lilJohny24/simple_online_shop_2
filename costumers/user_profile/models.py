from typing import Optional 

from infastructure.database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship

class CostumerProfile(Base):
    __tablename__ = 'CostumerProfile'
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    username: Mapped[str] = mapped_column(nullable=True)
    password: Mapped[str] = mapped_column(nullable=True)
    google_access_token : Mapped[Optional[str]]
    yandex_access_token: Mapped[Optional[str]]
    email: Mapped[Optional[str]]
    name: Mapped[str] = mapped_column(nullable=False)
    balance: Mapped[int] = mapped_column(default=0, nullable=False)  # Добавьте это
