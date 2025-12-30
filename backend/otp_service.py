import random
import time
from typing import Dict, Optional, Tuple

class OTPService:
    """Service for generating and validating OTPs"""
    
    def __init__(self, expiry_seconds: int = 300):
        self.expiry_seconds = expiry_seconds
        # In-memory storage: {phone_number: (otp, timestamp)}
        self._otp_store: Dict[str, Tuple[str, float]] = {}
    
    def generate_otp(self, phone_number: str) -> str:
        """Generate a 6-digit OTP for the given phone number"""
        otp = str(random.randint(100000, 999999))
        self._otp_store[phone_number] = (otp, time.time())
        return otp
    
    def verify_otp(self, phone_number: str, otp: str) -> Tuple[bool, str]:
        """
        Verify the OTP for the given phone number
        Returns: (success, message)
        """
        if phone_number not in self._otp_store:
            return False, "No OTP found for this number. Please request a new OTP."
        
        stored_otp, timestamp = self._otp_store[phone_number]
        
        # Check expiry
        if time.time() - timestamp > self.expiry_seconds:
            del self._otp_store[phone_number]
            return False, "OTP has expired. Please request a new OTP."
        
        # Check OTP match
        if stored_otp != otp:
            return False, "Invalid OTP. Please try again."
        
        # OTP verified successfully - remove from store
        del self._otp_store[phone_number]
        return True, "OTP verified successfully!"
    
    def get_otp(self, phone_number: str) -> Optional[str]:
        """Get the current OTP for a phone number (for testing purposes)"""
        if phone_number in self._otp_store:
            otp, _ = self._otp_store[phone_number]
            return otp
        return None

# Singleton instance
otp_service = OTPService()
