<![CDATA[# Architecture & Workflow Diagrams

All diagrams use Mermaid syntax with dark theme styling.

## How to Render

These diagrams can be rendered using:
- GitHub (automatically renders `.md` files with Mermaid blocks)
- [Mermaid Live Editor](https://mermaid.live)
- Sphinx with `sphinxcontrib-mermaid` extension
- VS Code with Mermaid extension

---

## 1. System Architecture

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'tertiaryColor': '#5c2d91', 'background': '#0d1117', 'mainBkg': '#161b22', 'nodeBorder': '#4a90d9', 'clusterBkg': '#161b22', 'clusterBorder': '#30363d', 'titleColor': '#ffffff', 'edgeLabelBackground': '#161b22', 'noteTextColor': '#ffffff', 'noteBkgColor': '#1e3a5f', 'noteBorderColor': '#4a90d9', 'actorTextColor': '#ffffff', 'actorBkg': '#1e3a5f', 'actorBorder': '#4a90d9', 'signalColor': '#ffffff', 'signalTextColor': '#ffffff'}}}%%

graph TB
    subgraph CLIENT["🌐 Client Layer"]
        direction LR
        WEB["🖥️ Web Browser<br/>(Example App)"]
        API_CLIENT["📱 API Client<br/>(Mobile/SPA)"]
        ADMIN_USER["👤 Admin User<br/>(Django Unfold)"]
    end

    subgraph DJANGO["⚙️ Django Application"]
        direction TB
        
        subgraph PRESENTATION["Presentation Layer"]
            TEMPLATES["📄 Templates<br/>(Tailwind CSS + Alpine.js)"]
            DRF["🔌 REST API<br/>(DRF ViewSets)"]
            UNFOLD["🎨 Django Unfold<br/>(Admin Dashboard)"]
        end

        subgraph BUSINESS["Business Logic Layer"]
            SERVICE["📋 SubscriptionService<br/>(Core Business Logic)"]
            WALLET_SVC["💰 WalletService<br/>(Balance Management)"]
            MIDDLEWARE["🛡️ AccessMiddleware<br/>(Path Protection)"]
        end

        subgraph DATA["Data Layer"]
            MODELS["🗄️ Django ORM<br/>(10 Models)"]
            SIGNALS["📡 Django Signals<br/>(20+ Events)"]
            SERIALIZERS["📦 Serializers<br/>(DRF)"]
        end
    end

    subgraph ASYNC["⏰ Async Processing"]
        CELERY_W["🔧 Celery Worker<br/>(Task Execution)"]
        CELERY_B["📅 Celery Beat<br/>(Periodic Scheduler)"]
        REDIS["🔴 Redis<br/>(Message Broker)"]
    end

    subgraph EXTERNAL["🌍 External Services"]
        MIDTRANS_CORE["💳 Midtrans Core API<br/>(/v2/charge)"]
        MIDTRANS_SUB["🔄 Midtrans Subscription<br/>(/v1/subscriptions)"]
        MIDTRANS_INV["📃 Midtrans Invoice<br/>(/v1/invoices)"]
        DB["🐘 PostgreSQL / SQLite<br/>(Database)"]
    end

    WEB --> TEMPLATES
    API_CLIENT --> DRF
    ADMIN_USER --> UNFOLD

    TEMPLATES --> SERVICE
    DRF --> SERVICE
    DRF --> SERIALIZERS
    UNFOLD --> MODELS

    SERVICE --> MODELS
    SERVICE --> SIGNALS
    SERVICE --> WALLET_SVC
    WALLET_SVC --> MODELS

    MIDDLEWARE --> SERVICE

    CELERY_B --> REDIS
    REDIS --> CELERY_W
    CELERY_W --> SERVICE

    SERVICE -->|"charge/refund"| MIDTRANS_CORE
    SERVICE -->|"create/manage"| MIDTRANS_SUB
    SERVICE -->|"create/void"| MIDTRANS_INV
    MIDTRANS_CORE -->|"webhook"| DRF

    MODELS --> DB

    style CLIENT fill:#1a1a2e,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style DJANGO fill:#0d1117,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style ASYNC fill:#1a1a2e,stroke:#e6a817,stroke-width:2px,color:#ffffff
    style EXTERNAL fill:#1a1a2e,stroke:#28a745,stroke-width:2px,color:#ffffff
    style PRESENTATION fill:#161b22,stroke:#4a90d9,stroke-width:1px,color:#ffffff
    style BUSINESS fill:#161b22,stroke:#e6a817,stroke-width:1px,color:#ffffff
    style DATA fill:#161b22,stroke:#28a745,stroke-width:1px,color:#ffffff
