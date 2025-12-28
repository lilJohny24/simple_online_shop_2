from sqlalchemy import Identity
from sqlalchemy.orm import Mapped, mapped_column
from infastructure.database.database import Base  # Только этот импорт

#class Costumer(Base):
 #   __tablename__ = 'Costumer_table'
  #  id: Mapped[int] = mapped_column(Identity(), primary_key=True)
   # name: Mapped[str] = mapped_column()
    #balance: Mapped[int] = mapped_column(default=0)