# Software Requirements Specification (SRS)
## AccrediFlow — Feedback & Indirect Attainment Management System
**Version:** 1.0 | **Date:** 2026-06-02 | **Standard:** IEEE 830

---

## 1. Introduction

### 1.1 Purpose
This SRS defines the complete software requirements for AccrediFlow. It serves as the authoritative reference for design, development, testing, and validation.

### 1.2 System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        AccrediFlow Platform                      │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────┐   │
│  │  React SPA   │  │  FastAPI     │  │  Worker Services    │   │
│  │  (Material   │◄─┤  Backend     ├─►│  (Celery + Redis)   │   │
│  │   UI v5)     │  │  (Python 3.11│  │  - Email Sender     │   │
│  └──────────────┘  │   + JWT)     │  │  - Report Generator │   │
│                    └──────┬───────┘  │  - Reminder Cron    │   │
│                           │          └─────────────────────┘   │
│                    ┌──────▼───────┐                             │
│                    │  MongoDB 6.0 │                             │
│                    │  (Primary DB)│                             │
│                    └──────────────┘                             │
└─────────────────────────────────────────────────────────────────┘
```

### 1.3 Technology Stack

| Layer | Technology | Version |
|---|---|---|
| Frontend Framework | React | 18.x |
| UI Component Library | Material UI (MUI) | 5.x |
| State Management | Redux Toolkit + RTK Query | 2.x |
| Charts | Recharts + ApexCharts | Latest |
| Backend Framework | FastAPI | 0.111+ |
| Language | Python | 3.11+ |
| Database | MongoDB | 6.0+ |
| ODM | Motor (async) + Beanie | Latest |
| Task Queue | Celery | 5.x |
| Message Broker | Redis | 7.x |
| Authentication | JWT (python-jose) | Latest |
| Email | FastAPI-Mail (SMTP) | Latest |
| PDF Generation | WeasyPrint | Latest |
| Excel | openpyxl | Latest |
| AI Insights | OpenAI API / Google Gemini | Latest |
| Containerization | Docker + Docker Compose | Latest |
| Reverse Proxy | Nginx | 1.25+ |
| Process Manager | Gunicorn + Uvicorn | Latest |

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
Internet
    │
    ▼
┌───────────┐
│   Nginx   │  (SSL Termination, Static Files, Rate Limiting)
│  :443/:80 │
└─────┬─────┘
      │
   ┌──┴──────────────┐
   │                 │
   ▼                 ▼
┌──────────┐   ┌───────────┐
│ React SPA│   │ FastAPI   │  (Gunicorn + 4 Uvicorn workers)
│ (Static) │   │ :8000     │
└──────────┘   └─────┬─────┘
                     │
          ┌──────────┼──────────┐
          │          │          │
          ▼          ▼          ▼
    ┌──────────┐ ┌───────┐ ┌────────┐
    │ MongoDB  │ │ Redis │ │Celery  │
    │ :27017   │ │ :6379 │ │Workers │
    └──────────┘ └───────┘ └────────┘
```

### 2.2 Module Architecture

```
backend/
├── app/
│   ├── core/           # Config, security, database
│   ├── models/         # MongoDB document models (Beanie)
│   ├── schemas/        # Pydantic request/response schemas
│   ├── routers/        # FastAPI route handlers (16 modules)
│   ├── services/       # Business logic layer
│   ├── workers/        # Celery tasks
│   ├── integrations/   # External module connectors
│   ├── analytics/      # Attainment calculation engine
│   └── reports/        # PDF/Excel generators
```

---

## 3. Detailed Functional Specifications

### 3.1 Authentication & Authorization

#### 3.1.1 User Authentication Flow
```
POST /api/v1/auth/login
  → Validate credentials
  → Generate access_token (15 min TTL)
  → Generate refresh_token (7 day TTL, stored in Redis)
  → Return tokens

POST /api/v1/auth/refresh
  → Validate refresh_token from Redis
  → Issue new access_token

POST /api/v1/auth/logout
  → Invalidate refresh_token in Redis
```

#### 3.1.2 Role Hierarchy
```
SUPER_ADMIN
  └── INSTITUTION_ADMIN
        ├── IQAC_COORDINATOR
        │     └── HOD
        │           └── FACULTY
        └── STUDENT
              ├── ALUMNI
              └── EXTERNAL (Recruiter, Parent)
```