```

---

## 2. Subscription Lifecycle State Machine

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'tertiaryColor': '#5c2d91', 'background': '#0d1117', 'mainBkg': '#161b22', 'nodeBorder': '#4a90d9', 'clusterBkg': '#161b22', 'clusterBorder': '#30363d', 'titleColor': '#ffffff', 'edgeLabelBackground': '#161b22'}}}%%

stateDiagram-v2
    direction LR
    
    [*] --> PENDING: create_subscription()
    
    PENDING --> TRIALING: plan has trial_period_days > 0
    PENDING --> ACTIVE: payment success\n(activate_subscription)
    PENDING --> EXPIRED: payment expired/failed

    TRIALING --> ACTIVE: trial ends +\npayment success
    TRIALING --> EXPIRED: trial ends +\npayment failed

    ACTIVE --> PAST_DUE: renewal payment failed\n(mark_past_due)
    ACTIVE --> PAUSED: user pauses\n(pause_subscription)
    ACTIVE --> CANCELLED: user cancels immediate\n(cancel_subscription)
    ACTIVE --> CANCELLED: period ends +\ncancel_at_period_end

    PAST_DUE --> ACTIVE: retry payment success\n(renew_subscription)
    PAST_DUE --> EXPIRED: grace period over\n(expire_subscription)

    PAUSED --> ACTIVE: user resumes\n(resume_subscription)
    PAUSED --> CANCELLED: user cancels\n(cancel_subscription)

    CANCELLED --> [*]
    EXPIRED --> [*]

    note right of ACTIVE
        has_access = True
        Billing cycle active
    end note

    note right of PAST_DUE
        has_access = True (grace period)
        GRACE_PERIOD_DAYS = 3
    end note

    note right of PAUSED
        has_access = False
        No billing
    end note
```

---

## 3. Payment Flow (Bank Transfer)

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'tertiaryColor': '#5c2d91', 'background': '#0d1117', 'mainBkg': '#161b22','actorTextColor': '#ffffff', 'actorBkg': '#1e3a5f', 'actorBorder': '#4a90d9', 'signalColor': '#4a90d9', 'signalTextColor': '#ffffff', 'labelBoxBkgColor': '#161b22', 'labelBoxBorderColor': '#4a90d9', 'labelTextColor': '#ffffff', 'loopTextColor': '#ffffff', 'noteBkgColor': '#1e3a5f', 'noteBorderColor': '#4a90d9', 'noteTextColor': '#ffffff', 'activationBkgColor': '#2d5016', 'activationBorderColor': '#4a90d9', 'sequenceNumberColor': '#ffffff'}}}%%

sequenceDiagram
    autonumber
    participant U as 👤 User
    participant F as 🖥️ Frontend
    participant A as 🔌 API (DRF)
    participant S as 📋 Service Layer
    participant M as 💳 Midtrans API
    participant W as 🔔 Webhook

    U->>F: Select plan + Bank Transfer (BCA)
    F->>A: POST /subscriptions/<br/>{plan_id, payment_type: "bank_transfer"}
    A->>S: create_subscription()
    S->>S: Create Subscription (PENDING)
    S->>M: POST /v2/charge<br/>{bank_transfer: {bank: "bca"}}
    M-->>S: {va_number: "9898xxxx",<br/>order_id, status: "pending"}
    S->>S: Create Payment (PENDING)
    S->>S: Generate Invoice (DRAFT)
    S-->>A: Subscription + Payment Details
    A-->>F: {va_number, amount, expiry}
    F-->>U: Display VA Number

    Note over U,M: Customer transfers to VA number

    M->>W: POST /webhook/notification/<br/>{status: "settlement"}
    W->>S: process_notification()
    S->>S: Verify SHA-512 signature
    S->>S: Update Payment → SETTLEMENT
    S->>S: activate_subscription()
    S->>S: Update Invoice → PAID
    S->>S: Dispatch signals
    S-->>W: 200 OK

    Note over U,W: Subscription is now ACTIVE
