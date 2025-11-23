"""
API Routes (Controllers)
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.database import get_db
from app.schemas import (
    FlipkartOfferApiRequest,
    CreateOfferResponse,
    HighestDiscountResponse,
)
from app.services.offer_service import OfferService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/offer", response_model=CreateOfferResponse)
async def create_offers(
    request: FlipkartOfferApiRequest, db: AsyncSession = Depends(get_db)
):
    """Store offers from Flipkart API response"""
    try:
        service = OfferService(db)
        return await service.process_flipkart_offers(request.flipkartOfferApiResponse)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing offers: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process offers")


@router.get("/highest-discount", response_model=HighestDiscountResponse)
async def get_highest_discount(
    amountToPay: float = Query(
        ..., gt=0, description="Amount to be paid in rupees", example=10000
    ),
    bankName: str = Query(
        ...,
        min_length=1,
        description="Bank name in uppercase (e.g., AXIS, HDFC, SBI, ICICI)",
        example="AXIS",
    ),
    paymentInstrument: str = Query(
        None,
        description="Payment instrument type (optional)",
        example="CREDIT",
        enum=["CREDIT", "DEBIT", "EMI_OPTIONS"],
    ),
    db: AsyncSession = Depends(get_db),
):
    """Calculate highest discount"""
    try:
        service = OfferService(db)

        return await service.calculate_highest_discount(
            amountToPay, bankName, paymentInstrument
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error calculating discount: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to calculate discount")


@router.get("/offers")
async def list_all_offers(db: AsyncSession = Depends(get_db)):
    """Get all offers"""
    service = OfferService(db)
    return await service.get_all_offers()


@router.delete("/offers")
async def delete_all_offers(db: AsyncSession = Depends(get_db)):
    """Delete all offers"""
    service = OfferService(db)
    count = await service.delete_all_offers()
    return {"message": f"Deleted {count} offers"}
