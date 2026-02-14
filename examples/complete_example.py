"""
Complete usage example - All x402Nano Agent SDK features
"""

from decimal import Decimal
from x402nano_agent_sdk.agent import Agent
from x402nano_agent_sdk.types import AgentError
import time
# Initialize agent
agent = Agent(agent_url="http://127.0.0.1:7860")

wait_between_actions = True
wait_time_seconds = 3


# 1. CHECK BALANCE
print("\n=== Balance ===")
try:
    balance = agent.check_balance(True)  # Set to True to test auto-receive pending blocks feature
    print(f"Balance: {balance.balance} NANO")
    print(f"Pending: {balance.pending} NANO")
    print(f"Address: {balance.address}")
except AgentError as e:
    print(f"❌ Error [{e.error_code}]: {e.message}")
    exit()

# 2. CHECK SUFFICIENT BALANCE FOR PAYMENT
print("\n=== Checking Sufficient Balance for Payment ===")
# Check for sufficient balance before proceeding
if Decimal(balance.balance) < Decimal("0.0002"):
    print(f"⚠️  Low balance! Please add a minumum of 0.0002 NANO to your own address: {balance.address}.")
    print("The example needs funds to demonstrate sending payments.")

    exit()  # Stop here if low balance


if wait_between_actions: time.sleep(wait_time_seconds)


# 3. CREATE PAYMENT REQUEST
print(f"\n=== Payment Request for {balance.address}===")
try:
    payment_req = agent.request_payment("0.0001")
    print(f"Transaction ID: {payment_req.transaction_id}")
    print(f"Receive Address: {payment_req.receive_address}")
    print(f"⚠️  EXACT Amount (with offset): {payment_req.amount} NANO")
    print(f"    → Payer MUST send this exact amount for payment matching!")
except AgentError as e:
    print(f"❌ Error [{e.error_code}]: {e.message}")
    exit()


if wait_between_actions: time.sleep(wait_time_seconds)


# 4. SEND PAYMENT
print("\n=== Send Payment ===")
try:
    # When responding to payment request: use exact amount with offset
    # For normal sends: use any amount you want
    pay_req = agent.pay(
        address=payment_req.receive_address,
        amount=payment_req.amount  # Using payment request amount (with offset)
    )
    print(f"✅ Payment sent! To {payment_req.receive_address}")
    print(f"   Amount: {payment_req.amount} NANO")
except AgentError as e:
    print(f"❌ Error [{e.error_code}]: {e.message}")
    exit()


if wait_between_actions: time.sleep(wait_time_seconds)


# 5. CHECK PAYMENT STATUS
print("\n=== Payment Status ===")
try:
    status = agent.check_payment_status(
        payment_req.transaction_id,
    )
    print(f"Status: {status.get('response')}")
    print(f"Message: {status.get('message')}")
except AgentError as e:
    print(f"❌ Error [{e.error_code}]: {e.message}")
    exit()


print(f"⚠️ Only enable the following section when you want to test donate feature.")
print(f"⚠️ Make sure your wallet has sufficient balance to cover donation amount (0.00001) Nano.")

if wait_between_actions: time.sleep(wait_time_seconds)


# 6. DONATION
if False: # Set to True to test donation feature
    print("\n=== Donation ===")
    try:
        donation = agent.donate("0.00001")
        print(f"✅ Donation sent! Amount: {donation.amount} NANO")
    except AgentError as e:
        print(f"❌ Error [{e.error_code}]: {e.message}")
        exit()


if wait_between_actions: time.sleep(wait_time_seconds)


# 7. CREDITS INFO
print("\n=== Credits System ===")
try:
    credits = agent.get_credits_info()
    print(f"Available Credits: {credits.credits}")
    print(f"10 credits = {credits.price_10} NANO")
    print(f"1000 credits = {credits.price_1000} NANO")
except AgentError as e:
    print(f"❌ Error [{e.error_code}]: {e.message}")
    exit()


print(f"⚠️ Only enable the following section when you want to test credits feature.")
print(f"⚠️ Make sure your wallet has sufficient balance to cover credit top-up and donation amounts.")
print(f"⚠️ This will topup your credtis by 10 costing ~you {credits.price_10} NANO.")


if wait_between_actions: time.sleep(wait_time_seconds)

if False: # Set to True to test credits feature
    # 8. TOP-UP CREDITS
    print("\n=== Top-Up Credits ===")
    try:
        topup = agent.topup_credits(10)
        print(f"topped up {topup.topped_up_credits} credits!")
        print(f"New Credits Balance: {topup.new_credits_balance} credits")

    except AgentError as e:
        print(f"❌ Error [{e.error_code}]: {e.message}")
        exit()