```

---

## 4. Payment Flow (GoPay / QRIS / ShopeePay)

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'background': '#0d1117', 'mainBkg': '#161b22','actorTextColor': '#ffffff', 'actorBkg': '#1e3a5f', 'actorBorder': '#4a90d9', 'signalColor': '#4a90d9', 'signalTextColor': '#ffffff', 'noteBkgColor': '#1e3a5f', 'noteBorderColor': '#4a90d9', 'noteTextColor': '#ffffff', 'activationBkgColor': '#2d5016', 'activationBorderColor': '#4a90d9'}}}%%

sequenceDiagram
    autonumber
    participant U as 👤 User
    participant F as 🖥️ Frontend
    participant A as 🔌 API
    participant S as 📋 Service
    participant M as 💳 Midtrans
    participant E as 📱 E-Wallet App
    participant W as 🔔 Webhook

    U->>F: Select plan + GoPay/QRIS
    F->>A: POST /subscriptions/<br/>{plan_id, payment_type: "gopay"}
    A->>S: create_subscription()
    S->>M: POST /v2/charge<br/>{payment_type: "gopay"}
    M-->>S: {actions: [{name: "deeplink-redirect",<br/>url: "gojek://..."}]}
    S->>S: Create Payment + Extract deeplink
    S-->>A: Payment with deeplink/QR URL
    A-->>F: {deeplink_url, qr_url}
    F-->>U: Show QR Code / Open App

    U->>E: Open e-wallet app
    E->>M: Approve payment
    M-->>E: Payment confirmed

    M->>W: POST /webhook/notification/<br/>{status: "settlement"}
    W->>S: process_notification()
    S->>S: Verify signature + update status
    S-->>W: 200 OK

    U->>F: Check payment status
    F->>A: GET /payments/{id}/check-status/
    A->>M: GET /v2/{order_id}/status
    M-->>A: {transaction_status: "settlement"}
    A-->>F: {status: "settlement"}
    F-->>U: ✅ Payment Successful!
```

---

## 5. Recurring Billing Cycle

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'background': '#0d1117', 'mainBkg': '#161b22','actorTextColor': '#ffffff', 'actorBkg': '#1e3a5f', 'actorBorder': '#4a90d9', 'signalColor': '#4a90d9', 'signalTextColor': '#ffffff', 'noteBkgColor': '#1e3a5f', 'noteBorderColor': '#4a90d9', 'noteTextColor': '#ffffff', 'activationBkgColor': '#2d5016', 'activationBorderColor': '#4a90d9'}}}%%

sequenceDiagram
    autonumber
    participant CB as 📅 Celery Beat
    participant CW as 🔧 Celery Worker
    participant S as 📋 Service
    participant M as 💳 Midtrans
    participant W as 🔔 Webhook
    participant DB as 🗄️ Database

    Note over CB,DB: Every 1 hour: process_due_subscriptions

    CB->>CW: Trigger process_due_subscriptions
    CW->>DB: Query subscriptions<br/>WHERE next_billing_date <= now()
    DB-->>CW: [Subscription A, B, C...]

    loop For each due subscription
        CW->>S: create_charge_for_subscription()
        S->>M: POST /v2/charge
        M-->>S: {order_id, status: "pending"}
        S->>DB: Create Payment (PENDING)
        S->>DB: Create Invoice (ISSUED)
    end

    Note over M,W: Later: payment settles

    M->>W: Webhook: settlement
    W->>S: process_notification()
    S->>DB: Payment → SETTLEMENT
    S->>S: renew_subscription()
    S->>DB: billing_cycle_count++<br/>next_billing_date = next period
    S->>DB: Invoice → PAID

    Note over CB,DB: If payment fails after grace period

    CB->>CW: Trigger process_past_due_expiration
    CW->>DB: Query PAST_DUE subscriptions<br/>past grace period
    CW->>S: expire_subscription()
    S->>DB: Subscription → EXPIRED
