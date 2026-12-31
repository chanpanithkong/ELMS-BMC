"""Mermaid sources for architecture, sequence, workflow and state diagrams of ELMS (ERDs are generated in gen.py)."""
D = {}
D['context'] = ('System Context', '''flowchart LR
  subgraph Users["Academy users"]
    U1["Admins & Finance Officers"]
    U2["Assigned Instructors"]
    U3["Students (Mobile Web & Desktop)"]
    U4["Employers / Verifiers"]
  end
  ELMS["ICT BMC E-Learning Platform (ELMS)<br/>frontend-admin · frontend-web · backend"]
  U1 --> ELMS
  U2 --> ELMS
  U3 --> ELMS
  U4 -- "QR scan / verify link" --> ELMS
  ELMS <--> KHQR["Bakong KHQR / Banks"]
  ELMS <--> TG["Telegram Bot API & Mini App"]
  ELMS --> VID["HLS Adapter<br/>(MinIO+FFmpeg / Cloudflare / Bunny)"]
  ELMS --> MAIL["SMTP / Email Service"]
  ELMS -- "daily journal export" --> ACC["Accounting System<br/>(e.g. ICT BMC ERP)"]
''')

D['modules'] = ('Module Dependencies', '''flowchart TB
  IAM["M14 IAM & RBAC"] --> ADM["M15 Academy Settings"]
  ADM --> CAT["M02 Catalog & Categories"]
  CAT --> CUR["M03 Curriculum Builder"]
  VID["M04 Video Streaming"] --> CUR
  CUR --> QIZ["M05 Quizzes"]
  CAT --> ORD["M06 Orders & KHQR"]
  ORD --> ENR["M07 Enrollments"]
  CUR --> LRN["M08 Learning & Streaks"]
  QIZ --> LRN
  ENR --> LRN
  LRN --> CRT["M09 Certificates & QR"]
  CRT --> TGB["M10 Telegram Bot & Mini App"]
  ENR --> TGB
  INS["M11 Instructors & Payouts"] -.-> CAT
  INS -.-> ORD
  COM["M12 Engagement & Tickets"] -.-> ENR
  ORD --> RPT["M13 Reports"]
  ENR --> RPT
  LRN --> RPT
  CRT --> RPT
  RPT --> DSH["M01 Dashboard"]
  NTF["M16 Notifications & Files"] -.-> ORD
  NTF -.-> CRT
  NTF -.-> TGB
''')

D['three_tier'] = ('Three-Tier Architecture (4-Folder Monorepo)', '''flowchart TB
  subgraph T1["Presentation tier (Next.js App Router)"]
    ADM["frontend-admin/<br/>Admin & Instructor Console<br/>EN/KH · shadcn/ui · Recharts"]
    WEB["frontend-web/<br/>Student Portal & Telegram Mini App<br/>Mobile-first · HLS.js · Noto Sans Khmer"]
  end
  subgraph T2["Application tier (backend/)"]
    NG["Nginx Reverse Proxy & TLS"]
    API["FastAPI REST API (/api/v1)<br/>JWT · RBAC · Pydantic v2"]
    SVC["Domain Services<br/>payment · video · progress · certificate · telegram"]
    ARQ["ARQ Background Worker & Cron<br/>PDF certs · FFmpeg HLS · daily nudges"]
  end
  subgraph T3["Data & Storage tier"]
    PG[("PostgreSQL 16+")]
    RD[("Redis 7 (Cache, Rate Limit, ARQ Queue)")]
    S3[("MinIO / S3 (Videos, HLS, PDFs, Slips)")]
  end
  ADM --> NG
  WEB --> NG
  NG --> API
  API --> SVC
  SVC --> PG
  SVC --> RD
  SVC --> S3
  ARQ --> PG
  ARQ --> RD
  ARQ --> S3
''')

