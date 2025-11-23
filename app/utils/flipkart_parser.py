import re
from typing import List, Dict, Any
from decimal import Decimal
from app.schemas import ParsedOffer
import logging

logger = logging.getLogger(__name__)


def parse_flipkart_conditional_promotions(
    flipkart_response: Dict[str, Any],
) -> List[ParsedOffer]:
    offers: List[ParsedOffer] = []

    try:
        promotions = flipkart_response.get("offers", [])

        if not promotions:
            logger.warning("No conditionalPromotion array found in response")
            return offers

        logger.info(f"Found {len(promotions)} promotions to parse")

        for idx, promotion in enumerate(promotions):
            message = promotion.get("promotionMessage", "")

            if not message:
                logger.debug(f"Skipping promotion {idx}: empty message")
                continue

            try:
                parsed = _parse_promotion_message(message)

                if parsed:
                    offers.append(parsed)
                    logger.debug(f"Parsed offer: {parsed.bank_name} - {message}")
                else:
                    logger.debug(f"Could not parse: {message}")

            except Exception as e:
                logger.error(f"Error parsing promotion '{message}': {str(e)}")
                continue

        logger.info(f"Successfully parsed {len(offers)} offers")

    except Exception as e:
        logger.error(f"Error parsing Flipkart response: {str(e)}")
        raise ValueError(
            f"Failed to parse Flipkart conditionalPromotion data: {str(e)}"
        )
    return offers


def _parse_promotion_message(message: str) -> ParsedOffer:
    discount_type, discount_value = _extract_discount_info(message)

    if discount_value == 0:
        logger.debug(f"No valid discount found in: {message}")
        return None

    bank_name = _extract_bank_name(message)

    if not bank_name or bank_name == "UNKNOWN":
        logger.debug(f"Could not identify bank in: {message}")
        return None

    max_discount = _extract_max_discount(message)

    payment_instrument = _extract_payment_instruments(message)

    offer_id = _generate_offer_id(
        bank_name, discount_type, discount_value, payment_instrument, max_discount
    )

    title = message.strip()

    return ParsedOffer(
        offer_id=offer_id,
        title=title,
        description=message,
        bank_name=bank_name,
        discount_type=discount_type,
        discount_value=Decimal(str(discount_value)),
        min_order_value=Decimal("0"),
        max_discount=Decimal(str(max_discount)) if max_discount else None,
        payment_instrument=payment_instrument,
        terms=message,
        valid_from=None,
        valid_to=None,
        raw_data={"promotionMessage": message},
    )


def _extract_discount_info(message: str) -> tuple:
    percent_match = re.search(r"(\d+(?:\.\d+)?)\s*%", message)

    flat_match = re.search(r"(?:Flat\s*)?₹\s*([\d,]+)", message, re.IGNORECASE)

    if percent_match:
        discount_value = float(percent_match.group(1))
        return "PERCENTAGE", discount_value
    elif flat_match:
        discount_value = float(flat_match.group(1).replace(",", ""))
        return "FLAT", discount_value
    else:
        return "FLAT", 0


def _extract_max_discount(message: str) -> float:
    max_match = re.search(r"up\s*to\s*₹\s*([\d,]+)", message, re.IGNORECASE)

    if max_match:
        return float(max_match.group(1).replace(",", ""))

    return None


def _extract_bank_name(message: str) -> str:
    bank_patterns = {
        "AXIS": [r"axis\s+bank", r"\baxis\b"],
        "HDFC": [r"hdfc\s+bank", r"\bhdfc\b"],
        "SBI": [r"sbi\s+credit", r"\bsbi\b"],
        "ICICI": [r"icici\s+", r"\bicici\b"],
        "BOB": [r"bobcard", r"bank\s+of\s+baroda", r"\bbob\b"],
        "CANARA": [r"canara\s+bank", r"\bcanara\b"],
        "BAJAJ": [r"bajaj\s+finserv", r"\bbajaj\b"],
        "IDFC": [r"idfc\s+", r"\bidfc\b"],
        "KOTAK": [r"kotak\s+", r"\bkotak\b"],
        "YES": [r"yes\s+bank", r"\byes\b"],
        "INDUSIND": [r"indusind", r"indus\s+ind"],
        "STANDARD_CHARTERED": [r"standard\s+chartered", r"\bsc\s+bank\b"],
        "CITI": [r"citi\s*bank", r"\bciti\b"],
        "HSBC": [r"hsbc"],
        "RBL": [r"rbl\s+bank", r"\brbl\b"],
    }

    message_lower = message.lower()

    for bank_name, patterns in bank_patterns.items():
        for pattern in patterns:
            if re.search(pattern, message_lower):
                return bank_name

    if "flipkart" in message_lower:
        if "axis" in message_lower:
            return "AXIS"
        elif "sbi" in message_lower:
            return "SBI"

    return "UNKNOWN"


def _extract_payment_instruments(message: str) -> str:
    """Extract single payment instrument"""
    message_lower = message.lower()

    if re.search(r"\bemi\b", message_lower):
        return "EMI_OPTIONS"

    if re.search(r"debit\s+card", message_lower):
        return "DEBIT"

    if re.search(r"credit\s+card", message_lower):
        return "CREDIT"

    return "CREDIT"


def _generate_offer_id(
    bank_name: str,
    discount_type: str,
    discount_value: float,
    instrument: str,
    max_discount: float = None,
) -> str:
    """
    Generate unique offer ID.

    Format: BANK_TYPE_VALUE_MAXCAP_INSTRUMENT
    Example: HDFC_PERCENTAGE_8_1250_EMI_OPTIONS
    """
    max_part = f"_{int(max_discount)}" if max_discount else ""
    offer_id = (
        f"{bank_name}_{discount_type}_{int(discount_value)}{max_part}_{instrument}"
    )
    return offer_id.upper()


def parse_flipkart_offers(flipkart_response: Dict[str, Any]) -> List[ParsedOffer]:
    """
    Main entry point for parsing Flipkart offers.

    This function handles the Flipkart conditionalPromotion format.
    Update this if Flipkart's API structure changes.
    """
    return parse_flipkart_conditional_promotions(flipkart_response)