```

---

## 6. Wallet & Top-Up Flow

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'background': '#0d1117', 'mainBkg': '#161b22','actorTextColor': '#ffffff', 'actorBkg': '#1e3a5f', 'actorBorder': '#4a90d9', 'signalColor': '#4a90d9', 'signalTextColor': '#ffffff', 'noteBkgColor': '#1e3a5f', 'noteBorderColor': '#4a90d9', 'noteTextColor': '#ffffff', 'activationBkgColor': '#2d5016', 'activationBorderColor': '#4a90d9'}}}%%

sequenceDiagram
    autonumber
    participant U as 👤 User
    participant A as 🔌 API
    participant WS as 💰 WalletService
    participant M as 💳 Midtrans
    participant W as 🔔 Webhook
    participant CB as 📅 Celery Beat

    rect rgb(30, 58, 95)
        Note over U,W: Phase 1: Top-Up Wallet
        U->>A: POST /topups/<br/>{amount: 500000, payment_type: "bank_transfer"}
        A->>WS: create_topup()
        WS->>M: POST /v2/charge
        M-->>WS: {va_number, status: "pending"}
        WS-->>A: TopUp details
        A-->>U: Display VA number

        Note over U,M: User pays VA
        M->>W: Webhook: settlement
        W->>WS: Process topup notification
        WS->>WS: credit_wallet(+500,000)
        WS->>WS: TopUp → SUCCESS
    end

    rect rgb(45, 80, 22)
        Note over U,CB: Phase 2: Wallet Subscription Billing
        U->>A: POST /subscriptions/<br/>{plan_id, payment_type: "wallet"}
        A->>WS: Verify wallet balance
        WS->>WS: debit_wallet(-299,000)
        WS-->>A: Payment created (SETTLEMENT)
        A-->>U: Subscription ACTIVE

        Note over CB,WS: Next billing cycle (Celery)
        CB->>WS: process_wallet_billing()
        WS->>WS: Check balance >= plan.price
        alt Sufficient balance
            WS->>WS: debit_wallet(-299,000)
            WS->>WS: renew_subscription()
        else Insufficient balance
            WS->>WS: mark_past_due()
        end
    end
```

---

## 7. Webhook Notification Processing

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'secondaryColor': '#2d5016', 'background': '#0d1117', 'mainBkg': '#161b22', 'nodeBorder': '#4a90d9'}}}%%

flowchart TB
    START(("🔔 Midtrans<br/>Webhook POST")) --> VALIDATE["📋 Validate Payload<br/>(WebhookNotificationSerializer)"]
    
    VALIDATE -->|Invalid| REJECT["❌ Return 400<br/>Bad Request"]
    VALIDATE -->|Valid| LOG["📝 Create WebhookLog<br/>(status: RECEIVED)"]
    
    LOG --> VERIFY{"🔐 Verify Signature<br/>SHA512(order_id +<br/>status_code +<br/>gross_amount +<br/>server_key)"}
    
    VERIFY -->|Invalid| INVALID["⚠️ WebhookLog → INVALID<br/>Return 200"]
    VERIFY -->|Valid| FIND["🔍 Find Payment<br/>by order_id"]
    
    FIND -->|Not Found| NOTFOUND["⚠️ WebhookLog → FAILED<br/>Return 200"]
    FIND -->|Found| CHECK{"📊 Check<br/>transaction_status"}
    
    CHECK -->|settlement/capture| SUCCESS["✅ Payment → SETTLEMENT"]
    CHECK -->|pending| PENDING["⏳ Payment → PENDING"]
    CHECK -->|deny/cancel/expire| FAILED["❌ Payment → DENY/CANCEL/EXPIRE"]
    CHECK -->|refund| REFUND["💸 Payment → REFUND"]
    
    SUCCESS --> ACTIVATE{"🔄 Subscription<br/>Status?"}
    ACTIVATE -->|PENDING| ACT_NEW["🟢 activate_subscription()<br/>→ ACTIVE"]
    ACTIVATE -->|PAST_DUE| ACT_RENEW["🔄 renew_subscription()<br/>→ ACTIVE"]
    ACTIVATE -->|ACTIVE| ACT_SKIP["📌 Already active<br/>(skip)"]
    
    ACT_NEW --> INVOICE["📃 Mark Invoice PAID"]
    ACT_RENEW --> INVOICE
    ACT_SKIP --> INVOICE
    
    INVOICE --> DISPATCH["📡 Dispatch Signals<br/>payment_success<br/>subscription_activated"]
    
    FAILED --> PASTDUE["⚠️ mark_past_due()<br/>Dispatch payment_failed"]
    
    DISPATCH --> DONE["✅ WebhookLog → PROCESSED<br/>Return 200"]
    PASTDUE --> DONE
    PENDING --> DONE
    REFUND --> DONE

    style START fill:#4a90d9,stroke:#ffffff,stroke-width:2px,color:#ffffff
    style REJECT fill:#d73a49,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style INVALID fill:#e6a817,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style NOTFOUND fill:#e6a817,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style SUCCESS fill:#28a745,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style PENDING fill:#e6a817,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style FAILED fill:#d73a49,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style REFUND fill:#6f42c1,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style ACT_NEW fill:#28a745,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style ACT_RENEW fill:#28a745,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style DONE fill:#1e3a5f,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style VERIFY fill:#5c2d91,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style CHECK fill:#5c2d91,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style ACTIVATE fill:#5c2d91,stroke:#ffffff,stroke-width:1px,color:#ffffff
