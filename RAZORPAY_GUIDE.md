# Razorpay Subscription Integration Guide

## Overview
Subscription billing using Razorpay for plan management, payment processing, and automatic renewals.

## Plans & Pricing

### FREE Plan
- **Price:** ₹0 (7-day trial)
- **Max Employees:** 5
- **Features:** Basic attendance, payroll
- **Billing:** No billing required

### BASIC Plan
- **Price:** ₹999/month
- **Max Employees:** 50
- **Features:** Full attendance, payroll, reports
- **Billing:** Monthly automatic

### PROFESSIONAL Plan
- **Price:** ₹2,999/month
- **Max Employees:** 200
- **Features:** Everything + WhatsApp integration
- **Billing:** Monthly automatic

### ENTERPRISE Plan
- **Price:** ₹9,999/month
- **Max Employees:** Unlimited
- **Features:** Everything + priority support
- **Billing:** Monthly automatic

## Subscription Flow

### 1. Trial Period
- New signups get 7-day FREE trial
- Full access to features
- No payment required
- Automatic expiry after 7 days

### 2. Trial to Paid Conversion
```
Trial Expired → Choose Plan → Payment → Subscription Active
```

### 3. Subscription Renewal
- Automatic monthly billing
- Email notification 3 days before renewal
- Failed payment triggers retry (3 attempts)
- Grace period of 2 days after expiry

## API Endpoints

### Get Subscription Status
```http
GET /api/subscription/status
Authorization: Bearer <token>
```

**Response:**
```json
{
  "company_id": "uuid",
  "company_name": "ABC Construction",
  "plan": "PROFESSIONAL",
  "subscription_status": "active",
  "is_active": true,
  "max_employees": 200,
  "trial_end_date": null,
  "current_period_end": "2026-04-23T00:00:00Z",
  "next_billing_date": "2026-04-23T00:00:00Z",
  "last_payment_date": "2026-03-23T00:00:00Z",
  "last_payment_amount": 2999.0
}
```

### Create Subscription Order
```http
POST /api/subscription/create-order
Authorization: Bearer <token>
Content-Type: application/json

{
  "plan": "PROFESSIONAL",
  "payment_type": "subscription"
}
```

**Response:**
```json
{
  "order_id": "order_xyz",
  "amount": 299900,
  "currency": "INR",
  "plan": "PROFESSIONAL",
  "key_id": "rzp_live_..."
}
```

### Verify Payment
```http
POST /api/subscription/verify-payment
Authorization: Bearer <token>
Content-Type: application/json

{
  "razorpay_order_id": "order_xyz",
  "razorpay_payment_id": "pay_abc",
  "razorpay_signature": "signature_hash",
  "company_id": "uuid"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Subscription activated for PROFESSIONAL plan",
  "company_id": "uuid",
  "plan": "PROFESSIONAL",
  "next_billing_date": "2026-04-23T00:00:00Z"
}
```

## Webhook Events

### Payment Captured
```json
{
  "event": "payment.captured",
  "payload": {
    "payment": {
      "entity": {
        "id": "pay_abc",
        "amount": 299900,
        "status": "captured"
      }
    }
  }
}
```

### Payment Failed
```json
{
  "event": "payment.failed",
  "payload": {
    "payment": {
      "entity": {
        "id": "pay_abc",
        "status": "failed",
        "error_description": "Card declined"
      }
    }
  }
}
```

### Subscription Charged
```json
{
  "event": "subscription.charged",
  "payload": {
    "subscription": {
      "entity": {
        "id": "sub_xyz",
        "current_start": 1711152000,
        "current_end": 1713744000
      }
    }
  }
}
```

## Subscription Status Values

| Status | Description | Access |
|--------|-------------|--------|
| `trial` | In trial period | ✅ Full access |
| `active` | Paid subscription active | ✅ Full access |
| `expired` | Subscription expired | ❌ Blocked from payroll |
| `cancelled` | User cancelled | ❌ Blocked from payroll |

## Blocking Rules

### Payroll Generation
- ✅ Allowed: trial (not expired), active
- ❌ Blocked: expired, cancelled, trial expired

**Error Message:**
```json
{
  "detail": "Payroll generation blocked: Trial period has expired. Please upgrade your plan."
}
```

### Employee Creation
- Check against `max_employees` limit
- Show upgrade prompt when limit reached

## Setup Requirements

### 1. Razorpay Account
- Sign up at https://razorpay.com
- Get API keys from Dashboard
- Enable subscriptions

### 2. Environment Variables
```bash
RAZORPAY_KEY_ID=rzp_live_...
RAZORPAY_KEY_SECRET=your_secret_key
```

### 3. Webhook Configuration
Configure in Razorpay Dashboard:
```
Webhook URL: https://your-domain.com/api/subscription/webhook
Events: payment.captured, payment.failed, subscription.charged, subscription.cancelled
```

## Frontend Integration Example

```javascript
// Load Razorpay checkout
const options = {
  key: orderData.key_id,
  amount: orderData.amount,
  currency: orderData.currency,
  order_id: orderData.order_id,
  name: "Payroll System",
  description: `${orderData.plan} Plan Subscription`,
  handler: async function(response) {
    // Verify payment
    const result = await api.post('/subscription/verify-payment', {
      razorpay_order_id: response.razorpay_order_id,
      razorpay_payment_id: response.razorpay_payment_id,
      razorpay_signature: response.razorpay_signature,
      company_id: user.company_id
    });
    
    if (result.status === 'success') {
      toast.success('Subscription activated!');
    }
  },
  prefill: {
    email: user.email,
    contact: user.phone
  }
};

const rzp = new window.Razorpay(options);
rzp.open();
```

## Testing

### Test Cards (Razorpay Test Mode)
- **Success:** 4111 1111 1111 1111
- **Failure:** 4000 0000 0000 0002

### Test Flow
1. Create company with FREE plan
2. Wait for trial to expire (or manually set trial_end_date)
3. Attempt payroll generation → Should be blocked
4. Upgrade to BASIC plan
5. Complete payment
6. Verify subscription status = 'active'
7. Generate payroll → Should work

## Security

### Payment Signature Verification
All payment responses are verified using Razorpay signature verification to prevent tampering.

### Company Isolation
Each company's subscription is isolated and cannot be accessed by other companies.

### Webhook Authentication
Webhook events should be verified using Razorpay webhook secret (future enhancement).

## Future Enhancements

1. **Annual Plans** - Discount for yearly billing
2. **Plan Downgrade** - Graceful downgrade at period end
3. **Proration** - Handle mid-cycle upgrades
4. **Usage-based Billing** - Charge per employee
5. **Invoice Generation** - Automatic GST invoices
6. **Payment Reminders** - Email/SMS before due date
7. **Failed Payment Recovery** - Smart retry logic
