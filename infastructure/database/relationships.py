from sqlalchemy.orm import relationship

def setup_relationships():
    """
    Функция для настройки связей между моделями
    Вызывается в main.py после запуска приложения
    """
    from sellers.models import Product
    from sellers.user_profile.models import SellerProfile
    from costumers.user_profile.models import CostumerProfile
    
    # Связи для Seller
    if not hasattr(SellerProfile, 'products'):
        SellerProfile.products = relationship("Product", back_populates="seller")
    
    # Связи для Product
    if not hasattr(Product, 'seller'):
        Product.seller = relationship("SellerProfile", back_populates="products")
    if not hasattr(Product, 'costumer'):
        # ИСПРАВЬТЕ ЗДЕСЬ: Используйте "CostumerProfile" вместо "Costumer"
        Product.costumer = relationship("CostumerProfile", back_populates="products")
    
    # Связи для CostumerProfile
    if not hasattr(CostumerProfile, 'products'):
        CostumerProfile.products = relationship("Product", back_populates="costumer")
    
    print("✅ Relationships setup completed!")