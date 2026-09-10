# AmazonHelp Customer Support Intent Taxonomy

**Brand**: `AmazonHelp`  
**Total Target Intents**: 11  

---

## Intent Taxonomy Overview

Below is the complete, data-grounded 11-intent taxonomy for the `AmazonHelp` customer support system:

| Intent Key | Name | Frequency (%) | Primary Inclusion Criteria |
| :--- | :--- | :--- | :--- |
| `delivery_delay_tracking` | Delivery Delay & Tracking | 19.29% | Package late, missing tracking update, item marked delivered but not received |
| `digital_content_streaming` | Digital Content & Streaming | 8.86% | Kindle ebooks, Prime Video error codes, Firestick connectivity, audio streaming |
| `prime_membership_billing` | Prime Membership & Billing | 7.92% | Prime subscription fee, student discount, auto-renewal cancellation |
| `refund_payment_issue` | Refund & Payment Dispute | 7.64% | Double charges, delayed refund credit, bank payment error, charge dispute |
| `return_exchange_process` | Return & Exchange Process | 3.81% | Return label generation, drop-off location, size/color exchange, return window |
| `promotional_discount_giftcard` | Promo & Gift Card | 2.78% | Gift card claim code invalid, promo code not applying at checkout, cashback |
| `order_cancellation_modify` | Order Cancel & Modify | 2.55% | Cancel order before shipment, update shipping address before dispatch |
| `damaged_defective_item` | Damaged or Defective Item | 1.46% | Product arrived broken, defective electronics, missing parts |
| `seller_third_party_dispute` | Third-Party Seller Dispute | 1.40% | Marketplace third-party vendor scam, unresponsive seller, counterfeit item |
| `account_access_login` | Account Access & Security | 1.10% | Account locked, 2FA/OTP code missing, password reset link invalid |
| `general_customer_service_inquiry` | General Service Inquiry | 18.20% | Broad feedback, representative contact request, general help |

---

## Detailed Intent Specifications

### 1. `delivery_delay_tracking`
- **Description**: Inquiries regarding late packages, carrier tracking updates, missing shipments, or items marked delivered but not received.
- **Inclusion Criteria**: Mentions shipment tracking, delivery delays, carrier status, or missing package after delivery notification.
- **Exclusion Criteria**: Requests for monetary refund/credit (classify under `refund_payment_issue`) or damaged goods.
- **Examples**:
  - *"My package says delivered today but I haven't received it."*
  - *"Where is my order? The tracking number hasn't updated in 3 days."*

### 2. `digital_content_streaming`
- **Description**: Issues with Kindle ebooks, Prime Video app playback, FireTV devices, or Amazon Music streaming.
- **Inclusion Criteria**: Mentions Kindle, Prime Video, Firestick, error codes during streaming, or app crashes.
- **Exclusion Criteria**: Physical product deliveries or physical prime membership billing questions.
- **Examples**:
  - *"Prime Video app keeps showing error code 5004 on my smart TV."*
  - *"My Kindle book is not downloading to my paperwhite device."*

### 3. `prime_membership_billing`
- **Description**: Questions about Amazon Prime subscription auto-renewals, student discounts, or Prime membership benefits.
- **Inclusion Criteria**: Mentions Prime membership fees, Prime auto-renew, student discount eligibility, or Prime perks.
- **Exclusion Criteria**: General credit card double charges unrelated to Prime membership.
- **Examples**:
  - *"Why was I charged $139 for Prime auto-renewal when I cancelled it?"*
  - *"How do I verify my student status for discounted Prime membership?"*

### 4. `refund_payment_issue`
- **Description**: Inquiries regarding double charges, delayed refund credits, bank payment failures, or account charges.
- **Inclusion Criteria**: Mentions refund processing time, unauthorized credit card charge, double payment, or bank transfer.
- **Exclusion Criteria**: Routine product returns without payment disputes.
- **Examples**:
  - *"I returned my item 2 weeks ago and still haven't received my refund."*
  - *"My credit card was charged twice for order #112-3456789."*

### 5. `return_exchange_process`
- **Description**: Requests for return labels, drop-off locations, return policy windows, or size/color item exchanges.
- **Inclusion Criteria**: Mentions return label generation, return window, drop-off points (UPS/Kohl's), or item replacement.
- **Exclusion Criteria**: Refund monetary disputes or damaged goods replacement.
- **Examples**:
  - *"How do I print a return label for a gift I received?"*
  - *"I want to exchange this shirt for a size medium instead of large."*

### 6. `promotional_discount_giftcard`
- **Description**: Problems redeeming promotional discount codes, gift card balances, or cashback offers.
- **Inclusion Criteria**: Mentions gift card code claim error, promo code not applying at checkout, or promotional credit.
- **Exclusion Criteria**: Standard Prime membership discount questions.
- **Examples**:
  - *"My $50 Amazon gift card code says invalid when I enter it."*
  - *"The SAVE20 promo code is not applying to my eligible cart items."*

### 7. `order_cancellation_modify`
- **Description**: Requests to cancel an order prior to shipment or update the delivery shipping address.
- **Inclusion Criteria**: Mentions order cancellation, cancelling a placed order, or changing shipping address before dispatch.
- **Exclusion Criteria**: Cancelling a Prime subscription (classify under `prime_membership_billing`).
- **Examples**:
  - *"Can I change the shipping address on my order before it ships out?"*
  - *"I accidentally ordered two of these items, please cancel order #102."*

### 8. `damaged_defective_item`
- **Description**: Reports of products arriving broken, defective electronics, missing parts, or damaged packaging.
- **Inclusion Criteria**: Mentions broken item upon arrival, defective unit, missing accessories, or damaged box.
- **Exclusion Criteria**: Intact items that the customer simply dislikes or wants to return.
- **Examples**:
  - *"The glass bottle in my package arrived completely shattered."*
  - *"The headphones I bought stopped working in one ear after 2 days."*

### 9. `seller_third_party_dispute`
- **Description**: Complaints regarding third-party marketplace vendors, unauthorized sellers, or fake/counterfeit merchandise.
- **Inclusion Criteria**: Mentions third-party vendor, marketplace seller not responding, or fake product claim.
- **Exclusion Criteria**: Items sold directly by Amazon.
- **Examples**:
  - *"The third party seller shipped the wrong product and is ignoring my messages."*
  - *"I think the seller sent me a counterfeit watch instead of genuine."*

### 10. `account_access_login`
- **Description**: Issues logging in, locked accounts, 2FA/OTP code delivery failures, or compromised credentials.
- **Inclusion Criteria**: Mentions locked Amazon account, OTP code missing, password reset link expired, or account hack.
- **Exclusion Criteria**: General credit card payment failures.
- **Examples**:
  - *"My account has been locked due to suspicious activity and I can't log in."*
  - *"I am not receiving the 2FA SMS code to log in to my Amazon app."*

### 11. `general_customer_service_inquiry`
- **Description**: Broad customer service questions, general inquiries, feedback, or praise/complaints without a single specific category.
- **Inclusion Criteria**: General customer care inquiries not fitting the 10 specific intents above.
- **Exclusion Criteria**: Specific delivery, billing, return, or digital content queries.
- **Examples**:
  - *"How do I reach a human customer support supervisor by phone?"*
  - *"Your customer service representative was very helpful today, thank you."*
