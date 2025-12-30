from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from config import config

class TwilioService:
    """Service for sending SMS and making Voice calls via Twilio"""
    
    def __init__(self):
        self.client = None
        self.phone_number = config.TWILIO_PHONE_NUMBER
        
        if config.TWILIO_ACCOUNT_SID and config.TWILIO_AUTH_TOKEN:
            self.client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
    
    def _check_client(self):
        """Check if Twilio client is configured"""
        if not self.client:
            raise ValueError("Twilio credentials not configured. Please set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in .env file.")
    
    def send_sms(self, to_number: str, otp: str) -> dict:
        """
        Send OTP via SMS
        Returns: dict with success status and message
        """
        self._check_client()
        
        try:
            sms_body = (
                f"🔐 OTP Verification\n\n"
                f"Your OTP is: {otp}\n\n"
                f"This code will expire in 5 minutes.\n\n"
                f"Developed by Chanderveer Singh Chauhan for testing purposes. "
                f"Please ignore if not requested."
            )
            message = self.client.messages.create(
                body=sms_body,
                from_=self.phone_number,
                to=to_number
            )
            return {
                "success": True,
                "message": f"OTP sent successfully via SMS",
                "sid": message.sid
            }
        except TwilioRestException as e:
            return {
                "success": False,
                "message": f"Failed to send SMS: {str(e)}"
            }
    
    def make_call(self, to_number: str, otp: str) -> dict:
        """
        Make a voice call to deliver OTP
        Returns: dict with success status and message
        """
        self._check_client()
        
        # Create TwiML to speak the OTP
        otp_spoken = " ".join(list(otp))  # "123456" -> "1 2 3 4 5 6"
        twiml = f"""
        <Response>
            <Say voice="alice">Hello! This is an automated call from the OTP verification system developed by Chanderveer Singh Chauhan for testing purposes.</Say>
            <Pause length="1"/>
            <Say voice="alice">Your one time password is: {otp_spoken}.</Say>
            <Pause length="1"/>
            <Say voice="alice">I repeat, your one time password is: {otp_spoken}.</Say>
            <Pause length="1"/>
            <Say voice="alice">This code will expire in 5 minutes. Please ignore this call if you did not request it. Goodbye!</Say>
        </Response>
        """
        
        try:
            call = self.client.calls.create(
                twiml=twiml,
                from_=self.phone_number,
                to=to_number
            )
            return {
                "success": True,
                "message": f"OTP call initiated successfully",
                "sid": call.sid
            }
        except TwilioRestException as e:
            return {
                "success": False,
                "message": f"Failed to make call: {str(e)}"
            }

# Singleton instance
twilio_service = TwilioService()
