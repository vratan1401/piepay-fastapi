from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime, JSON, Index
from sqlalchemy.sql import func
from app.database import Base


class Offer(Base):
    __tablename__ = "offers"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Offer identification
    offer_id = Column(String(255), unique=True, nullable=False, index=True)

    # Offer details
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)

    # Bank information
    bank_name = Column(String(100), nullable=False, index=True)

    # Discount information
    discount_type = Column(String(50), nullable=False)  # 'PERCENTAGE' or 'FLAT'
    discount_value = Column(Numeric(10, 2), nullable=False)
    min_order_value = Column(Numeric(10, 2), nullable=True, default=0)
    max_discount = Column(Numeric(10, 2), nullable=True)

    # Additional information
    terms = Column(Text, nullable=True)
    valid_from = Column(DateTime(timezone=True), nullable=True)
    valid_to = Column(DateTime(timezone=True), nullable=True)

    # Store raw Flipkart data for reference
    raw_data = Column(JSON, nullable=True)
    payment_instrument = Column(String(50), nullable=True, index=True)
    # Timestamps
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Composite index for common queries
    __table_args__ = (Index("idx_bank_discount_type", "bank_name", "discount_type"),)

    def __repr__(self):
        return f"<Offer(id={self.id}, offer_id='{self.offer_id}', bank='{self.bank_name}')>"
