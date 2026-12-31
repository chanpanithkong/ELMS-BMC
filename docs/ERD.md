# Entity Relationship Diagram — ICT BMC ELMS

Single-brand academy PostgreSQL 16+ schema with UUID primary keys, exact `NUMERIC(18,4)` / `NUMERIC(18,8)` / `NUMERIC(5,2)` types (no `FLOAT`/`DOUBLE`/`REAL`), UTC `TIMESTAMPTZ` timestamps, and `Asia/Phnom_Penh` calendar `DATE` fields.

## Core Domain ERD

```mermaid
erDiagram
  users ||--o{ courses : "instructor_id"
  categories ||--o{ courses : "category_id"
  courses ||--o{ modules : "course_id"
  modules ||--o{ lessons : "module_id"
  lessons ||--o| quizzes : "lesson_id"
  quizzes ||--o{ quiz_questions : "quiz_id"
  quizzes ||--o{ quiz_attempts : "quiz_id"
  users ||--o{ quiz_attempts : "user_id"
  users ||--o{ orders : "user_id"
  courses ||--o{ orders : "course_id"
  orders ||--o{ khqr_transactions : "order_id"
  orders ||--o{ bank_transfer_proofs : "order_id"
  orders ||--o{ refunds : "order_id"
  orders |o--o| enrollments : "order_id"
  users ||--o{ enrollments : "user_id"
  courses ||--o{ enrollments : "course_id"
  users ||--o{ lesson_progress : "user_id"
  lessons ||--o{ lesson_progress : "lesson_id"
  users ||--o{ certificates : "user_id"
  courses ||--o{ certificates : "course_id"
  certificates ||--o{ certificate_verifications : "certificate_id"
  users ||--o| telegram_links : "user_id"
```

## Core Brief Tables (12)

| Table | Purpose | Key Constraints |
|---|---|---|
| `users` | Admin, instructor & student identities, streak state | `UQ(email)`, `UQ(phone)`, `UQ(telegram_user_id)` |
| `categories` | Bilingual EN/KH course categories | `UQ(slug)`, `IDX(sort_order)` |
| `courses` | Bilingual catalog items, pricing, status | `UQ(slug)`, `price_usd >= 0`, `CHECK(status IN ('draft','published','archived'))` |
| `modules` | Ordered curriculum sections per course | `IDX(course_id, sort_order)` |
| `lessons` | Video, article, quiz, download lessons | `CHECK(type IN ('video','article','quiz','download'))` |
| `quizzes` | Assessment settings (1:1 with quiz lesson) | `UQ(lesson_id)`, `passing_score_pct BETWEEN 1 AND 100` |
| `quiz_questions` | Bilingual MCQ prompts, options & explanations | `IDX(quiz_id, sort_order)` |
| `quiz_attempts` | Server-graded student attempts | `UQ(user_id, quiz_id, attempt_no)` |
| `orders` | USD/KHR orders (`khqr`, `free`, `manual_bank`) | `UQ(doc_no)`, `UQ(khqr_ref)` |
| `enrollments` | Active/completed/revoked course access | `UQ(user_id, course_id)` |
| `lesson_progress` | Watch resume & completion state | `UQ(user_id, lesson_id)` |
| `certificates` | Async bilingual PDF certificates + QR code | `UQ(certificate_code)`, `UQ(user_id, course_id)` |

## Supporting SRS Tables

- **IAM & Audit:** `roles`, `permissions`, `role_permissions`, `user_roles`, `user_sessions`, `refresh_tokens`, `login_attempts`, `audit_logs` (SHA-256 hash-chained)
- **Administration & Jobs:** `academy_settings`, `currencies`, `exchange_rates`, `tax_codes`, `numbering_sequences`, `payment_methods`, `integration_configs`, `arq_jobs`, `import_jobs`, `backup_runs`
- **Catalog, Media & Engagement:** `course_tags`, `course_tag_links`, `course_prerequisites`, `course_reviews`, `lesson_resources`, `course_versions`, `media_assets`, `video_transcode_jobs`, `video_playback_tokens`, `video_watch_events`, `quiz_attempt_answers`
- **Payments & Learners:** `order_items`, `coupons`, `coupon_redemptions`, `student_profiles`, `enrollment_events`, `cohort_groups`, `cohort_members`, `study_streak_logs`, `lesson_notes`, `lesson_bookmarks`, `lesson_discussions`
- **Certificates & Telegram:** `certificate_templates`, `certificate_revocations`, `telegram_webhook_events`, `telegram_bot_commands`, `study_reminder_schedules`
- **Instructors, Support & Notifications:** `instructor_profiles`, `course_instructors`, `instructor_payouts`, `instructor_payout_items`, `announcements`, `announcement_reads`, `course_faqs`, `support_tickets`, `support_ticket_messages`, `report_runs`, `saved_report_filters`, `notifications`, `notification_templates`, `notification_deliveries`, `attachments`