```

---

## 8. Database Entity Relationship Diagram

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'background': '#0d1117', 'mainBkg': '#161b22'}}}%%

erDiagram
    User ||--o{ Subscription : has
    User ||--o{ Payment : makes
    User ||--o{ Invoice : receives
    User ||--|| Wallet : owns
    User ||--o{ TopUp : requests
    User ||--o{ NotificationLog : receives

    Plan ||--o{ Subscription : offers

    Subscription ||--o{ Payment : generates
    Subscription ||--o{ Invoice : generates
    Subscription ||--o{ NotificationLog : triggers

    Payment ||--o| Invoice : linked_to
    Payment ||--o{ NotificationLog : triggers

    Wallet ||--o{ WalletTransaction : records
    Wallet ||--o{ TopUp : funded_by

    Invoice ||--o{ InvoiceItem : contains

    Plan {
        uuid id PK
        string name
        string slug UK
        text description
        decimal price
        string currency
        int interval
        string interval_unit
        int trial_period_days
        int max_cycles
        string status
        json features
        int sort_order
    }

    Subscription {
        uuid id PK
        uuid user_id FK
        uuid plan_id FK
        string status
        string payment_type
        string midtrans_subscription_id
        string midtrans_token
        datetime current_period_start
        datetime current_period_end
        datetime trial_end
        int billing_cycle_count
        datetime next_billing_date
        bool cancel_at_period_end
        string customer_email
    }

    Payment {
        uuid id PK
        uuid subscription_id FK
        uuid user_id FK
        string order_id UK
        string midtrans_transaction_id
        string payment_type
        string status
        string fraud_status
        decimal gross_amount
        json payment_details
        datetime transaction_time
        datetime settlement_time
        bool is_retry
        int retry_count
    }

    Invoice {
        uuid id PK
        string invoice_number UK
        uuid subscription_id FK
        uuid payment_id FK
        uuid user_id FK
        string status
        decimal subtotal
        decimal tax_amount
        decimal discount_amount
        decimal total_amount
        date issue_date
        date due_date
        date paid_date
    }

    InvoiceItem {
        uuid id PK
        uuid invoice_id FK
        string description
        int quantity
        decimal unit_price
        decimal total_price
    }

    Wallet {
        uuid id PK
        uuid user_id FK
        decimal balance
        string currency
        bool is_active
    }

    WalletTransaction {
        uuid id PK
        uuid wallet_id FK
        string transaction_type
        decimal amount
        decimal balance_before
        decimal balance_after
        string reference_type
        string reference_id
        string description
    }

    TopUp {
        uuid id PK
        uuid wallet_id FK
        uuid user_id FK
        decimal amount
        string payment_type
        string status
        string order_id UK
        string midtrans_transaction_id
        json payment_details
    }

    WebhookLog {
        uuid id PK
        string order_id
        string midtrans_transaction_id
        string transaction_status
        string payment_type
        string status
        json raw_payload
        string ip_address
    }

    NotificationLog {
        uuid id PK
        uuid user_id FK
        uuid subscription_id FK
        uuid payment_id FK
        string notification_type
        string channel
        string status
        string subject
        text body
        string recipient
    }
```

