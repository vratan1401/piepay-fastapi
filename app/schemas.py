from pydantic import BaseModel, Field, validator
from typing import Optional, Any, Dict
from datetime import datetime
from decimal import Decimal


# ============= Request Schemas =============


class FlipkartOfferApiRequest(BaseModel):
    flipkartOfferApiResponse: Dict[str, Any] = Field(
        ..., description="Complete response from Flipkart's offer API"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "flipkartOfferApiResponse": {
                    "offers": [
                        {
                            "offerId": "AXIS_OFFER_001",
                            "title": "10% off on AXIS Bank Cards",
                            "bankName": "AXIS",
                            "discountType": "PERCENTAGE",
                            "discountValue": 10,
                            "minOrderValue": 5000,
                            "maxDiscount": 1000,
                        }
                    ]
                }
            }
        }


class HighestDiscountQuery(BaseModel):
    amountToPay: float = Field(..., gt=0, description="Amount to be paid")
    bankName: str = Field(
        ..., min_length=1, description="Bank name (e.g., AXIS, HDFC, ICICI)"
    )

    @validator("bankName")
    def bank_name_uppercase(cls, v):
        return v.strip().upper()

    class Config:
        json_schema_extra = {"example": {"amountToPay": 10000, "bankName": "AXIS"}}


# ============= Response Schemas =============


class CreateOfferResponse(BaseModel):
    noOfOffersIdentified: int = Field(
        ..., description="Total number of offers found in the request"
    )
    noOfNewOffersCreated: int = Field(
        ..., description="Number of new offers created (excluding duplicates)"
    )

    class Config:
        json_schema_extra = {
            "example": {"noOfOffersIdentified": 5, "noOfNewOffersCreated": 3}
        }


class HighestDiscountResponse(BaseModel):
    highestDiscountAmount: float = Field(
        ..., ge=0, description="Highest discount amount in rupees"
    )

    class Config:
        json_schema_extra = {"example": {"highestDiscountAmount": 1000.0}}


# ============= Internal Schemas =============


class ParsedOffer(BaseModel):
    offer_id: str
    title: str
    description: Optional[str] = None
    bank_name: str
    discount_type: str  # 'PERCENTAGE' or 'FLAT'
    discount_value: Decimal
    min_order_value: Optional[Decimal] = Decimal("0")
    max_discount: Optional[Decimal] = None
    terms: Optional[str] = None
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None
    raw_data: Optional[Dict[str, Any]] = None
    payment_instrument: Optional[str] = None  # Add this


class OfferInDB(BaseModel):
    id: int
    offer_id: str
    title: str
    description: Optional[str]
    bank_name: str
    discount_type: str
    discount_value: Decimal
    min_order_value: Optional[Decimal]
    max_discount: Optional[Decimal]
    terms: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid request",
                "detail": "Missing required field: bankName",
            }
        }
