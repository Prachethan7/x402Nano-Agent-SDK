"""Main Agent class for x402Nano payments"""

import requests
import uuid
from typing import Optional, Dict, Any
from .types import AgentError, PaymentResult, PaymentRequest, Balance, CreditsInfo, TopupResponse, DonationInfo


class Agent:
    """
    x402Nano Agent for AI-to-AI Nano payments
    
    Example:
        >>> agent = Agent(
        ...     agent_url="http://127.0.0.1:7860",
        ... )
        >>> result = agent.pay("nano_1abc...", "0.001")
    """
    
    def __init__(
        self,
        agent_url: str = "http://127.0.0.1:7860",
        session_id: Optional[str] = None
    ):
        """
        Initialize x402Nano Agent
        
        Args:
            agent_url: URL of x402Nano-Agent instance
            session_id: Optional session ID for tracking
        """
        self.agent_url = agent_url.rstrip('/')
        self.session_id = session_id or str(uuid.uuid4())
        
    def _send_command(self, message: str) -> Dict[str, Any]:
        """Send command to agent via streaming API"""
        response = requests.post(
            f"{self.agent_url}/api/chat/stream",
            json={
                "message": message,
                "mode": "strict",
                "session_id": self.session_id
            },
            stream=True
        )
        response.raise_for_status()
        
        # Parse SSE response - wait for final message (awaiting_next is None)
        final_data = {}
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    import json
                    data = json.loads(line[6:])
                    final_data = data
                    
                    # Only return when operation is complete (awaiting_next is None)
                    # AND we have a success/error response
                    if (data.get('response') in ['success', 'error'] and 
                        data.get('awaiting_next') is None):
                        return data
        
        return final_data
    
    def pay(self, address: str, amount: str) -> PaymentResult:
        """
        Send Nano payment
        
        Args:
            address: Destination Nano address
            amount: Amount in NANO (e.g., "0.001")
            
        Returns:
            PaymentResult with transaction details

        Raises:
            AgentError: If payment fails (insufficient balance, invalid address, etc.)
        """

        result = self._send_command(f"nano.send {address} {amount}")
        if result.get('response') == 'success':
            data = result.get('data', {})
            return PaymentResult(
                hash=data.get('hash'),
                amount=amount,
                destination=address,
                message="Payment sent successfully"
            )
        else:
            error_data = result.get('data', {})
            raise AgentError(
                error_code=error_data.get('error_code', 'ERROR'),
                message=error_data.get('message', 'Unknown error')
            )
    
    def request_payment(self, amount: str) -> PaymentRequest:
        """
        Create payment request for AI-to-AI transactions
        
        Args:
            amount: Amount in NANO
            
        Returns:
            PaymentRequest with transaction ID and receive address

        Raises:
            AgentError: If payment request creation fails
        """
        result = self._send_command(f"payment.request {amount}")
        
        if result.get('response') == 'success':
            data = result.get('data', {})
            return PaymentRequest(
                success=True,
                transaction_id=data['transaction_id'],
                receive_address=data['receive_address'],
                amount=data['amount'],
            )
        else:
            error_data = result.get('data', {})
            raise AgentError(
                error_code=error_data.get('error_code', 'ERROR'),
                message=error_data.get('message', 'Unknown error')
            )


    
    def check_balance(self, auto_receive_pending_blocks: bool = True) -> Balance:
        """
        Check wallet balance
        
        Args:
            auto_receive_pending_blocks: Whether to automatically receive pending blocks before checking balance (default: True)
            
        Returns:
            Balance with balance, pending, and address fields
        Raises: 
            AgentError: If balance retrieval fails
        """
        result = self._send_command(f"balance.check {auto_receive_pending_blocks}")
        if result.get('response') == 'success':
            data = result.get('data', {})
            return Balance(
                balance=data.get('balance', '0'),
                pending=data.get('pending', '0'),
                address=data.get('address', '')
            )
        else:
            error_data = result.get('data', {})
            raise AgentError(
                error_code=error_data.get('error_code', 'ERROR'),
                message=error_data.get('message', 'Unknown error')
            )

    
    def check_payment_status(self, transaction_id: str) -> dict:
        """
        Check status of payment request
        
        Args:
            transaction_id: Transaction ID from payment request
            
        Returns:
            Dict with 'response' (success/error/pending/confirmed), 'message', and optional 'data' fields

        """
        result = self._send_command(f"payment.status {transaction_id}")
        return result
    
    def get_credits_info(self) -> CreditsInfo:
        """
        Get available credits and pricing for credit packages
        
        Returns:
            CreditsInfo with available credits and package pricing
            
        Raises:
            AgentError: If credits info retrieval fails
        """
        result = self._send_command("credits.info")
        if result.get('response') == 'success':
            data = result.get('data', {})
            return CreditsInfo(
                credits=data['credits'],
                price_10=data['price_10'],
                price_50=data['price_50'],
                price_100=data['price_100'],
                price_500=data['price_500'],
                price_1000=data['price_1000'],
                price_5000=data['price_5000'],
                price_10000=data['price_10000'],
                price_50000=data['price_50000'],
                price_100000=data['price_100000']
            )
        else:
            error_data = result.get('data', {})
            raise AgentError(
                error_code=error_data.get('error_code', 'ERROR'),
                message=error_data.get('message', 'Unknown error')
            )
    
    def topup_credits(self, amount: int) -> TopupResponse:
        """
        Create credit top-up request with payment details
        
        Args:
            amount: Number of credits (must be one of: 10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000)
            
        Returns:
            TopupResponse with topped-up credits and new balance
            
        Raises:
            AgentError: If top-up request fails or invalid amount
        """
        valid_amounts = [10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000]
        if amount not in valid_amounts:
            raise ValueError(f"Amount must be one of: {valid_amounts}")
        
        result = self._send_command(f"credits.topup {amount}")
        
        if result.get('response') == 'success':
            data = result.get('data', {})
            return TopupResponse(
                topped_up_credits=data['topped_up_credits'],
                new_credits_balance=data['new_credits_balance']
            )
        else:
            error_data = result.get('data', {})
            raise AgentError(
                error_code=error_data.get('error_code', 'ERROR'),
                message=error_data.get('message', 'Unknown error')
            )
    
    def donate(self, amount: str) -> DonationInfo:
        """
        Get donation address for platform support
        
        Args:
            amount: Amount in NANO to donate (e.g., "0.1")
            
        Returns:
            DonationInfo with donation address and amount
            
        Raises:
            AgentError: If donation info retrieval fails
        """
        result = self._send_command(f"donate.nano {amount}")
        
        if result.get('response') == 'success':
            data = result.get('data', {})
            return DonationInfo(
                donate_address=data['donate_address'],
                amount=data['amount']
            )
        else:
            error_data = result.get('data', {})
            raise AgentError(
                error_code=error_data.get('error_code', 'ERROR'),
                message=error_data.get('message', 'Unknown error')
            )
    
    def clear_session(self) -> bool:
        """
        Clear session state and lock wallet
        
        Returns:
            True if successful
        """
        response = requests.post(
            f"{self.agent_url}/api/clear",
            json={"session_id": self.session_id}
        )
        response.raise_for_status()
        
        result = response.json()
        return result.get('success', False)
    