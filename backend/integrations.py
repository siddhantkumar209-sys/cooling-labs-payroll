"""
WhatsApp Attendance Intake & Razorpay Subscription Integration
"""
import razorpay
from twilio.rest import Client
import os
from datetime import datetime, timezone, timedelta
import re

# Razorpay Configuration
RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_placeholder')
RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', 'test_secret_placeholder')
razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

# Twilio WhatsApp Configuration
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', 'AC_placeholder')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', 'token_placeholder')
TWILIO_WHATSAPP_NUMBER = os.environ.get('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')
twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Plan pricing (in INR)
PLAN_PRICING = {
    'FREE': {'amount': 0, 'max_employees': 5, 'interval': 'monthly'},
    'BASIC': {'amount': 99900, 'max_employees': 50, 'interval': 'monthly'},  # ₹999/month
    'PROFESSIONAL': {'amount': 299900, 'max_employees': 200, 'interval': 'monthly'},  # ₹2999/month
    'ENTERPRISE': {'amount': 999900, 'max_employees': 9999, 'interval': 'monthly'},  # ₹9999/month
}

class WhatsAppAttendanceParser:
    """Parse structured WhatsApp messages for attendance, OT, and advance"""
    
    @staticmethod
    def parse_attendance_message(message: str):
        """
        Parse attendance message format: ATT <EmpID> <Status> <SiteCode> [Date]
        Examples:
        - ATT EMP001 Present SITE1
        - ATT EMP001 HalfDay SITE1 2026-03-23
        - ATT EMP001 Leave SITE1
        """
        pattern = r'^ATT\s+(\w+)\s+(Present|HalfDay|Leave|Absent|WO|Holiday)\s+(\w+)(?:\s+(\d{4}-\d{2}-\d{2}))?$'
        match = re.match(pattern, message.strip(), re.IGNORECASE)
        
        if match:
            emp_id, status, site_code, date_str = match.groups()
            date = datetime.strptime(date_str, '%Y-%m-%d') if date_str else datetime.now(timezone.utc)
            return {
                'type': 'attendance',
                'emp_id': emp_id.upper(),
                'status': status.capitalize(),
                'site_code': site_code.upper(),
                'date': date
            }
        return None
    
    @staticmethod
    def parse_ot_message(message: str):
        """
        Parse OT message format: OT <EmpID> <Hours> <SiteCode> [Date]
        Examples:
        - OT EMP001 4.5 SITE1
        - OT EMP001 8 SITE1 2026-03-23
        """
        pattern = r'^OT\s+(\w+)\s+(\d+\.?\d*)\s+(\w+)(?:\s+(\d{4}-\d{2}-\d{2}))?$'
        match = re.match(pattern, message.strip(), re.IGNORECASE)
        
        if match:
            emp_id, hours, site_code, date_str = match.groups()
            date = datetime.strptime(date_str, '%Y-%m-%d') if date_str else datetime.now(timezone.utc)
            return {
                'type': 'ot',
                'emp_id': emp_id.upper(),
                'hours': float(hours),
                'site_code': site_code.upper(),
                'date': date
            }
        return None
    
    @staticmethod
    def parse_advance_message(message: str):
        """
        Parse advance message format: ADV <EmpID> <Amount> <SiteCode> [Date]
        Examples:
        - ADV EMP001 500 SITE1
        - ADV EMP001 1000 SITE1 2026-03-23
        """
        pattern = r'^ADV\s+(\w+)\s+(\d+\.?\d*)\s+(\w+)(?:\s+(\d{4}-\d{2}-\d{2}))?$'
        match = re.match(pattern, message.strip(), re.IGNORECASE)
        
        if match:
            emp_id, amount, site_code, date_str = match.groups()
            date = datetime.strptime(date_str, '%Y-%m-%d') if date_str else datetime.now(timezone.utc)
            return {
                'type': 'advance',
                'emp_id': emp_id.upper(),
                'amount': float(amount),
                'site_code': site_code.upper(),
                'date': date
            }
        return None
    
    @classmethod
    def parse_message(cls, message: str):
        """Parse any supported message type"""
        message = message.strip()
        
        if message.upper().startswith('ATT'):
            return cls.parse_attendance_message(message)
        elif message.upper().startswith('OT'):
            return cls.parse_ot_message(message)
        elif message.upper().startswith('ADV'):
            return cls.parse_advance_message(message)
        
        return None

