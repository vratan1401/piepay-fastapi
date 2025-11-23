from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from decimal import Decimal
import logging

from app.repositories.offer_repository import OfferRepository
from app.utils.flipkart_parser import parse_flipkart_offers
from app.schemas import CreateOfferResponse, HighestDiscountResponse

logger = logging.getLogger(__name__)


class OfferService:
    def __init__(self, db: AsyncSession):
        self.repository = OfferRepository(db)
        self.db = db

    async def process_flipkart_offers(
        self, flipkart_response: Dict[str, Any]
    ) -> CreateOfferResponse:
        """
        Process Flipkart offer response and store offers.

        Business logic:
        1. Parse response
        2. Validate offers
        3. Store unique offers
        4. Return counts
        """

        parsed_offers = parse_flipkart_offers(flipkart_response)
        total_identified = len(parsed_offers)
        if total_identified == 0:
            logger.warning("No offers identified in response")
            return CreateOfferResponse(noOfOffersIdentified=0, noOfNewOffersCreated=0)

        new_created = 0
        for offer_data in parsed_offers:
            created = await self.repository.create(offer_data)
            if created:
                new_created += 1

        await self.db.commit()

        logger.info(f"Processed {total_identified} offers, created {new_created} new")

        return CreateOfferResponse(
            noOfOffersIdentified=total_identified, noOfNewOffersCreated=new_created
        )

    async def calculate_highest_discount(
        self,
        amount_to_pay: float,
        bank_name: str,
        payment_instrument: str = None,
    ) -> HighestDiscountResponse:
        """Calculate highest applicable discount"""

        amount = self._validate_amount(amount_to_pay)
        bank = self._validate_bank_name(bank_name)

        offers = await self.repository.get_by_bank(bank)

        if not offers:
            logger.info(f"No offers found for {bank}")

            return HighestDiscountResponse(highestDiscountAmount=0.0)

        if payment_instrument:
            instrument = payment_instrument.upper()
            offers = [o for o in offers if o.payment_instrument == instrument]

            logger.info(f"Filtered to {len(offers)} offers for instrument {instrument}")

        if not offers:
            logger.info(
                f"No offers found for {bank} with instrument {payment_instrument}"
            )

            return HighestDiscountResponse(highestDiscountAmount=0.0)

        max_discount = Decimal("0")

        for offer in offers:
            discount = self._calculate_discount(offer, amount)

            if discount > max_discount:
                max_discount = discount

        logger.info(f"Highest discount for {bank}: ₹{max_discount}")

        return HighestDiscountResponse(highestDiscountAmount=float(max_discount))

    def _calculate_discount(self, offer, amount: Decimal) -> Decimal:
        """Calculate discount for single offer"""

        min_order = offer.min_order_value or Decimal("0")
        if amount < min_order:
            return Decimal("0")

        if offer.discount_type == "PERCENTAGE":
            discount = (amount * offer.discount_value) / Decimal("100")

            if offer.max_discount:
                discount = min(discount, offer.max_discount)

        elif offer.discount_type == "FLAT":
            discount = offer.discount_value

        else:
            return Decimal("0")

        return min(discount, amount)

    def _validate_amount(self, amount: float) -> Decimal:
        """Validate amount"""
        if amount <= 0:
            raise ValueError("Amount must be greater than 0")
        return Decimal(str(amount))

    def _validate_bank_name(self, bank_name: str) -> str:
        """Validate and normalize bank name"""
        if not bank_name or not bank_name.strip():
            raise ValueError("Bank name is required")
        return bank_name.strip().upper()

    async def get_all_offers(self):
        """Get all offers (helper)"""
        return await self.repository.get_all()

    async def delete_all_offers(self):
        """Delete all offers (testing)"""
        count = await self.repository.delete_all()
        await self.db.commit()
        return count
