// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const sendOtpSection = document.getElementById('send-otp-section');
const verifyOtpSection = document.getElementById('verify-otp-section');
const successSection = document.getElementById('success-section');
const statusMessage = document.getElementById('status-message');

const phoneInput = document.getElementById('phone-number');
const otpInput = document.getElementById('otp-input');
const displayPhone = document.getElementById('display-phone');

const smsBtn = document.getElementById('sms-btn');
const callBtn = document.getElementById('call-btn');
const sendOtpBtn = document.getElementById('send-otp-btn');
const verifyOtpBtn = document.getElementById('verify-otp-btn');
const resendBtn = document.getElementById('resend-btn');
const backBtn = document.getElementById('back-btn');
const resetBtn = document.getElementById('reset-btn');

// State
let selectedMethod = 'sms';
let currentPhone = '';

// ===== Method Selection =====
smsBtn.addEventListener('click', () => selectMethod('sms'));
callBtn.addEventListener('click', () => selectMethod('call'));

function selectMethod(method) {
    selectedMethod = method;
    smsBtn.classList.toggle('active', method === 'sms');
    callBtn.classList.toggle('active', method === 'call');
}

// ===== Send OTP =====
sendOtpBtn.addEventListener('click', sendOTP);

async function sendOTP() {
    const phone = phoneInput.value.trim();
    
    // Validation
    if (!phone) {
        showStatus('Please enter a phone number', 'error');
        return;
    }
    
    if (!phone.startsWith('+')) {
        showStatus('Phone number must include country code (e.g., +1234567890)', 'error');
        return;
    }
    
    currentPhone = phone;
    setLoading(sendOtpBtn, true);
    hideStatus();
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/send-otp`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                phone_number: phone,
                method: selectedMethod
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showStatus(data.message, 'success');
            displayPhone.textContent = maskPhone(phone);
            showSection('verify');
        } else {
            const errorMsg = data.detail || data.message || 'Failed to send OTP';
            showStatus(errorMsg, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showStatus('Failed to connect to server. Make sure the backend is running.', 'error');
    } finally {
        setLoading(sendOtpBtn, false);
    }
}

// ===== Verify OTP =====
verifyOtpBtn.addEventListener('click', verifyOTP);

async function verifyOTP() {
    const otp = otpInput.value.trim();
    
    if (!otp || otp.length !== 6) {
        showStatus('Please enter the 6-digit OTP', 'error');
        return;
    }
    
    setLoading(verifyOtpBtn, true);
    hideStatus();
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/verify-otp`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                phone_number: currentPhone,
                otp: otp
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showSection('success');
        } else {
            const errorMsg = data.detail || data.message || 'Verification failed';
            showStatus(errorMsg, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showStatus('Failed to connect to server', 'error');
    } finally {
        setLoading(verifyOtpBtn, false);
    }
}

// ===== Resend OTP =====
resendBtn.addEventListener('click', async () => {
    showSection('send');
    phoneInput.value = currentPhone;
    hideStatus();
});

// ===== Navigation =====
backBtn.addEventListener('click', () => {
    showSection('send');
    otpInput.value = '';
    hideStatus();
});

resetBtn.addEventListener('click', () => {
    showSection('send');
    phoneInput.value = '';
    otpInput.value = '';
    currentPhone = '';
    hideStatus();
});

// ===== Helper Functions =====
function showSection(section) {
    sendOtpSection.classList.remove('active');
    verifyOtpSection.classList.remove('active');
    successSection.classList.remove('active');
    
    if (section === 'send') {
        sendOtpSection.classList.add('active');
    } else if (section === 'verify') {
        verifyOtpSection.classList.add('active');
        otpInput.focus();
    } else if (section === 'success') {
        successSection.classList.add('active');
    }
}

function showStatus(message, type = 'info') {
    statusMessage.textContent = message;
    statusMessage.className = `status-message show ${type}`;
}

function hideStatus() {
    statusMessage.classList.remove('show');
}

function setLoading(button, isLoading) {
    button.disabled = isLoading;
    button.classList.toggle('loading', isLoading);
}

function maskPhone(phone) {
    if (phone.length > 4) {
        return phone.slice(0, -4).replace(/./g, '*') + phone.slice(-4);
    }
    return phone;
}

// ===== Input Handling =====
// Only allow numbers in OTP input
otpInput.addEventListener('input', (e) => {
    e.target.value = e.target.value.replace(/\D/g, '').slice(0, 6);
});

// Submit OTP on Enter
otpInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && otpInput.value.length === 6) {
        verifyOTP();
    }
});

// Submit phone on Enter
phoneInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendOTP();
    }
});
