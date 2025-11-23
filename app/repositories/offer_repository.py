from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import logging

from app.models import Offer
from app.schemas import ParsedOffer

logger = logging.getLogger(__name__)


class OfferRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_offer_id(self, offer_id: str) -> Optional[Offer]:
        result = await self.db.execute(select(Offer).where(Offer.offer_id == offer_id))
        return result.scalar_one_or_none()

    async def get_by_bank(self, bank_name: str) -> List[Offer]:
        result = await self.db.execute(
            select(Offer)
            .where(Offer.bank_name == bank_name)
            .order_by(Offer.discount_value.desc())
        )
        return list(result.scalars().all())

    async def create(self, offer_data: ParsedOffer) -> Optional[Offer]:
        existing = await self.get_by_offer_id(offer_data.offer_id)
        if existing:
            logger.debug(f"Offer {offer_data.offer_id} already exists")
            return None

        new_offer = Offer(
            offer_id=offer_data.offer_id,
            title=offer_data.title,
            description=offer_data.description,
            bank_name=offer_data.bank_name,
            discount_type=offer_data.discount_type,
            discount_value=offer_data.discount_value,
            min_order_value=offer_data.min_order_value,
            max_discount=offer_data.max_discount,
            terms=offer_data.terms,
            valid_from=offer_data.valid_from,
            valid_to=offer_data.valid_to,
            raw_data=offer_data.raw_data,
            payment_instrument=offer_data.payment_instrument,
        )

        self.db.add(new_offer)
        await self.db.flush()

        logger.info(f"Created offer: {offer_data.offer_id}")
        return new_offer

    async def get_all(self) -> List[Offer]:
        result = await self.db.execute(select(Offer).order_by(Offer.created_at.desc()))
        return list(result.scalars().all())

    async def delete_all(self) -> int:
        offers = await self.get_all()
        count = len(offers)

        for offer in offers:
            await self.db.delete(offer)

        await self.db.flush()
        return count
