"""Type definitions for x402Nano Agent SDK"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class PaymentResult:
    """Result of a payment transaction"""
    hash: Optional[str] = None
    message: str = ""
    amount: str = ""
    destination: str = ""


@dataclass
class PaymentRequest:
    """Payment request details"""
    success: bool
    transaction_id: str
    receive_address: str
    amount: str


@dataclass
class Balance:
    """Wallet balance information"""
    balance: str
    pending: str = "0"
    address: str = ""


@dataclass
class CreditsInfo:
    """Credits information and pricing"""
    credits: int
    price_10: str
    price_50: str
    price_100: str
    price_500: str
    price_1000: str
    price_5000: str
    price_10000: str
    price_50000: str
    price_100000: str


@dataclass
class TopupRequest:
    """Credit top-up payment details"""
    payment_address: str
    nano_amount: str
    transaction_id: str
    credits_amount: int

@dataclass
class TopupResponse:
    """Top-up response details"""
    topped_up_credits: int
    new_credits_balance: int

@dataclass
class DonationInfo:
    """Donation payment details"""
    donate_address: str
    amount: str


@dataclass
class AgentError(Exception):
    def __init__(self, error_code: str, message: str):
        super().__init__(f"{error_code}: {message}")
        self.error_code = error_code
        self.message = message