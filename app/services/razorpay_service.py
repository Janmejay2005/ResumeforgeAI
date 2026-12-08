import hmac
import hashlib
import logging
import uuid
from typing import Dict, Any
from app.config import settings

logger = logging.getLogger("resumeforge")

class RazorpayService:
    def __init__(self):
        self.key_id = settings.RAZORPAY_KEY_ID
        self.key_secret = settings.RAZORPAY_KEY_SECRET
        self.client = None
        
        if self.key_id and self.key_secret and not self.key_id.startswith("rzp_test_your_"):
            try:
                import razorpay
                self.client = razorpay.Client(auth=(self.key_id, self.key_secret))
                logger.info("Razorpay client initialized successfully.")
            except Exception as e:
                logger.warning(f"Failed to initialize Razorpay client: {e}")

    def create_order(self, amount_inr: int = 49) -> Dict[str, Any]:
        """Creates a Razorpay payment order for ₹49 (4900 Paise)."""
        amount_paise = amount_inr * 100
        receipt = f"rec_{uuid.uuid4().hex[:10]}"

        if self.client and not settings.free_downloads_enabled:
            try:
                order_data = {
                    "amount": amount_paise,
                    "currency": "INR",
                    "receipt": receipt,
                    "payment_capture": 1
                }
                order = self.client.order.create(data=order_data)
                return {
                    "success": True,
                    "order_id": order["id"],
                    "amount": order["amount"],
                    "currency": order["currency"],
                    "key_id": self.key_id,
                    "is_simulated": False
                }
            except Exception as e:
                logger.error(f"Error creating Razorpay order: {e}")

        if not settings.simulated_payments_enabled:
            raise RuntimeError("Payment provider is not configured for live payments")

        # Simulated orders are explicitly restricted to a local/test environment.
        simulated_id = f"order_sim_{uuid.uuid4().hex[:12]}"
        return {
            "success": True,
            "order_id": simulated_id,
            "amount": amount_paise,
            "currency": "INR",
            "key_id": self.key_id or "rzp_test_demo12345",
            "is_simulated": True
        }

    def verify_payment(self, order_id: str, payment_id: str, signature: str) -> bool:
        """Verifies HMAC signature of Razorpay payment."""
        if order_id.startswith("order_sim_"):
            if not settings.simulated_payments_enabled:
                return False
            logger.info(f"Verified simulated payment for order {order_id}")
            return True

        if not self.key_secret:
            return False

        try:
            msg = f"{order_id}|{payment_id}"
            generated_signature = hmac.new(
                self.key_secret.encode(),
                msg.encode(),
                hashlib.sha256
            ).hexdigest()
            return hmac.compare_digest(generated_signature, signature)
        except Exception as e:
            logger.error(f"Signature verification error: {e}")
            return False

razorpay_service = RazorpayService()
