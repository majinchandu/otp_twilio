from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal

from otp_service import otp_service
from twilio_service import twilio_service
from config import config

app = FastAPI(
    title="OTP Service API",
    description="API for generating and verifying OTPs via SMS or Voice Call",
    version="1.0.0"
)

# CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class SendOTPRequest(BaseModel):
    phone_number: str
    method: Literal["sms", "call"]

class SendOTPResponse(BaseModel):
    success: bool
    message: str

class VerifyOTPRequest(BaseModel):
    phone_number: str
    otp: str

class VerifyOTPResponse(BaseModel):
    success: bool
    message: str


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "healthy", "service": "OTP Service API"}


@app.post("/api/send-otp", response_model=SendOTPResponse)
async def send_otp(request: SendOTPRequest):
    """
    Generate and send OTP to the specified phone number
    
    - **phone_number**: Phone number with country code (e.g., +1234567890)
    - **method**: Delivery method - "sms" or "call"
    """
    try:
        # Generate OTP
        otp = otp_service.generate_otp(request.phone_number)
        
        # Send via chosen method
        if request.method == "sms":
            result = twilio_service.send_sms(request.phone_number, otp)
        else:
            result = twilio_service.make_call(request.phone_number, otp)
        
        return SendOTPResponse(
            success=result["success"],
            message=result["message"]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@app.post("/api/verify-otp", response_model=VerifyOTPResponse)
async def verify_otp(request: VerifyOTPRequest):
    """
    Verify the OTP for the specified phone number
    
    - **phone_number**: Phone number with country code
    - **otp**: The 6-digit OTP to verify
    """
    try:
        success, message = otp_service.verify_otp(request.phone_number, request.otp)
        return VerifyOTPResponse(success=success, message=message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
