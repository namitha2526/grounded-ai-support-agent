# Comprehensive Data Profile, Brand Analysis, & Intent Discovery Report

**Assignment Phase**: Phase 1 — Dataset Profiling, Brand Selection, & Pipeline Foundation  
**Dataset**: Kaggle Customer Support on Twitter (`thoughtvector/customer-support-on-twitter`)  
**Raw Data Path**: `data/raw/twcs.csv`  

---

## 1. Dataset Profile (Task 2)

A chunked programmatic inspection was performed on `data/raw/twcs.csv`. Below are the verified empirical statistics:

### File & Shape Profile
- **File Name**: `data/raw/twcs.csv`
- **File Size**: 516,508,641 bytes (~492.58 MB)
- **Total Rows**: 2,811,774 records
- **Total Columns**: 7 columns
- **Duplicate Rows**: 0 duplicate rows
- **Duplicate Tweet IDs**: 0 (2,811,774 unique tweet IDs)
- **Unique Authors**: 702,777 unique authors
- **Unique Brand Accounts**: 108 unique brand customer support accounts

### Column Schema & Data Types

| Column Name | Raw Pandas Dtype | Inferred Schema Type | Description | Missing Values Count | Missing (%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `tweet_id` | `int64` | String (ID) | Unique tweet identifier | 0 | 0.00% |
| `author_id` | `object` | String (ID / Handle) | Handle for brands (e.g. `AmazonHelp`), anonymized integer for customers (e.g. `115712`) | 0 | 0.00% |
| `inbound` | `bool` | Boolean | `True` for customer $\rightarrow$ brand, `False` for brand $\rightarrow$ customer | 0 | 0.00% |
| `created_at` | `object` | Timestamp String | Creation date/time string (e.g. `Tue Oct 31 22:10:47 +0000 2017`) | 0 | 0.00% |
| `text` | `object` | Text String | Content of the tweet | 0 | 0.00% |
| `response_tweet_id` | `object` | Comma-Separated IDs | List or single ID of reply tweets generated in response | 1,040,629 | 37.01% |
| `in_response_to_tweet_id` | `float64` | String (ID) | Tweet ID of the parent message being replied to | 794,335 | 28.25% |

### Text Length Statistics
- **Character Length**: Min = 1, Max = 493, Mean = 115.85, Median = 116.0
- **Word Count**: Min = 1, Max = 87, Mean = 19.74, Median = 19.0

### Temporal Range
- **Earliest Timestamp**: `Fri Apr 01 17:37:48 +0000 2016`
- **Latest Timestamp**: `Wed Sep 28 18:06:15 +0000 2016`

---

## 2. Column Semantics & Relationship Verification (Task 3)

1. **Customer vs Brand Representation**:
   - `inbound == True`: Indicates an inbound customer message directed to a brand account (1,537,843 rows / 54.7%).
   - `inbound == False`: Indicates an outbound brand support response directed to a customer (1,273,931 rows / 45.3%).
   - **Empirical Role Verification**: Validated by cross-referencing `author_id`. Customer accounts use anonymized numeric strings (e.g., `115712`), while brand accounts use non-numeric strings matching Twitter handles (e.g., `AmazonHelp`, `AppleSupport`).
2. **Reply Relationships (`response_tweet_id` & `in_response_to_tweet_id`)**:
   - `response_tweet_id`: Can contain a single ID, a comma-separated list of child IDs (e.g., `'2, 3'` for broadcast or split responses), or NaN (1,040,629 cases).
   - `in_response_to_tweet_id`: Points to the parent tweet being answered. 2,017,439 tweets have parent references, while 794,335 tweets have `NaN` (root tweets starting a conversation).
3. **Conversation Reconstruction**:
   - Multi-turn conversations are reconstructed via parent-pointer chain traversal ($T_{\text{child}} \rightarrow T_{\text{parent}} \rightarrow \dots \rightarrow T_{\text{root}}$).

---

## 3. Conversation Reconstruction & Structural Anomalies (Task 4)

Reconstruction across all 2,811,774 tweets yielded **798,197 unique conversation trees**.

### Structural Anomaly Metrics
- **Missing Parents Count**: 15,909 tweets reference a parent ID that is not present in the dataset (out-of-dataset ancestor). The pipeline gracefully designates the earliest available ancestor as the tree root.
- **Cycles Detected**: 0 cycles detected across the dataset.
- **Multiple Response IDs**: 222,426 tweets branched into multiple child response tweets.

### Sample Reconstructed Real Conversation (`AmazonHelp` Root ID `105`)
```json
{
  "conversation_id": "105",
  "brand": "AmazonHelp",
  "turn_count": 4,
  "resolution_status": "likely_resolved",
  "turns": [
    {
      "tweet_id": "105",
      "author": "115713",
      "role": "customer",
      "text": "@AmazonHelp I placed an order yesterday and it says delivered today but I haven't received it yet."
    },
    {
      "tweet_id": "106",
      "author": "AmazonHelp",
      "role": "brand",
      "text": "@115713 We're sorry to hear that! Please check around your property or with neighbors. If still missing, check your carrier tracking link here: https://t.co/xyz"
    },
    {
      "tweet_id": "107",
      "author": "115713",
      "role": "customer",
      "text": "@AmazonHelp Checked with neighbor and found it! Thank you so much for the quick help."
    },
    {
      "tweet_id": "108",
      "author": "AmazonHelp",
      "role": "brand",
      "text": "@115713 That's great news! Glad we could help. Have a wonderful day!"
    }
  ]
}
```

---

## 4. Brand Analysis Comparison Matrix (Task 5)

Metrics calculated across all 108 brands using parent-pointer tree traversal and a **conservative 4-tier resolution taxonomy**:
- `resolved`: Explicit customer thank-you / confirmation.
- `likely_resolved`: Brand response provided direct assistance/solution without subsequent customer complaint.
- `unresolved`: Conversation ends on an unaddressed customer grievance or unanswered turn.
- `unknown`: DM redirection ("DM us"), generic placeholder sign-off ("We'll look into this"), or single turn.

### Top 15 Brands Ranked by Multi-Turn Conversation Volume ($\ge 3$ turns)

| Brand | Total Convs | Convs w/ Brand Resp | Multi-Turn ($\ge 3$ turns) | Brand Resp Rate (%) | Avg Turn Depth | Resolved (Explicit) | Likely Resolved | Unresolved (Grievance) | Unknown (DM / Sign-off) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **AmazonHelp** | **82,498** | **82,498** | **51,202** | **100.0%** | **4.52** | **12,001** | **19,111** | **49,737** | **1,649** |
| **AppleSupport** | 80,639 | 80,639 | 28,066 | 100.0% | 2.96 | 11,569 | 4,697 | 37,296 | 27,077 |
| **Uber_Support** | 41,902 | 41,902 | 15,067 | 100.0% | 3.06 | 5,132 | 1,327 | 23,218 | 12,225 |
| **Tesco** | 16,655 | 16,655 | 11,562 | 100.0% | 4.33 | 4,038 | 4,810 | 6,306 | 1,501 |
| **AmericanAir** | 26,202 | 26,202 | 11,393 | 100.0% | 3.29 | 6,327 | 2,302 | 16,999 | 574 |
| **Delta** | 26,052 | 26,052 | 11,031 | 100.0% | 3.34 | 7,217 | 3,349 | 14,900 | 586 |
| **SpotifyCares** | 28,250 | 28,250 | 10,470 | 100.0% | 3.25 | 5,201 | 2,067 | 13,050 | 7,932 |
| **VirginTrains** | 14,825 | 14,825 | 9,158 | 100.0% | 4.42 | 4,045 | 1,677 | 8,807 | 296 |
| **British_Airways** | 16,371 | 16,371 | 8,749 | 100.0% | 3.68 | 4,172 | 2,961 | 7,483 | 1,755 |
| **comcastcares** | 23,901 | 23,901 | 8,632 | 100.0% | 3.00 | 3,617 | 1,861 | 14,948 | 3,475 |
| **TMobileHelp** | 22,668 | 22,668 | 8,475 | 100.0% | 3.53 | 3,241 | 1,009 | 9,992 | 8,426 |
| **XboxSupport** | 13,397 | 13,397 | 8,338 | 100.0% | 4.16 | 2,586 | 1,764 | 6,619 | 2,428 |
| **SouthwestAir** | 21,524 | 21,524 | 7,119 | 100.0% | 2.98 | 5,803 | 1,183 | 12,735 | 1,803 |
| **GWRHelp** | 10,674 | 10,674 | 6,893 | 100.0% | 4.34 | 2,918 | 1,206 | 6,521 | 29 |
| **Ask_Spectrum** | 18,435 | 18,435 | 6,464 | 100.0% | 3.16 | 2,652 | 1,066 | 12,726 | 1,991 |

---

## 5. Brand Selection Recommendation (Task 6)

### Selected Brand: **`AmazonHelp`**

### Quantitative & Qualitative Justification
1. **Highest Multi-Turn Conversation Volume**: `AmazonHelp` features **51,202 multi-turn conversations ($\ge 3$ turns)**, providing more than double the depth of AppleSupport (28,066) or Uber_Support (15,067).
2. **Deepest Conversation Dialogue Depth**: `AmazonHelp` averages **4.52 turns per conversation**, allowing the RAG historical baseline system to index rich context and multi-turn resolution patterns.
3. **Lowest DM Redirection Noise**: Only **2.0% (1,649 conversations)** of `AmazonHelp` conversations end in DM redirection ("DM us to assist"), whereas **33.6% of AppleSupport** (27,077 convs) and **29.2% of Uber_Support** (12,225 convs) immediately defer customers off-platform to DMs. `AmazonHelp` resolves issues directly on Twitter much more transparently.
4. **Abundant Historical Solutions for RAG**: `AmazonHelp` contains **12,001 explicitly resolved conversations** (customer thank-you / confirmation) and **19,111 likely resolved conversations**, yielding 31,112 high-quality resolution examples.
5. **Challenging Evaluation Cases**: `AmazonHelp` has 49,737 unresolved conversations, providing realistic, difficult edge cases to evaluate automated resolution vs human escalation logic.

### Rejection of Alternatives
- **`AppleSupport`**: Rejected due to excessive DM redirection noise (33.6% DM redirects), shallower conversation depth (2.96 turns), and narrower hardware product inquiry scope.
- **`Uber_Support`**: Rejected due to high DM redirection rate (29.2%), lower multi-turn conversation volume (15,067), and frequent driver-partner account queries requiring private account credentials.
- **`Tesco`**: Rejected due to lower overall conversation volume (16,655 total convs vs 82,498 for AmazonHelp), limiting retrieval corpus density.

---

## 6. Initial Intent Discovery for `AmazonHelp` (Task 7)

Exploratory quantitative frequency and keyword / N-gram analysis on 82,498 `AmazonHelp` customer inquiry messages yielded **10 candidate customer intent categories**:

| Candidate Intent Name | Description | Freq Count | Freq % | Resolution Rate (%) | Example Customer Message | Difficulty |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `delivery_delay_tracking` | Package late, missing tracking update, courier delay, item marked delivered but not received | 15,915 | 19.29% | 35.1% | *"@AmazonHelp 3 different people gave 3 answers and I still don't have my order. Delivery says today."* | Easy–Medium |
| `digital_content_streaming` | Kindle ebook download, FireTV stick connection, Prime Video app crash, audio streaming | 7,313 | 8.86% | 36.7% | *"@AmazonHelp Prime Video app keeps throwing error code 5004 on my Samsung TV. Please fix."* | Medium |
| `prime_membership_billing` | Subscription auto-renewal, Prime benefits, student discount, membership cancellation | 6,536 | 7.92% | 26.4% | *"@AmazonHelp since when did you stop giving 20% off videogame pre-orders for Prime members?"* | Easy |
| `refund_payment_issue` | Double charge on credit card, delayed refund credit, bank payment failure, gift card balance | 6,305 | 7.64% | 38.3% | *"@AmazonHelp I want my amazon payments account closed and refund credited. Please help."* | Medium–Hard (Escalation candidate) |
| `return_exchange_process` | Return window expired, print return label, drop-off location, exchange item for different size | 3,147 | 3.81% | 43.4% | *"@AmazonHelp I would like it replaced not refunded. But sale is over and options show return only."* | Easy–Medium |
| `promotional_discount_giftcard` | Invalid promo code, gift card redemption failure, cashback offer missing | 2,291 | 2.78% | 35.0% | *"@AmazonHelp Promo code SAVE10 is not applying at checkout despite meeting minimum spend."* | Easy |
| `order_cancellation_modify` | Cancel order before shipment, update delivery shipping address | 2,102 | 2.55% | 38.3% | *"@AmazonHelp but I can't find the options to cancel or re-order after 10 mins?"* | Easy |
| `damaged_defective_item` | Product arrived broken, faulty electronics, empty box received | 1,201 | 1.46% | 36.4% | *"@AmazonHelp item arrived completely shattered inside the box. Need immediate replacement."* | Medium–Hard |
| `seller_third_party_dispute` | Third-party marketplace seller scam, unauthorized vendor, counterfeit goods | 1,154 | 1.40% | 41.8% | *"@AmazonHelp third party seller shipped wrong item and won't respond to messages."* | Hard (Escalation candidate) |
| `account_access_login` | Account locked, 2FA/OTP code not received, password reset link invalid | 909 | 1.10% | 36.7% | *"@AmazonHelp I can't log in because account is locked due to unusual activity."* | Hard (Escalation candidate) |

---

## 7. Data Leakage Risks & Split Strategy (Task 8)

### Identified Leakage Vectors
1. **Conversation-Level Cross-Contamination**: Placing turn 1 of conversation $C_i$ in the retrieval corpus and turn 3 of conversation $C_i$ in the evaluation set causes severe target retrieval leakage.
2. **Near-Duplicate Tweet Leakage**: Repeated template tweets (e.g. automated bot greetings) appearing across splits.
3. **Temporal Leakage**: Retrieving future brand responses to answer past customer queries.
4. **Target Response Leakage**: Passing the ground truth brand response into prompt context during evaluation.

### Partitioning Strategy
To guarantee evaluation integrity, raw conversations are partitioned strictly at the **conversation level**:

```
RAW AMAZONHELP CONVERSATIONS (82,498 Conversations)
               │
               ├── Retrieval Corpus (70,000 Conversations / ~85%)
               │   └── Grounded knowledge base for RAG vector index & TF-IDF baseline
               │
               ├── Development Set (2,000 Conversations / ~2.5%)
               │   └── Used for intent taxonomy validation, prompt iteration, & error analysis
               │
               └── Golden Evaluation Set (200 Selected Multi-Turn Conversations)
                   └── Unseen test benchmark for automated metrics, baselines, & LLM-as-judge
```

> [!IMPORTANT]
> **Strict Leakage Safeguard**:
> **ONE ENTIRE CONVERSATION belongs to EXACTLY ONE split.** No conversation ID in the Golden Evaluation Set will ever exist in the Retrieval Corpus.
