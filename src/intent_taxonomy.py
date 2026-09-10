"""
Final Intent Taxonomy for AmazonHelp Customer Support System (Phase 2A).
Defines 11 target intent categories derived empirically from AmazonHelp data.
"""

INTENT_DELIVERY_DELAY = "delivery_delay_tracking"
INTENT_DIGITAL_CONTENT = "digital_content_streaming"
INTENT_PRIME_BILLING = "prime_membership_billing"
INTENT_REFUND_PAYMENT = "refund_payment_issue"
INTENT_RETURN_EXCHANGE = "return_exchange_process"
INTENT_PROMO_GIFTCARD = "promotional_discount_giftcard"
INTENT_ORDER_CANCEL = "order_cancellation_modify"
INTENT_DAMAGED_ITEM = "damaged_defective_item"
INTENT_SELLER_DISPUTE = "seller_third_party_dispute"
INTENT_ACCOUNT_LOGIN = "account_access_login"
INTENT_ORDER_MISSING = "order_status_missing"
INTENT_GENERAL_SERVICE = "general_customer_service_inquiry"

ALL_INTENTS = [
    INTENT_DELIVERY_DELAY,
    INTENT_DIGITAL_CONTENT,
    INTENT_PRIME_BILLING,
    INTENT_REFUND_PAYMENT,
    INTENT_RETURN_EXCHANGE,
    INTENT_PROMO_GIFTCARD,
    INTENT_ORDER_CANCEL,
    INTENT_DAMAGED_ITEM,
    INTENT_SELLER_DISPUTE,
    INTENT_ACCOUNT_LOGIN,
    INTENT_ORDER_MISSING,
    INTENT_GENERAL_SERVICE,
]