def send_whatsapp_message(to_number: str, message: str):
    """Send WhatsApp message via Twilio"""
    try:
        if not to_number.startswith('whatsapp:'):
            to_number = f'whatsapp:{to_number}'
        
        message = twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            body=message,
            to=to_number
        )
        return message.sid
    except Exception as e:
        print(f"Error sending WhatsApp message: {e}")
        return None

class RazorpaySubscriptionManager:
    """Manage Razorpay subscriptions"""
    
    @staticmethod
    def create_subscription_plan(plan_name: str):
        """Create a Razorpay subscription plan"""
        plan_config = PLAN_PRICING.get(plan_name)
        if not plan_config or plan_config['amount'] == 0:
            return None
        
        try:
            plan = razorpay_client.plan.create({
                'period': plan_config['interval'],
                'interval': 1,
                'item': {
                    'name': f'Payroll System - {plan_name} Plan',
                    'description': f'Up to {plan_config["max_employees"]} employees',
                    'amount': plan_config['amount'],
                    'currency': 'INR'
                }
            })
            return plan['id']
        except Exception as e:
            print(f"Error creating Razorpay plan: {e}")
            return None
    
    @staticmethod
    def create_subscription(plan_id: str, customer_id: str, total_count: int = 12):
        """Create a subscription for a customer"""
        try:
            subscription = razorpay_client.subscription.create({
                'plan_id': plan_id,
                'customer_notify': 1,
                'total_count': total_count,
                'addons': []
            })
            return subscription
        except Exception as e:
            print(f"Error creating subscription: {e}")
            return None
    
    @staticmethod
    def create_customer(name: str, email: str, contact: str):
        """Create Razorpay customer"""
        try:
            customer = razorpay_client.customer.create({
                'name': name,
                'email': email,
                'contact': contact,
                'fail_existing': '0'
            })
            return customer['id']
        except Exception as e:
            print(f"Error creating customer: {e}")
            return None
    
    @staticmethod
    def verify_payment_signature(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str):
        """Verify Razorpay payment signature"""
        try:
            params_dict = {
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            }
            razorpay_client.utility.verify_payment_signature(params_dict)
            return True
        except Exception as e:
            print(f"Payment verification failed: {e}")
            return False
    
    @staticmethod
    def create_order(amount: int, currency: str = 'INR', receipt: str = None):
        """Create Razorpay order for one-time payment"""
        try:
            order = razorpay_client.order.create({
                'amount': amount,
                'currency': currency,
                'receipt': receipt or f'receipt_{datetime.now().timestamp()}',
                'payment_capture': 1
            })
            return order
        except Exception as e:
            print(f"Error creating order: {e}")
            return None

def check_subscription_status(company):
    """Check if company subscription is active"""
    # If on free trial
    if company.subscription_status == 'trial':
        if company.trial_end_date and datetime.now(timezone.utc) > company.trial_end_date:
            return False, "Trial period has expired. Please upgrade to a paid plan."
        return True, None
    
    # If on paid plan
    if company.subscription_status == 'active':
        if company.current_period_end and datetime.now(timezone.utc) > company.current_period_end:
            return False, "Subscription has expired. Please renew your plan."
        return True, None
    
    # If expired or cancelled
    if company.subscription_status in ['expired', 'cancelled']:
        return False, "Subscription is not active. Please renew or upgrade your plan."
    
    return True, None