---

## 9. Celery Task Scheduling

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'background': '#0d1117', 'mainBkg': '#161b22', 'nodeBorder': '#4a90d9'}}}%%

flowchart LR
    subgraph BEAT["📅 Celery Beat Scheduler"]
        direction TB
        H1["⏰ Every 1 Hour"]
        H4["⏰ Every 4 Hours"]
        H6["⏰ Every 6 Hours"]
        H12["⏰ Every 12 Hours"]
        D1["⏰ Daily 01:00"]
        D9["⏰ Daily 09:00"]
        M5["⏰ Every 5 Min"]
    end

    subgraph TASKS["🔧 Celery Worker Tasks"]
        direction TB
        T1["process_due_subscriptions<br/>Charge due subscriptions"]
        T1W["process_wallet_billing<br/>Deduct wallet balances"]
        T2["retry_failed_payments<br/>Retry failed charges"]
        T3["sync_midtrans_subscriptions<br/>Sync native sub status"]
        T3E["process_expired_subscriptions<br/>Cancel end-of-period subs"]
        T4["process_past_due_expiration<br/>Expire past grace period"]
        T5["mark_overdue_invoices<br/>Mark unpaid invoices"]
        T6["send_expiry_reminders<br/>Send reminder notifications"]
        T7["send_pending_email_notifications<br/>Process email queue"]
    end

    subgraph TARGETS["🎯 Actions"]
        direction TB
        A1["💳 Create Midtrans Charge"]
        A2["💰 Debit Wallet Balance"]
        A3["🔄 Retry via Midtrans API"]
        A4["📡 Fetch Midtrans Status"]
        A5["❌ Mark as CANCELLED"]
        A6["⏰ Mark as EXPIRED"]
        A7["📋 Invoice → OVERDUE"]
        A8["🔔 Create NotificationLog"]
        A9["📧 Send via send_mail()"]
    end

    H1 --> T1
    H1 --> T1W
    H4 --> T2
    H6 --> T3
    H6 --> T3E
    H12 --> T4
    D1 --> T5
    D9 --> T6
    M5 --> T7

    T1 --> A1
    T1W --> A2
    T2 --> A3
    T3 --> A4
    T3E --> A5
    T4 --> A6
    T5 --> A7
    T6 --> A8
    T7 --> A9

    style BEAT fill:#1a1a2e,stroke:#e6a817,stroke-width:2px,color:#ffffff
    style TASKS fill:#1a1a2e,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style TARGETS fill:#1a1a2e,stroke:#28a745,stroke-width:2px,color:#ffffff
```

---

## 10. API Request Flow

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'background': '#0d1117', 'mainBkg': '#161b22', 'nodeBorder': '#4a90d9'}}}%%

flowchart LR
    subgraph REQUEST["📨 Incoming Request"]
        REQ["HTTP Request"]
    end

    subgraph MW["🛡️ Middleware Stack"]
        AUTH["SessionAuth /<br/>BasicAuth"]
        ACCESS["SubscriptionAccess<br/>Middleware"]
    end

    subgraph API["🔌 DRF Layer"]
        ROUTER["DefaultRouter<br/>(URL Dispatch)"]
        VS["ViewSet<br/>(Action Handler)"]
        SER["Serializer<br/>(Validation)"]
        PERM["Permission<br/>Check"]
    end

    subgraph BIZ["📋 Business Layer"]
        SVC["SubscriptionService<br/>/ WalletService"]
        CLIENT["MidtransClient"]
    end

    subgraph RESP["📤 Response"]
        JSON["JSON Response<br/>(Serialized Data)"]
    end

    REQ --> AUTH
    AUTH --> ACCESS
    ACCESS --> ROUTER
    ROUTER --> VS
    VS --> PERM
    PERM --> SER
    SER --> SVC
    SVC --> CLIENT
    CLIENT --> SVC
    SVC --> SER
    SER --> JSON

    style REQUEST fill:#1a1a2e,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style MW fill:#1a1a2e,stroke:#e6a817,stroke-width:2px,color:#ffffff
    style API fill:#1a1a2e,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style BIZ fill:#1a1a2e,stroke:#28a745,stroke-width:2px,color:#ffffff
    style RESP fill:#1a1a2e,stroke:#6f42c1,stroke-width:2px,color:#ffffff
```