INTENT_TAXONOMY_DETAILS = {
    INTENT_DELIVERY_DELAY: {
        "name": "Delivery Delay & Tracking",
        "description": "Inquiries regarding late packages, carrier tracking updates, missing shipments, or items marked delivered but not received.",
        "inclusion_criteria": ["Mentions shipment tracking, delivery delays, carrier status, or missing package after delivery notification."],
        "exclusion_criteria": ["Requests for refund/payment credit (classify under refund_payment_issue) or damaged goods."],
        "examples": [
            "My package says delivered today but I haven't received it.",
            "Where is my order? The tracking number hasn't updated in 3 days."
        ],
        "approx_frequency_pct": 19.29
    },
    INTENT_DIGITAL_CONTENT: {
        "name": "Digital Content & Streaming",
        "description": "Issues with Kindle ebooks, Prime Video app playback, FireTV devices, or Amazon Music streaming.",
        "inclusion_criteria": ["Mentions Kindle, Prime Video, Firestick, error codes during streaming, or app crashes."],
        "exclusion_criteria": ["Physical product deliveries or physical prime membership billing questions."],
        "examples": [
            "Prime Video app keeps showing error code 5004 on my smart TV.",
            "My Kindle book is not downloading to my paperwhite device."
        ],
        "approx_frequency_pct": 8.86
    },
    INTENT_PRIME_BILLING: {
        "name": "Prime Membership & Billing",
        "description": "Questions about Amazon Prime subscription auto-renewals, student discounts, or Prime membership benefits.",
        "inclusion_criteria": ["Mentions Prime membership fees, Prime auto-renew, student discount eligibility, or Prime perks."],
        "exclusion_criteria": ["General credit card double charges unrelated to Prime membership."],
        "examples": [
            "Why was I charged $139 for Prime auto-renewal when I cancelled it?",
            "How do I verify my student status for discounted Prime membership?"
        ],
        "approx_frequency_pct": 7.92
    },
    INTENT_REFUND_PAYMENT: {
        "name": "Refund & Payment Dispute",
        "description": "Inquiries regarding double charges, delayed refund credits, bank payment failures, or account charges.",
        "inclusion_criteria": ["Mentions refund processing time, unauthorized credit card charge, double payment, or bank transfer."],
        "exclusion_criteria": ["Routine product returns without payment disputes."],
        "examples": [
            "I returned my item 2 weeks ago and still haven't received my refund.",
            "My credit card was charged twice for order #112-3456789."
        ],
        "approx_frequency_pct": 7.64
    },
    INTENT_RETURN_EXCHANGE: {
        "name": "Return & Exchange Process",
        "description": "Requests for return labels, drop-off locations, return policy windows, or size/color item exchanges.",
        "inclusion_criteria": ["Mentions return label generation, return window, drop-off points (UPS/Kohl's), or item replacement."],
        "exclusion_criteria": ["Refund monetary disputes or damaged goods replacement."],
        "examples": [
            "How do I print a return label for a gift I received?",
            "I want to exchange this shirt for a size medium instead of large."
        ],
        "approx_frequency_pct": 3.81
    },
    INTENT_PROMO_GIFTCARD: {
        "name": "Promotional Discount & Gift Card",
        "description": "Problems redeeming promotional discount codes, gift card balances, or cashback offers.",
        "inclusion_criteria": ["Mentions gift card code claim error, promo code not applying at checkout, or promotional credit."],
        "exclusion_criteria": ["Standard Prime membership discount questions."],
        "examples": [
            "My $50 Amazon gift card code says invalid when I enter it.",
            "The SAVE20 promo code is not applying to my eligible cart items."
        ],
        "approx_frequency_pct": 2.78
    },
    INTENT_ORDER_CANCEL: {
        "name": "Order Cancellation & Address Modify",
        "description": "Requests to cancel an order prior to shipment or update the delivery shipping address.",
        "inclusion_criteria": ["Mentions order cancellation, cancelling a placed order, or changing shipping address before dispatch."],
        "exclusion_criteria": ["Cancelling a Prime subscription (classify under prime_membership_billing)."],
        "examples": [
            "Can I change the shipping address on my order before it ships out?",
            "I accidentally ordered two of these items, please cancel order #102."
        ],
        "approx_frequency_pct": 2.55
    },
    INTENT_DAMAGED_ITEM: {
        "name": "Damaged or Defective Item",
        "description": "Reports of products arriving broken, defective electronics, missing parts, or damaged packaging.",
        "inclusion_criteria": ["Mentions broken item upon arrival, defective unit, missing accessories, or damaged box."],
        "exclusion_criteria": ["Intact items that the customer simply dislikes or wants to return."],
        "examples": [
            "The glass bottle in my package arrived completely shattered.",
            "The headphones I bought stopped working in one ear after 2 days."
        ],
        "approx_frequency_pct": 1.46
    },
    INTENT_SELLER_DISPUTE: {
        "name": "Third-Party Seller Dispute",
        "description": "Complaints regarding third-party marketplace vendors, unauthorized sellers, or fake/counterfeit merchandise.",
        "inclusion_criteria": ["Mentions third-party vendor, marketplace seller not responding, or fake product claim."],
        "exclusion_criteria": ["Items sold directly by Amazon."],
        "examples": [
            "The third party seller shipped the wrong product and is ignoring my messages.",
            "I think the seller sent me a counterfeit watch instead of genuine."
        ],
        "approx_frequency_pct": 1.40
    },
    INTENT_ACCOUNT_LOGIN: {
        "name": "Account Access & Security",
        "description": "Issues logging in, locked accounts, 2FA/OTP code delivery failures, or compromised credentials.",
        "inclusion_criteria": ["Mentions locked Amazon account, OTP code missing, password reset link expired, or account hack."],
        "exclusion_criteria": ["General credit card payment failures."],
        "examples": [
            "My account has been locked due to suspicious activity and I can't log in.",
            "I am not receiving the 2FA SMS code to log in to my Amazon app."
        ],
        "approx_frequency_pct": 1.10
    },
    INTENT_ORDER_MISSING: {
        "name": "Missing Order or Account History",
        "description": "Inquiries regarding missing order confirmation, orders disappearing from account history, or unconfirmed order status.",
        "inclusion_criteria": ["Mentions order disappeared, order missing from account, order not showing up, or missing order confirmation."],
        "exclusion_criteria": ["Item delivered to wrong address (classify under delivery_delay_tracking)."],
        "examples": [
            "My order disappeared from my account after I paid.",
            "I don't see my recent order under Your Orders."
        ],
        "approx_frequency_pct": 1.50
    },
    INTENT_GENERAL_SERVICE: {
        "name": "General Customer Service Inquiry",
        "description": "Broad customer service questions, general inquiries, feedback, or praise/complaints without a single specific category.",
        "inclusion_criteria": ["General customer care inquiries not fitting the 10 specific intents above."],
        "exclusion_criteria": ["Specific delivery, billing, return, or digital content queries."],
        "examples": [
            "How do I reach a human customer support supervisor by phone?",
            "Your customer service representative was very helpful today, thank you."
        ],
        "approx_frequency_pct": 18.20
    }
}
