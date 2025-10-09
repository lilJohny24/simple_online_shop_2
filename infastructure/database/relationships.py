from sqlalchemy.orm import relationship

def setup_relationships():
    """
    Функция для настройки связей между моделями
    Вызывается в main.py после запуска приложения
    """
    from sellers.models import Seller, Product
    from costumers.models import Costumer
    
    # Связи для Seller
    if not hasattr(Seller, 'products'):
        Seller.products = relationship("Product", back_populates="seller")
    
    # Связи для Product
    if not hasattr(Product, 'seller'):
        Product.seller = relationship("Seller", back_populates="products")
    if not hasattr(Product, 'costumer'):
        Product.costumer = relationship("Costumer", back_populates="products")
    
    # Связи для Costumer
    if not hasattr(Costumer, 'products'):
        Costumer.products = relationship("Product", back_populates="costumer")
    
    print("✅ Relationships setup completed!")