from sqlalchemy import ForeignKey, Identity
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infastructure.database.database import Base  # Только этот импорт

#class Seller(Base):
 #   __tablename__ = 'Seller_table'
  #  id: Mapped[int] = mapped_column(Identity(), primary_key=True)
   # name: Mapped[str] = mapped_column()
    #balance: Mapped[int] = mapped_column(default=0)

class Product(Base):
    __tablename__ = 'Products_table'
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    name: Mapped[str] = mapped_column()
    description: Mapped[str] = mapped_column()
    price: Mapped[int] = mapped_column()
    amount_of_seller: Mapped[int] = mapped_column(default=0)
    seller_id: Mapped[int] = mapped_column(ForeignKey("SellerProfile.id"))
    costumer_id: Mapped[int] = mapped_column(ForeignKey("CostumerProfile.id"), nullable=True)