#### 3.1.3 Token-Based Respondent Access
- Public feedback links: `/feedback/{token}`
- Token structure: UUID v4 (not JWT, non-guessable)
- Token stored in MongoDB with: respondent_id, feedback_id, status, expiry
- One-time use enforced at token validation middleware

### 3.2 Feedback Template Engine

#### 3.2.1 Template Structure
```json
{
  "template_id": "uuid",
  "name": "CO Feedback Template - Engineering",
  "feedback_type": "co_feedback",
  "sections": [
    {
      "section_id": "uuid",
      "title": "Course Outcome Rating",
      "description": "Rate each CO on a scale of 1-5",
      "questions": [
        {
          "question_id": "uuid",
          "type": "rating_scale",
          "text": "{{co_code}}: {{co_description}}",
          "scale": { "min": 1, "max": 5, "labels": ["Poor","Below Avg","Average","Good","Excellent"] },
          "is_co_mapped": true,
          "co_reference": "dynamic",
          "required": true
        }
      ]
    }
  ],
  "settings": {
    "allow_anonymous": false,
    "show_progress": true,
    "one_time_submission": true,
    "token_expiry_days": 30
  }
}
```

#### 3.2.2 Question Types

| Type | DB Value | Description |
|---|---|---|
| Rating Scale | `rating_scale` | Numeric 1-3, 1-5, or 1-10 |
| Likert | `likert` | Strongly Agree to Strongly Disagree |
| MCQ Single | `mcq_single` | Single choice from options |
| MCQ Multiple | `mcq_multiple` | Multiple choice |
| Text Short | `text_short` | Short text input (< 200 chars) |
| Text Long | `text_long` | Long text/paragraph |
| Yes/No | `yes_no` | Boolean question |
| Matrix Rating | `matrix_rating` | Multiple rows × rating columns |
| Dropdown | `dropdown` | Select from list |
| Date | `date` | Date picker |
| File Upload | `file_upload` | Document attachment |

### 3.3 CO Feedback Module

#### 3.3.1 Data Flow
```
Faculty creates CO Feedback Campaign
    │
    ▼
System fetches COs from Academic Module API
    │
    ▼
System generates form with CO-mapped questions
    │
    ▼
System identifies enrolled students (Student Module)
    │
    ▼
System generates unique token per student
    │
    ▼
System sends email with feedback link
    │
    ▼
Student clicks link → token validated → form rendered
    │
    ▼
Student submits form
    │
    ▼
System stores response → marks token as used
    │
    ▼
Analytics engine recalculates CO attainment
    │
    ▼
Dashboard updates in real-time
```

#### 3.3.2 CO Attainment Calculation
```
CO_Attainment_i = (Average_Rating_i / Max_Scale) × 100

Where:
  Average_Rating_i = Sum of all ratings for CO_i / Count of responses
  Max_Scale = Maximum value of rating scale (5 or 10)

Target: Institution-configurable (default 60%)
Attainment Level:
  ≥ Target → Attained
  < Target → Not Attained → Triggers improvement action
```

### 3.4 PO/PSO Feedback Module

#### 3.4.1 Indirect PO Attainment
```
Indirect_PO_Attainment = 
  (Σ (CO_Attainment_i × CO_PO_Weight_i)) / Σ CO_PO_Weight_i

Final_PO_Attainment = 
  (Direct_Attainment × 0.8) + (Indirect_Attainment × 0.2)
  [Weights configurable per institution]
```

### 3.5 Email Distribution System

#### 3.5.1 Email Campaign Flow
```
Campaign Created
    │
    ▼
Celery Task: generate_tokens_and_send
    │
    ├── For each respondent:
    │   ├── Generate unique UUID token
    │   ├── Store token in MongoDB
    │   ├── Render email template with token link
    │   └── Send via SMTP
    │
    ▼
Celery Beat: reminder_scheduler (runs daily)
    │
    ├── Find campaigns with open status
    ├── Find respondents who haven't submitted
    ├── Check if reminder_days threshold met
    └── Send reminder emails
```

#### 3.5.2 Email Templates
- Initial invitation email
- Reminder email (Day 3, Day 7, Day 14)
- Thank you / confirmation email
- Campaign closed notification

### 3.6 Custom Feedback Builder

