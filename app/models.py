from sqlalchemy import Column, Float, Integer, String
from .database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    sku = Column(String, unique=True, nullable=False, index=True)
    stock_quantity = Column(Integer, nullable=False, default=0)
    daily_sales = Column(Float, nullable=False, default=0.0)
    reorder_level = Column(Integer, nullable=False, default=5)
    unit_cost = Column(Float, nullable=False, default=0.0)