---

## 11. Example App Page Flow

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'primaryColor': '#1e3a5f', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4a90d9', 'lineColor': '#4a90d9', 'background': '#0d1117', 'mainBkg': '#161b22', 'nodeBorder': '#4a90d9'}}}%%

flowchart TB
    LANDING["🏠 Landing Page<br/>/example/"]
    LOGIN["🔐 Login<br/>/example/login/"]
    REGISTER["📝 Register<br/>/example/register/"]
    DASH["📊 Dashboard<br/>/example/dashboard/"]
    
    SUBSCRIBE["💳 Subscribe<br/>/example/subscribe/{slug}/"]
    PAY_DETAIL["💰 Payment Detail<br/>/example/payment/{id}/"]
    SUB_DETAIL["📋 Subscription Detail<br/>/example/subscription/{id}/"]
    
    CHANGE["🔄 Change Plan<br/>/example/subscription/{id}/change-plan/"]
    
    PAYMENTS["📜 Payment History<br/>/example/payments/"]
    INVOICES["📃 Invoice List<br/>/example/invoices/"]
    INV_DETAIL["📃 Invoice Detail<br/>/example/invoice/{id}/"]
    NOTIFS["🔔 Notifications<br/>/example/notifications/"]
    
    WALLET["💰 Wallet<br/>/example/wallet/"]
    TOPUP["➕ Top Up<br/>/example/wallet/topup/"]
    TOPUP_DETAIL["💳 Top-Up Payment<br/>/example/wallet/topup/{id}/"]
    
    WEBHOOK_SIM["🧪 Webhook Simulator<br/>/example/webhook-simulator/<br/>(Staff Only)"]
    API_INFO["📖 API Info<br/>/example/api-info/"]

    LANDING -->|"Sign Up"| REGISTER
    LANDING -->|"Login"| LOGIN
    LANDING -->|"View Plans"| SUBSCRIBE

    LOGIN --> DASH
    REGISTER --> DASH

    DASH -->|"Subscribe"| SUBSCRIBE
    DASH -->|"View Sub"| SUB_DETAIL
    DASH -->|"Payments"| PAYMENTS
    DASH -->|"Invoices"| INVOICES
    DASH -->|"Wallet"| WALLET
    DASH -->|"Notifications"| NOTIFS

    SUBSCRIBE -->|"Process Payment"| PAY_DETAIL
    PAY_DETAIL -->|"Success"| SUB_DETAIL

    SUB_DETAIL -->|"Change Plan"| CHANGE
    CHANGE --> SUB_DETAIL

    PAYMENTS --> PAY_DETAIL
    INVOICES --> INV_DETAIL

    WALLET --> TOPUP
    TOPUP --> TOPUP_DETAIL

    style LANDING fill:#1e3a5f,stroke:#4a90d9,stroke-width:2px,color:#ffffff
    style DASH fill:#28a745,stroke:#ffffff,stroke-width:2px,color:#ffffff
    style SUBSCRIBE fill:#e6a817,stroke:#ffffff,stroke-width:2px,color:#ffffff
    style PAY_DETAIL fill:#e6a817,stroke:#ffffff,stroke-width:1px,color:#ffffff
    style WALLET fill:#6f42c1,stroke:#ffffff,stroke-width:2px,color:#ffffff
    style WEBHOOK_SIM fill:#d73a49,stroke:#ffffff,stroke-width:2px,color:#ffffff
```
]]>