D['deploy'] = ('Docker Compose Deployment', '''flowchart LR
  subgraph Host["Docker Host (Single Server or Cloud VM)"]
    NG["nginx :80/:443"]
    FA["frontend-admin :3001"]
    FW["frontend-web :3000"]
    API["backend (FastAPI) :8000"]
    WK["arq-worker"]
    PG[("postgres :5432")]
    RD[("redis :6379")]
    MN[("minio :9000/:9001")]
  end
  Internet(("Users / Telegram / Bakong")) --> NG
  NG --> FA
  NG --> FW
  NG --> API
  API --> PG
  API --> RD
  API --> MN
  WK --> PG
  WK --> RD
  WK --> MN
  PG --> OFF[("Off-site Encrypted Backups")]
''')

D['auth'] = ('Authentication Sequence (Web, Admin & Telegram Mini App)', '''sequenceDiagram
  autonumber
  participant C as Client (Admin / Web / Mini App)
  participant A as FastAPI /api/v1/auth
  participant D as PostgreSQL
  alt Email & Password
    C->>A: POST /auth/login (email, password)
    A->>D: Check lockout, verify Argon2id hash
    opt Privileged role MFA enabled
      A-->>C: 200 mfa_required + challenge
      C->>A: POST /auth/mfa-verify (TOTP)
    end
  else Telegram Mini App
    C->>A: POST /auth/telegram-login (initData)
    A->>A: Verify HMAC-SHA256 & auth_date <= 300 s
    A->>D: Find or provision student user by telegram_user_id
  end
  A->>D: Insert user_sessions, hashed refresh_token, audit_logs
  A-->>C: Access JWT (15 min) + HttpOnly refresh cookie
  Note over C,A: Rotating refresh token reuse revokes the whole family
''')

D['posting'] = ('Bakong KHQR Atomic Unlock Transaction Sequence', '''sequenceDiagram
  autonumber
  participant S as Student (frontend-web)
  participant API as FastAPI Payment Router
  participant PS as payment_service.py
  participant DB as PostgreSQL
  participant TG as ARQ / telegram_service.py
  S->>API: POST /orders/checkout (course_id, coupon)
  API->>PS: create_order() — Decimal USD/KHR calculation
  PS->>DB: INSERT orders (pending) & khqr_transactions
  API-->>S: 201 order + EMVCo KHQR payload
  Note over S,API: Student pays via Bakong app or clicks Simulate Paid (sandbox)
  API->>PS: handle_khqr_webhook(khqr_ref, amount, signature)
  PS->>DB: BEGIN, SELECT orders FOR UPDATE
  PS->>PS: Verify signature, exact amount & currency
  PS->>DB: UPDATE orders SET status='paid', paid_at=now()
  PS->>DB: INSERT enrollments (source='khqr') & enrollment_events
  PS->>DB: UPDATE coupons.used_count & courses.enrolled_count
  PS->>DB: INSERT audit_logs (hash-chained) & notification outbox
  PS->>DB: COMMIT
  PS->>TG: Enqueue welcome_enrollment Telegram alert
  API-->>S: 200 OK (course unlocked immediately)
''')

D['e2e'] = ('End-to-End Student Learning & Certification Lifecycle', '''flowchart TB
  A["1 Discover published bilingual course"] --> B["2 Preview free lesson & apply coupon"]
  B --> C{"3 Free or Paid?"}
  C -- "Free" --> E["4 Instant free enrollment"]
  C -- "Paid (KHQR)" --> D["Bakong KHQR checkout & atomic unlock"]
  D --> E
  E --> F["5 Stream protected HLS lessons & save notes"]
  F --> G["6 Track progress_pct & Asia/Phnom_Penh streak"]
  G --> H{"7 Required quiz passed?"}
  H -- "No" --> F
  H -- "Yes & 100%" --> I["8 ARQ renders bilingual PDF + QR certificate"]
  I --> J["9 Telegram delivers certificate download link"]
  J --> K["10 Employer scans QR at /[locale]/verify/[code]"]
''')

