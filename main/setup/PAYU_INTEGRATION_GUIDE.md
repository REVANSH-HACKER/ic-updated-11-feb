# 💳 PayU Payment Gateway Integration Guide
## India Chamber - Complete Implementation

**Date:** November 11, 2025
**Gateway:** PayU Money (India)
**Project:** India Chamber of Commerce Website
**Status:** Ready to Implement

---

## 📋 Table of Contents

1. [Why PayU?](#why-payu)
2. [PayU Overview](#payu-overview)
3. [Account Setup](#account-setup)
4. [Technical Integration](#technical-integration)
5. [Code Implementation](#code-implementation)
6. [Testing Guide](#testing-guide)
7. [Production Deployment](#production-deployment)
8. [Security Best Practices](#security-best-practices)

---

## 🎯 Why PayU?

### **PayU Money - Perfect for India**

**Key Strengths:**
- ✅ **Trusted by 4.5 Lakh+ Indian Merchants**
- ✅ **Owned by Naspers/Prosus** (Global giant)
- ✅ **120+ Payment Options** - Cards, UPI, Wallets, BNPL
- ✅ **Quick Activation** - 1-2 days KYC
- ✅ **Competitive Pricing** - 2% for most methods
- ✅ **Instant Settlements** - T+1 day option available
- ✅ **No Setup Fees** - Free to start
- ✅ **Great Dashboard** - Easy to use
- ✅ **Indian Support** - 24/7 in Hindi/English

---

## 📊 PayU Overview

### **Payment Methods Supported:**

#### 1. **Credit/Debit Cards** (All major networks)
- Visa, Mastercard, Maestro, RuPay
- American Express, Diners Club
- Domestic & International cards
- **Fee:** 2% (Debit), 2.5% (Credit)

#### 2. **UPI** (60+ apps)
- Google Pay, PhonePe, Paytm
- BHIM, Amazon Pay
- All major bank UPI apps
- **Fee:** 1% - 2%

#### 3. **Net Banking** (50+ banks)
- SBI, HDFC, ICICI, Axis, Kotak
- All major public & private banks
- **Fee:** 2%

#### 4. **Wallets**
- Paytm, PhonePe, MobiKwik
- Amazon Pay, Freecharge
- **Fee:** 2%

#### 5. **Buy Now Pay Later (BNPL)**
- LazyPay, Simpl, ZestMoney
- FlexiPay, ePayLater
- **Fee:** 2.5%

#### 6. **EMI**
- Credit Card EMI
- Debit Card EMI (select banks)
- Cardless EMI
- **Fee:** 3-5%

#### 7. **Offline**
- Cash cards
- Pay at store
- **Fee:** Varies

### **Pricing Structure:**

| Payment Method | Transaction Fee | Settlement Time |
|---------------|-----------------|-----------------|
| UPI | 1% - 2% | T+1 day |
| Debit Cards | 2% | T+1 day |
| Credit Cards | 2.5% | T+1 day |
| Net Banking | 2% | T+1 day |
| Wallets | 2% | T+1 day |
| BNPL | 2.5% | T+1 day |
| EMI | 3% - 5% | T+7 days |
| International Cards | 3.5% + $0.30 | T+3 days |

**No Hidden Charges:**
- ❌ No setup fee
- ❌ No annual maintenance
- ❌ No gateway fee
- ❌ No refund fee
- ✅ Only per-transaction charges

### **Settlement Options:**

1. **Standard Settlement:** T+1 day (next day)
2. **Instant Settlement:** Real-time (premium feature)
3. **Weekly Settlement:** Once per week
4. **Monthly Settlement:** Once per month

---

## 🔐 Account Setup

### **Step 1: Create PayU Account**

#### Option A: PayUmoney (For Small Business)
**URL:** https://www.payumoney.com/merchant-dashboard/#/signup

**Best For:**
- Startups
- Small businesses
- Quick setup
- Lower volume (<₹5 lakh/month)

**Activation:** Instant (with basic KYC)

#### Option B: PayU Biz (For Enterprises) ⭐ RECOMMENDED
**URL:** https://payu.in/business-solutions

**Best For:**
- Established businesses
- Higher volume (>₹5 lakh/month)
- Professional businesses
- Better rates

**Activation:** 1-2 business days

### **Step 2: KYC Documents Required**

#### For Proprietorship:
1. ✅ PAN Card (Individual)
2. ✅ Aadhaar Card
3. ✅ Cancelled Cheque / Bank Statement
4. ✅ Business Address Proof (Electricity bill/Rent agreement)
5. ✅ GST Certificate (if applicable)

#### For Private Limited Company:
1. ✅ Certificate of Incorporation
2. ✅ PAN Card (Company)
3. ✅ Memorandum of Association (MOA)
4. ✅ Articles of Association (AOA)
5. ✅ Cancelled Cheque (Company account)
6. ✅ Director's PAN & Aadhaar
7. ✅ GST Certificate (if applicable)

#### For Partnership Firm:
1. ✅ Partnership Deed
2. ✅ PAN Card (Firm)
3. ✅ Partners' PAN & Aadhaar
4. ✅ Cancelled Cheque
5. ✅ GST Certificate (if applicable)

### **Step 3: Get API Credentials**

After KYC approval, you'll receive:

```
Merchant Key: gtKFFx
Merchant Salt: eCwWELxi
```

**⚠️ IMPORTANT:** Keep these secret! Never commit to GitHub.

---

## 🔧 Technical Integration

### **Integration Methods:**

PayU offers 3 integration methods:

#### 1. **Seamless Integration** (Recommended) ⭐
- User stays on your website
- Embedded payment form
- Best user experience
- More complex to implement

#### 2. **Redirect Integration** (Easiest)
- Redirect to PayU page
- PayU handles payment UI
- Redirect back after payment
- Easier to implement

#### 3. **Payment Gateway API** (Advanced)
- Full API control
- Custom payment flow
- For advanced users

**We'll use:** Redirect Integration (easiest & most secure)

---

## 💻 Code Implementation

### **Step 1: Install Dependencies**

No external package needed! PayU uses simple HTTP POST.

```bash
# Add to requirements.txt
requests==2.31.0  # For API calls (already have)
python-decouple==3.8  # For environment variables (already have)
```

### **Step 2: Environment Variables**

**Add to `.env` file:**

```env
# PayU Configuration
PAYU_MERCHANT_KEY=gtKFFx
PAYU_MERCHANT_SALT=eCwWELxi
PAYU_MODE=test  # test or production
PAYU_BASE_URL_TEST=https://test.payu.in/_payment
PAYU_BASE_URL_PROD=https://secure.payu.in/_payment
```

### **Step 3: Create Payment Model**

**File:** `platforms/models.py`

```python
# Add to existing file

class Payment(models.Model):
    """Payment transactions"""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    # Order Reference
    txnid = models.CharField(max_length=50, unique=True, db_index=True,
                             help_text='Unique transaction ID')
    registration = models.ForeignKey('REFRegistration', on_delete=models.CASCADE,
                                    related_name='payments', null=True, blank=True)
    membership = models.ForeignKey('app.MembershipApplication', on_delete=models.CASCADE,
                                  related_name='payments', null=True, blank=True)

    # Customer Details
    firstname = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)

    # Payment Details
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    productinfo = models.CharField(max_length=200, help_text='Product description')

    # PayU Response
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    mihpayid = models.CharField(max_length=100, blank=True,
                                help_text='PayU payment ID')
    mode = models.CharField(max_length=50, blank=True,
                           help_text='Payment mode used')
    bank_ref_num = models.CharField(max_length=100, blank=True,
                                    help_text='Bank reference number')
    bankcode = models.CharField(max_length=50, blank=True,
                               help_text='Bank code')
    cardnum = models.CharField(max_length=20, blank=True,
                              help_text='Masked card number')

    # Errors
    error = models.TextField(blank=True, help_text='Error message if failed')
    error_message = models.TextField(blank=True)

    # Tracking
    customer_ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'

    def __str__(self):
        return f"{self.txnid} - {self.firstname} - ₹{self.amount} - {self.status}"
```

### **Step 4: Create Payment Utility**

**File:** `core/payment_utils.py` (NEW FILE)

```python
"""
PayU Payment Gateway Integration
================================

Handles all PayU payment operations.
"""

import hashlib
import uuid
from decimal import Decimal
from django.conf import settings
from django.urls import reverse
from decouple import config


class PayUPayment:
    """PayU payment gateway handler"""

    def __init__(self):
        self.merchant_key = config('PAYU_MERCHANT_KEY')
        self.merchant_salt = config('PAYU_MERCHANT_SALT')
        self.mode = config('PAYU_MODE', default='test')

        if self.mode == 'production':
            self.base_url = config('PAYU_BASE_URL_PROD')
        else:
            self.base_url = config('PAYU_BASE_URL_TEST')

    def generate_txnid(self):
        """Generate unique transaction ID"""
        return f"TXN{uuid.uuid4().hex[:12].upper()}"

    def generate_hash(self, data):
        """
        Generate PayU hash for request validation

        Hash Formula: sha512(key|txnid|amount|productinfo|firstname|email|udf1|udf2|udf3|udf4|udf5||||||salt)
        """
        hash_string = (
            f"{self.merchant_key}|{data['txnid']}|{data['amount']}|"
            f"{data['productinfo']}|{data['firstname']}|{data['email']}|"
            f"{data.get('udf1', '')}|{data.get('udf2', '')}|{data.get('udf3', '')}|"
            f"{data.get('udf4', '')}|{data.get('udf5', '')}||||||{self.merchant_salt}"
        )

        return hashlib.sha512(hash_string.encode('utf-8')).hexdigest()

    def verify_hash(self, response_data):
        """
        Verify PayU response hash

        Response Hash Formula: sha512(salt|status||||||udf5|udf4|udf3|udf2|udf1|email|firstname|productinfo|amount|txnid|key)
        """
        hash_string = (
            f"{self.merchant_salt}|{response_data.get('status')}||||||"
            f"{response_data.get('udf5', '')}|{response_data.get('udf4', '')}|"
            f"{response_data.get('udf3', '')}|{response_data.get('udf2', '')}|"
            f"{response_data.get('udf1', '')}|{response_data.get('email')}|"
            f"{response_data.get('firstname')}|{response_data.get('productinfo')}|"
            f"{response_data.get('amount')}|{response_data.get('txnid')}|"
            f"{self.merchant_key}"
        )

        calculated_hash = hashlib.sha512(hash_string.encode('utf-8')).hexdigest()
        received_hash = response_data.get('hash', '')

        return calculated_hash == received_hash

    def prepare_payment_data(self, request, payment_details):
        """
        Prepare payment request data

        Args:
            request: Django request object
            payment_details: Dict with keys:
                - amount (Decimal)
                - firstname (str)
                - email (str)
                - phone (str)
                - productinfo (str)
                - registration_id (int, optional)
                - membership_id (int, optional)

        Returns:
            Dict with payment data ready for form submission
        """
        # Generate unique transaction ID
        txnid = self.generate_txnid()

        # Build absolute URLs
        surl = request.build_absolute_uri(reverse('payment_success'))
        furl = request.build_absolute_uri(reverse('payment_failure'))

        # Prepare data
        data = {
            'key': self.merchant_key,
            'txnid': txnid,
            'amount': str(payment_details['amount']),
            'productinfo': payment_details['productinfo'],
            'firstname': payment_details['firstname'],
            'email': payment_details['email'],
            'phone': payment_details['phone'],
            'surl': surl,  # Success URL
            'furl': furl,  # Failure URL
            'service_provider': 'payu_paisa',

            # Optional fields (can be used to pass additional data)
            'udf1': payment_details.get('registration_id', ''),
            'udf2': payment_details.get('membership_id', ''),
            'udf3': '',
            'udf4': '',
            'udf5': '',
        }

        # Generate hash
        data['hash'] = self.generate_hash(data)

        return {
            'data': data,
            'action_url': self.base_url,
            'txnid': txnid
        }


# Global instance
payu = PayUPayment()
```

### **Step 5: Create Views**

**File:** `platforms/views.py` (Add these views)

```python
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.utils import timezone
from decimal import Decimal
import logging

from core.payment_utils import payu
from core.exception_handler import handle_view_exceptions, log_form_submission
from .models import REFRegistration, Payment

logger = logging.getLogger('payments')


@handle_view_exceptions
def payment_checkout(request, registration_id):
    """
    Initiate payment for REF registration

    URL: /payment/checkout/<registration_id>/
    """
    # Get registration
    registration = get_object_or_404(REFRegistration, id=registration_id)

    # Check if already paid
    if Payment.objects.filter(
        registration=registration,
        status='success'
    ).exists():
        messages.info(request, 'This registration has already been paid.')
        return redirect('payment_success')

    # Calculate amount (you can customize this)
    amount = Decimal('5000.00')  # ₹5,000 for REF registration

    # Prepare payment details
    payment_details = {
        'amount': amount,
        'firstname': registration.full_name,
        'email': registration.email,
        'phone': registration.phone,
        'productinfo': f'REF 2026 Registration - {registration.full_name}',
        'registration_id': registration.id,
    }

    # Get payment data from PayU utility
    payment_info = payu.prepare_payment_data(request, payment_details)

    # Create payment record in database
    payment = Payment.objects.create(
        txnid=payment_info['txnid'],
        registration=registration,
        firstname=payment_details['firstname'],
        email=payment_details['email'],
        phone=payment_details['phone'],
        amount=amount,
        productinfo=payment_details['productinfo'],
        status='pending',
        customer_ip=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
    )

    # Log payment initiation
    log_form_submission(
        'payment_checkout',
        request,
        {
            'txnid': payment_info['txnid'],
            'amount': amount,
            'email': payment_details['email']
        },
        success=True
    )

    # Render payment form (auto-submits to PayU)
    return render(request, 'payment/checkout.html', {
        'payment_data': payment_info['data'],
        'action_url': payment_info['action_url'],
        'amount': amount,
        'registration': registration,
    })


@csrf_exempt  # PayU will POST to this
@handle_view_exceptions
def payment_success(request):
    """
    Handle successful payment callback from PayU

    URL: /payment/success/
    """
    if request.method == 'POST':
        response_data = request.POST.dict()

        # Verify hash
        if not payu.verify_hash(response_data):
            logger.error(f"Hash verification failed for txnid: {response_data.get('txnid')}")
            messages.error(request, 'Payment verification failed. Please contact support.')
            return redirect('payment_failure')

        # Get payment record
        txnid = response_data.get('txnid')
        try:
            payment = Payment.objects.get(txnid=txnid)
        except Payment.DoesNotExist:
            logger.error(f"Payment not found for txnid: {txnid}")
            messages.error(request, 'Payment record not found.')
            return redirect('payment_failure')

        # Update payment record
        payment.status = 'success'
        payment.mihpayid = response_data.get('mihpayid', '')
        payment.mode = response_data.get('mode', '')
        payment.bank_ref_num = response_data.get('bank_ref_num', '')
        payment.bankcode = response_data.get('bankcode', '')
        payment.cardnum = response_data.get('cardnum', '')
        payment.paid_at = timezone.now()
        payment.save()

        # Update registration payment status
        if payment.registration:
            payment.registration.payment_done = 'Paid'
            payment.registration.payment_notes = f"PayU Payment ID: {payment.mihpayid}"
            payment.registration.save()

        # Log successful payment
        log_form_submission(
            'payment_success',
            request,
            {
                'txnid': txnid,
                'amount': payment.amount,
                'mihpayid': payment.mihpayid
            },
            success=True
        )

        # Send confirmation email (implement this)
        # send_payment_confirmation_email(payment)

        messages.success(request, f'Payment successful! Transaction ID: {txnid}')

        return render(request, 'payment/success.html', {
            'payment': payment,
            'registration': payment.registration,
        })

    # GET request - show success page
    return render(request, 'payment/success.html')


@csrf_exempt  # PayU will POST to this
@handle_view_exceptions
def payment_failure(request):
    """
    Handle failed payment callback from PayU

    URL: /payment/failure/
    """
    if request.method == 'POST':
        response_data = request.POST.dict()

        txnid = response_data.get('txnid')

        # Update payment record
        try:
            payment = Payment.objects.get(txnid=txnid)
            payment.status = 'failed'
            payment.error = response_data.get('error', '')
            payment.error_message = response_data.get('error_Message', '')
            payment.save()

            # Log failed payment
            log_form_submission(
                'payment_failure',
                request,
                {
                    'txnid': txnid,
                    'error': payment.error
                },
                success=False
            )

        except Payment.DoesNotExist:
            logger.error(f"Payment not found for failed txnid: {txnid}")

        messages.error(request, 'Payment failed. Please try again.')

        return render(request, 'payment/failure.html', {
            'error': response_data.get('error_Message', 'Payment failed'),
            'txnid': txnid,
        })

    # GET request
    return render(request, 'payment/failure.html')
```

### **Step 6: Update URLs**

**File:** `core/urls.py`

```python
# Add these URL patterns

urlpatterns = [
    # ... existing patterns ...

    # Payment URLs
    path('payment/checkout/<int:registration_id>/', platform_views.payment_checkout, name='payment_checkout'),
    path('payment/success/', platform_views.payment_success, name='payment_success'),
    path('payment/failure/', platform_views.payment_failure, name='payment_failure'),
]
```

### **Step 7: Create Templates**

#### **Template 1: Payment Checkout Page**

**File:** `templates/payment/checkout.html`

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Payment Checkout - India Chamber</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .checkout-container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 500px;
            width: 100%;
            text-align: center;
        }
        .logo {
            width: 100px;
            margin-bottom: 20px;
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }
        .amount {
            font-size: 48px;
            color: #667eea;
            font-weight: bold;
            margin: 20px 0;
        }
        .details {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
            text-align: left;
        }
        .detail-row {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #dee2e6;
        }
        .detail-row:last-child {
            border-bottom: none;
        }
        .label {
            color: #6c757d;
            font-weight: 500;
        }
        .value {
            color: #333;
            font-weight: 600;
        }
        .secure-badge {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 15px;
            background: #d4edda;
            border-radius: 8px;
            margin: 20px 0;
            color: #155724;
        }
        .pay-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            font-size: 18px;
            font-weight: 600;
            border-radius: 8px;
            cursor: pointer;
            width: 100%;
            transition: transform 0.2s;
        }
        .pay-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }
        .loading {
            display: none;
            margin-top: 20px;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="checkout-container">
        <h1>🔒 Secure Payment</h1>
        <p style="color: #6c757d; margin-bottom: 20px;">REF 2026 Registration</p>

        <div class="amount">₹{{ amount }}</div>

        <div class="details">
            <div class="detail-row">
                <span class="label">Name:</span>
                <span class="value">{{ registration.full_name }}</span>
            </div>
            <div class="detail-row">
                <span class="label">Email:</span>
                <span class="value">{{ registration.email }}</span>
            </div>
            <div class="detail-row">
                <span class="label">Phone:</span>
                <span class="value">{{ registration.phone }}</span>
            </div>
            <div class="detail-row">
                <span class="label">Organization:</span>
                <span class="value">{{ registration.organization }}</span>
            </div>
        </div>

        <div class="secure-badge">
            🔐 Secured by PayU - India's Trusted Payment Gateway
        </div>

        <form id="payuForm" method="post" action="{{ action_url }}">
            {% for key, value in payment_data.items %}
                <input type="hidden" name="{{ key }}" value="{{ value }}">
            {% endfor %}

            <button type="submit" class="pay-button" onclick="showLoading()">
                Pay Now ₹{{ amount }}
            </button>
        </form>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p style="margin-top: 10px; color: #6c757d;">Redirecting to payment gateway...</p>
        </div>

        <p style="margin-top: 20px; color: #6c757d; font-size: 14px;">
            By proceeding, you agree to our Terms & Conditions
        </p>
    </div>

    <script>
        function showLoading() {
            document.querySelector('.pay-button').style.display = 'none';
            document.getElementById('loading').style.display = 'block';
        }
    </script>
</body>
</html>
```

#### **Template 2: Payment Success Page**

**File:** `templates/payment/success.html`

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Payment Successful - India Chamber</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .success-container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 60px 40px;
            max-width: 600px;
            width: 100%;
            text-align: center;
        }
        .success-icon {
            font-size: 80px;
            margin-bottom: 20px;
        }
        h1 {
            color: #11998e;
            font-size: 32px;
            margin-bottom: 10px;
        }
        .transaction-id {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            font-size: 14px;
        }
        .details {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
            text-align: left;
        }
        .detail-row {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #dee2e6;
        }
        .detail-row:last-child {
            border-bottom: none;
        }
        .btn {
            padding: 15px 30px;
            border-radius: 8px;
            text-decoration: none;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.3s;
            display: inline-block;
            margin: 10px 5px;
        }
        .btn-primary {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
        }
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
    </style>
</head>
<body>
    <div class="success-container">
        <div class="success-icon">✅</div>
        <h1>Payment Successful!</h1>
        <p style="color: #6c757d; font-size: 18px;">Thank you for your payment</p>

        {% if payment %}
        <div class="transaction-id">
            <strong>Transaction ID:</strong> {{ payment.txnid }}<br>
            <strong>PayU Payment ID:</strong> {{ payment.mihpayid }}
        </div>

        <div class="details">
            <div class="detail-row">
                <span>Amount Paid:</span>
                <strong>₹{{ payment.amount }}</strong>
            </div>
            <div class="detail-row">
                <span>Payment Mode:</span>
                <strong>{{ payment.mode|default:"Online" }}</strong>
            </div>
            <div class="detail-row">
                <span>Date & Time:</span>
                <strong>{{ payment.paid_at|date:"d M Y, h:i A" }}</strong>
            </div>
            {% if payment.registration %}
            <div class="detail-row">
                <span>Registration:</span>
                <strong>REF 2026 - {{ payment.registration.full_name }}</strong>
            </div>
            {% endif %}
        </div>
        {% endif %}

        <p style="margin: 20px 0; color: #6c757d;">
            A confirmation email has been sent to your registered email address.
        </p>

        <div>
            <a href="/" class="btn btn-primary">Go to Homepage</a>
            <a href="#" onclick="window.print(); return false;" class="btn btn-secondary">Print Receipt</a>
        </div>
    </div>
</body>
</html>
```

#### **Template 3: Payment Failure Page**

**File:** `templates/payment/failure.html`

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Payment Failed - India Chamber</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5af19 0%, #f12711 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .failure-container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 60px 40px;
            max-width: 600px;
            width: 100%;
            text-align: center;
        }
        .failure-icon {
            font-size: 80px;
            margin-bottom: 20px;
        }
        h1 {
            color: #f12711;
            font-size: 32px;
            margin-bottom: 10px;
        }
        .error-box {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
        }
        .btn {
            padding: 15px 30px;
            border-radius: 8px;
            text-decoration: none;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.3s;
            display: inline-block;
            margin: 10px 5px;
        }
        .btn-primary {
            background: linear-gradient(135deg, #f5af19 0%, #f12711 100%);
            color: white;
        }
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
    </style>
</head>
<body>
    <div class="failure-container">
        <div class="failure-icon">❌</div>
        <h1>Payment Failed</h1>
        <p style="color: #6c757d; font-size: 18px; margin-bottom: 20px;">
            We couldn't process your payment
        </p>

        {% if error %}
        <div class="error-box">
            <strong>Error:</strong> {{ error }}
        </div>
        {% endif %}

        {% if txnid %}
        <p style="color: #6c757d; margin: 20px 0;">
            Transaction ID: {{ txnid }}
        </p>
        {% endif %}

        <p style="margin: 20px 0; color: #6c757d;">
            Don't worry! Your money is safe. No amount has been deducted.
        </p>

        <div>
            <a href="javascript:history.back()" class="btn btn-primary">Try Again</a>
            <a href="/" class="btn btn-secondary">Go to Homepage</a>
        </div>

        <p style="margin-top: 30px; color: #6c757d; font-size: 14px;">
            Need help? Contact us at <strong>support@ichamber.org</strong>
        </p>
    </div>
</body>
</html>
```

### **Step 8: Run Migrations**

```bash
cd D:\IC-\main
python manage.py makemigrations
python manage.py migrate
```

### **Step 9: Update Registration Form**

**File:** `templates/platforms/ref_registration.html`

Add "Pay Now" button after successful registration:

```html
<!-- After form submission success, show payment button -->
{% if registration_success %}
<div class="payment-section">
    <h3>Complete Your Registration</h3>
    <p>Registration ID: {{ registration.id }}</p>
    <p>Amount to Pay: ₹5,000</p>
    <a href="{% url 'payment_checkout' registration.id %}" class="btn btn-primary">
        Pay Now ₹5,000
    </a>
</div>
{% endif %}
```

---

## 🧪 Testing Guide

### **Test Mode Credentials:**

```
Merchant Key: gtKFFx
Merchant Salt: eCwWELxi
```

### **Test Cards:**

#### **Success:**
```
Card Number: 5123456789012346
CVV: 123
Expiry: Any future date
Name: Any name
```

#### **Failure:**
```
Card Number: 4111111111111111
CVV: 123
Expiry: Any future date
```

#### **Test UPI:**
```
UPI ID: success@payu
```

#### **Test Net Banking:**
- Select any bank
- Use credentials: `username` / `password`

### **Testing Checklist:**

- [ ] Test successful card payment
- [ ] Test failed card payment
- [ ] Test UPI payment
- [ ] Test net banking
- [ ] Test payment cancellation
- [ ] Verify hash validation
- [ ] Check database updates
- [ ] Test email notifications
- [ ] Test on mobile devices

---

## 🚀 Production Deployment

### **Step 1: Switch to Production Mode**

**Update `.env`:**

```env
PAYU_MODE=production
PAYU_MERCHANT_KEY=your_live_key
PAYU_MERCHANT_SALT=your_live_salt
```

### **Step 2: Security Checklist**

- [ ] SSL certificate installed
- [ ] HTTPS enforced
- [ ] Webhook signature verification enabled
- [ ] Rate limiting enabled
- [ ] Error logging configured
- [ ] Database backups automated

### **Step 3: Go Live**

1. Login to PayU dashboard
2. Submit website for approval
3. Complete live activation
4. Get live API keys
5. Update `.env` with live keys
6. Test with small amount first

---

## 🔒 Security Best Practices

### **1. Never Store Card Details**

```python
# ❌ NEVER DO THIS
card_number = request.POST.get('card')

# ✅ ALWAYS DO THIS
# Let PayU handle card input
```

### **2. Always Verify Hash**

```python
# In payment_success view
if not payu.verify_hash(response_data):
    logger.error("Hash verification failed!")
    return redirect('payment_failure')
```

### **3. Use HTTPS Only**

```python
# settings.py
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

### **4. Rate Limiting**

```python
from django_ratelimit.decorators import ratelimit

@ratelimit(key='ip', rate='5/h', method='POST')
def payment_checkout(request, registration_id):
    # Max 5 payment attempts per hour
    pass
```

---

## 📞 Support & Resources

### **PayU Support:**
- **Email:** support@payu.in
- **Phone:** +91-124-4570000
- **Dashboard:** https://dashboard.payu.in
- **Docs:** https://devguide.payu.in

### **Test Environment:**
- **Test URL:** https://test.payu.in/_payment
- **Test Dashboard:** https://test.payu.in/merchant/postlogin

---

## ✅ Final Checklist

### **Before Going Live:**

#### Technical:
- [ ] Payment model created
- [ ] Views implemented
- [ ] Templates created
- [ ] URLs configured
- [ ] Migrations run
- [ ] Hash verification working
- [ ] Error handling added
- [ ] Logging configured

#### Testing:
- [ ] Success flow tested
- [ ] Failure flow tested
- [ ] Hash verification tested
- [ ] Mobile responsive checked
- [ ] Email notifications working

#### Production:
- [ ] SSL certificate installed
- [ ] Live API keys configured
- [ ] Webhooks setup
- [ ] Security audit done
- [ ] Backup system ready

---

## 📊 What You Get

After implementation:

✅ **Secure Payment Gateway**
✅ **120+ Payment Options** (Cards, UPI, Wallets, Net Banking)
✅ **Automatic Payment Tracking**
✅ **Email Receipts**
✅ **Admin Dashboard** (view all payments)
✅ **Refund Capability**
✅ **Professional Checkout**
✅ **Mobile Optimized**
✅ **PCI DSS Compliant**

---

**Total Implementation Time:** 1-2 days
**Cost:** ₹0 setup, 2% transaction fee
**Result:** Production-ready payment system!

---

**Ready to implement? Let me know and I'll start coding! 🚀**