#### 3.6.1 Builder Operations
```
POST /api/v1/custom-builder/forms          # Create new form
GET  /api/v1/custom-builder/forms          # List forms
PUT  /api/v1/custom-builder/forms/{id}     # Update form
POST /api/v1/custom-builder/forms/{id}/publish  # Publish form
POST /api/v1/custom-builder/forms/{id}/preview  # Get preview
POST /api/v1/custom-builder/templates/save # Save as template
```

### 3.7 Analytics Engine

#### 3.7.1 Real-time Metrics (via MongoDB Aggregation Pipeline)
- Response rate per campaign
- Average rating per question
- CO attainment per subject/batch/semester
- PO attainment per program/batch
- Trend over academic years
- Department comparison

#### 3.7.2 AI Insights Generation
```python
# Prompt template for AI analysis
prompt = f"""
Analyze the following feedback data for {feedback_type}:
- Total Responses: {total_responses}
- Average Ratings: {avg_ratings}
- Low-scoring Areas: {low_scores}
- High-scoring Areas: {high_scores}
- Trend: {trend_data}

Provide:
1. Key Strengths (2-3 points)
2. Areas for Improvement (2-3 points)
3. Specific Action Recommendations (3-5 points)
4. NBA/NAAC Relevance Note

Format as structured JSON.
"""
```

---

## 4. API Specifications

### 4.1 Base URL Structure
```
https://{domain}/api/v1/{module}/{resource}
```

### 4.2 Standard Response Format
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { ... },
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "timestamp": "2026-06-02T10:30:00Z"
  }
}
```

### 4.3 Error Response Format
```json
{
  "success": false,
  "error_code": "FEEDBACK_NOT_FOUND",
  "message": "Feedback campaign not found",
  "details": { ... },
  "timestamp": "2026-06-02T10:30:00Z"
}
```

### 4.4 Pagination
```
GET /api/v1/feedbacks?page=1&per_page=20&sort_by=created_at&order=desc
```

### 4.5 Filtering
```
GET /api/v1/feedbacks?type=co_feedback&status=active&academic_year=2025-26
```

---

## 5. Security Requirements

### 5.1 Authentication
- JWT access tokens with 15-minute TTL
- Refresh tokens stored in Redis with 7-day TTL
- Password hashing: bcrypt with cost factor 12
- Token-based public links with UUID v4 (non-sequential, non-guessable)

### 5.2 Authorization
- Role-based access control (RBAC) on all protected endpoints
- Resource-level ownership checks
- Department-scoped data isolation

### 5.3 Input Validation
- Pydantic v2 strict validation on all inputs
- HTML sanitization on text inputs (bleach)
- File type validation on uploads
- Rate limiting: 100 req/min per IP, 1000 req/min per auth user

### 5.4 Transport Security
- HTTPS enforced (HTTP → HTTPS redirect via Nginx)
- HSTS header set
- CORS restricted to allowed origins
- Security headers: CSP, X-Frame-Options, X-Content-Type-Options

### 5.5 Data Security
- MongoDB connection via TLS
- Sensitive fields encrypted at rest (AES-256)
- Respondent PII masked in exports (optional)
- Audit log for all admin actions

---

## 6. Performance Requirements

| Metric | Target |
|---|---|
| API P95 latency | < 200ms |
| Report generation | < 30 seconds |
| Email send throughput | 500 emails/minute (via Celery) |
| Dashboard load time | < 3 seconds |
| Concurrent users | 10,000 |
| DB query P99 | < 100ms |

### 6.1 Caching Strategy
- Redis cache for: user sessions, CO/PO data, department lists
- Cache TTL: 5 minutes for dynamic data, 1 hour for master data
- Cache invalidation on data updates

---

## 7. Data Retention & Archival

| Data Type | Retention Period |
|---|---|
| Feedback responses | 10 years (accreditation evidence) |
| Token records | 1 year after expiry |
| Audit logs | 5 years |
| Email logs | 1 year |
| Generated reports | 5 years |

---

## 8. Disaster Recovery

- MongoDB replica set (Primary + 2 Secondaries)
- Daily backup to S3-compatible storage
- Point-in-time recovery capability
- RTO: 4 hours, RPO: 24 hours (Tier 2)

---

*End of SRS — Version 1.0*