D['khqr_wf'] = ('Bakong KHQR Checkout & Atomic Unlock Flow', '''flowchart TB
  A["Student selects paid course"] --> B["Backend computes USD/KHR + rounding"]
  B --> C["Create pending order + EMVCo KHQR payload"]
  C --> D["Student scans QR (or Sandbox Confirm)"]
  D --> E{"Webhook signature & amount valid?"}
  E -- "No" --> F["Mark webhook_status=mismatch, alert Finance"]
  E -- "Yes" --> G["BEGIN TX: lock order, mark paid, unlock enrollment"]
  G --> H["Increment counters + audit_logs + COMMIT"]
  H --> I["ARQ sends Telegram welcome alert"]
''')

D['hls_wf'] = ('Media Upload & Protected HLS Transcode Flow', '''flowchart TB
  A["Instructor uploads MP4 to MinIO"] --> B["Verify magic-byte MIME & size"]
  B --> C["Queue ARQ video_transcode_job"]
  C --> D["Adapter: FFmpeg / Cloudflare Stream / Bunny.net"]
  D --> E{"Transcode success?"}
  E -- "No" --> F["Status failed, allow admin retry"]
  E -- "Yes" --> G["Store .m3u8 manifest & ready_for_playback=TRUE"]
  G --> H["video_service.py issues 900 s signed playback URL"]
''')

D['hls_flow'] = ('Protected HLS Playback Authorization Sequence', '''sequenceDiagram
  autonumber
  participant P as HLS.js Player (frontend-web)
  participant A as FastAPI /videos
  participant VS as video_service.py
  participant DB as PostgreSQL
  participant S3 as MinIO / CDN
  P->>A: GET /videos/{lesson_id}/playback-url
  A->>VS: authorize_playback(user, lesson_id)
  VS->>DB: Load lesson & check enrollment OR is_free_preview
  alt Authorized
    VS->>VS: Sign short-lived HLS URL (TTL 900 s)
    VS->>DB: INSERT video_playback_tokens (hashed token, IP, expiry)
    VS-->>P: 200 signed .m3u8 URL + expires_at
    P->>S3: Stream adaptive 360p/720p/1080p segments
  else Not enrolled
    VS-->>P: 403 NOT_ENROLLED
  end
''')

D['cert_wf'] = ('ARQ Bilingual QR Certificate Generation Flow', '''flowchart TB
  A["progress_pct = 100% & quizzes passed"] --> B["Insert certificates (queued) + unique code"]
  B --> C["Enqueue ARQ job: certificate_pdf"]
  C --> D["Load template + frozen student/course snapshots"]
  D --> E["Generate QR -> /[locale]/verify/[code]"]
  E --> F["Render A4 PDF (Noto Sans Khmer embedded)"]
  F --> G["Upload PDF to MinIO, set status=issued"]
  G --> H["Send Telegram & email download link"]
''')

D['tg_wf'] = ('Telegram Mini App & /mycourses Sequence', '''sequenceDiagram
  autonumber
  participant U as Student (Telegram App)
  participant TB as Telegram Bot API
  participant API as FastAPI /telegram/webhook
  participant DB as PostgreSQL
  U->>TB: Sends /mycourses
  TB->>API: POST /telegram/webhook (X-Telegram-Bot-Api-Secret-Token)
  API->>API: Validate secret header
  API->>DB: INSERT telegram_webhook_events (update_id idempotency)
  API->>DB: Query active enrollments & progress_pct
  API-->>TB: Reply bilingual list + Mini App deep links
  TB-->>U: Displays courses with Learn Now buttons
''')

D['st_course'] = ('Course Status Transitions', '''stateDiagram-v2
  [*] --> draft
  draft --> published: publish (complete)
  published --> archived: archive
  published --> draft: unpublish
  archived --> draft: restore
''')

D['st_order'] = ('Order Status Transitions', '''stateDiagram-v2
  [*] --> pending
  pending --> paid: KHQR webhook / bank approve / free
  pending --> failed: expired / failed
  failed --> pending: retry payment
  paid --> refunded: refund processed
''')

D['st_certificate'] = ('Certificate Status Transitions', '''stateDiagram-v2
  [*] --> queued
  queued --> issued: ARQ PDF uploaded
  issued --> revoked: admin revoke with reason
''')
