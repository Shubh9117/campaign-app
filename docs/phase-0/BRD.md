# Business Requirements Document (BRD)
## AccrediFlow — Feedback & Indirect Attainment Management System
**Version:** 1.0  
**Date:** 2026-06-02  
**Status:** Approved for Development  
**Standards Compliance:** NBA, NAAC, ABET, ISO 21001

---

## 1. Executive Summary

AccrediFlow is a production-grade, cloud-ready Feedback and Indirect Attainment Management System purpose-built for higher education institutions pursuing NBA, NAAC, or ABET accreditation. The system automates the collection, analysis, and reporting of all stakeholder feedback required under Outcome Based Education (OBE) frameworks.

The platform replaces manual paper-based and ad-hoc digital survey processes with a unified, role-aware, token-secured, analytics-driven platform that generates NBA SAR-ready and NAAC SSR-ready reports at the click of a button.

---

## 2. Business Context

### 2.1 Problem Statement

Institutions pursuing accreditation face critical operational challenges:

| Challenge | Impact |
|---|---|
| Manual feedback collection via paper/Google Forms | No centralization, data loss, no audit trail |
| No automatic CO/PO/PSO mapping | Attainment calculation done manually in Excel |
| No token-based one-time submission | Duplicate responses, unverified submissions |
| No integration with Academic/Student systems | Data silos, manual re-entry errors |
| No NBA/NAAC report generation | Report preparation takes weeks manually |
| No stakeholder-specific feedback flows | Generic forms miss domain-specific questions |
| No attainment gap analysis | POs not being monitored for continuous improvement |

### 2.2 Business Drivers

1. **Regulatory Compliance** — NBA mandates indirect attainment measurement via structured stakeholder surveys
2. **NAAC Criterion 1 & 2** — Curriculum design, feedback, and attainment tracking mandatory
3. **Accreditation Cycle** — Institutions face 3-5 year renewal cycles requiring documented evidence
4. **Quality Culture** — Institutions must demonstrate Continuous Quality Improvement (CQI)
5. **Digital Transformation** — Shift from paper-based to digital evidence management

### 2.3 Business Objectives

| ID | Objective | KPI |
|---|---|---|
| BO-01 | Automate 100% of feedback collection | Zero manual data entry |
| BO-02 | Generate CO/PO/PSO attainment automatically | Attainment report in < 30 seconds |
| BO-03 | Ensure one-time, authenticated submission | 0% duplicate responses |
| BO-04 | Provide NBA/NAAC ready reports | Report generation in < 2 minutes |
| BO-05 | Enable AI-driven insights | Actionable improvement recommendations |
| BO-06 | Achieve > 80% response rate | Email + reminder automation |
| BO-07 | Support all stakeholder types | 16 feedback module coverage |

---

## 3. Scope

### 3.1 In Scope

- 16 feedback modules as listed
- Integration with Academic, Student, Faculty, Alumni, Placement, MOU, Event modules
- Token-based secure link generation and distribution
- Email campaigns with automated reminders
- Attainment calculation engine (direct + indirect)
- Analytics dashboards (real-time)
- PDF and Excel report generation
- AI-generated insights and recommendations
- NBA SAR and NAAC SSR ready report templates
- Multi-tenant support (multiple departments/programs)
- Role-based access control (Admin, HOD, Faculty, Student, Alumni, External)

### 3.2 Out of Scope (Phase 1)

- Direct attainment (marks-based CO attainment) — handled by separate Academic module
- Learning Management System (LMS) integration
- Video feedback / voice recordings
- Mobile native app (responsive web covers mobile)
- Blockchain-based audit trail

---

## 4. Stakeholders

| Stakeholder | Role | Interaction |
|---|---|---|
| Institution Admin | System owner, super admin | Configures system, views all reports |
| IQAC Coordinator | Quality assurance head | Manages feedback cycles, NBA/NAAC reports |
| Principal/Director | Executive oversight | Views summary dashboards |
| HOD | Department head | Manages department feedback, views CO/PO |
| Faculty | Course instructor | Fills CO mapping, views attainment |
| Student | Primary respondent | Submits CO/PO/Exit/Curriculum feedback |
| Alumni | Graduate respondent | Submits Alumni/PO/PSO feedback |
| Recruiter | Industry respondent | Submits Recruiter/PO feedback |
| Parent | Guardian respondent | Submits Parent feedback |
| Placement Officer | Manages placement feedback | Submits/views Placement feedback |
| IT Admin | System maintenance | Deployment, monitoring |

---

## 5. Functional Requirements

### 5.1 Feedback Collection Engine

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | System shall support 16 distinct feedback types | P0 |
| FR-02 | Each feedback form shall be configurable with custom questions | P0 |
| FR-03 | System shall fetch COs automatically from subject master | P0 |
| FR-04 | System shall fetch POs/PSOs automatically from program master | P0 |
| FR-05 | System shall support rating scales: 1-3, 1-5, 1-10 | P0 |
| FR-06 | System shall support question types: Rating, MCQ, Text, Yes/No, Matrix | P0 |
| FR-07 | System shall support reusable templates | P0 |
| FR-08 | System shall generate unique secure tokens per respondent | P0 |
| FR-09 | Each token shall allow one-time submission only | P0 |
| FR-10 | System shall send feedback links via SMTP email | P0 |
| FR-11 | System shall send automated reminder emails | P1 |
| FR-12 | System shall track response status per respondent | P0 |
| FR-13 | System shall allow anonymous feedback option | P1 |
| FR-14 | System shall validate all inputs before submission | P0 |
| FR-15 | System shall support bulk respondent upload via CSV/Excel | P1 |

### 5.2 CO Feedback Specific

| ID | Requirement |
|---|---|
| FR-CO-01 | Fetch all COs for a given subject from Academic module |
| FR-CO-02 | Present each CO as a ratable item (scale 1-5) |
| FR-CO-03 | Calculate average attainment per CO |
| FR-CO-04 | Map CO attainment to PO attainment matrix |
| FR-CO-05 | Store semester-wise CO attainment history |
| FR-CO-06 | Support mid-semester and end-semester collection |

### 5.3 PO/PSO Feedback Specific

| ID | Requirement |
|---|---|
| FR-PO-01 | Fetch all POs for the program from Academic module |
| FR-PO-02 | Fetch all PSOs for the program from Academic module |
| FR-PO-03 | Present POs with descriptive text for respondent context |
| FR-PO-04 | Calculate indirect PO attainment from survey data |
| FR-PO-05 | Combine with direct attainment for final PO attainment |

### 5.4 Custom Feedback Builder

| ID | Requirement |
|---|---|
| FR-CFB-01 | Drag-and-drop question builder |
| FR-CFB-02 | Support all question types |
| FR-CFB-03 | Save as reusable template |
| FR-CFB-04 | Preview form before publishing |
| FR-CFB-05 | Assign to any stakeholder group |
| FR-CFB-06 | Set open/close dates |

### 5.5 Analytics Requirements

| ID | Requirement |
|---|---|
| FR-AN-01 | Real-time response rate tracking per feedback |
| FR-AN-02 | CO attainment bar charts (per subject, per batch) |
| FR-AN-03 | PO attainment radar/spider charts |
| FR-AN-04 | Trend analysis across academic years |
| FR-AN-05 | Department-level aggregated views |
| FR-AN-06 | Heatmaps for CO-PO mapping attainment |
| FR-AN-07 | Gap analysis (target vs actual attainment) |
| FR-AN-08 | Respondent demographic breakdown |

### 5.6 Report Requirements

| ID | Requirement |
|---|---|
| FR-RP-01 | PDF report per feedback with response summary |
| FR-RP-02 | Excel export of raw response data |
| FR-RP-03 | NBA SAR Criterion 3 (CO/PO Attainment) report |
| FR-RP-04 | NAAC SSR Criterion 1.2 (Feedback Analysis) report |
| FR-RP-05 | AI-generated narrative summary per feedback |
| FR-RP-06 | Comparative report across academic years |
| FR-RP-07 | Department-wise consolidated report |

---

## 6. Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Performance** | API response < 200ms for standard queries |
| **Scalability** | Support 10,000 concurrent respondents |
| **Availability** | 99.9% uptime SLA |
| **Security** | JWT auth, HTTPS, token expiry, OWASP Top 10 compliant |
| **Data Privacy** | Respondent anonymization option, GDPR-aligned |
| **Audit Trail** | All submissions timestamped and IP-logged |
| **Browser Support** | Chrome, Firefox, Safari, Edge (latest 2 versions) |
| **Mobile Responsive** | Full functionality on mobile browsers |
| **Accessibility** | WCAG 2.1 AA compliance |
| **Backup** | Daily automated MongoDB backups |

---

## 7. Integration Requirements

| System | Integration Type | Data Exchanged |
|---|---|---|
| Academic Module | REST API / Shared MongoDB | Subjects, COs, Programs, POs, PSOs, Curriculum |
| Student Module | REST API | Student records, enrollment, batch info |
| Faculty Module | REST API | Faculty profiles, subjects assigned |
| Alumni Module | REST API | Alumni records, contact info, graduation year |
| Placement Module | REST API | Placement records, company info |
| MOU Module | REST API | Industry partner contacts (for Recruiter feedback) |
| Event Module | REST API | Event details (for Event feedback) |

---

## 8. Acceptance Criteria

| Module | Acceptance Criteria |
|---|---|
| CO Feedback | COs auto-fetched, one-time submission enforced, attainment calculated correctly |
| PO/PSO Feedback | POs/PSOs auto-fetched, indirect attainment computed per NBA formula |
| Alumni Feedback | Token-based link works post-graduation, anonymous option works |
| Custom Builder | Form creation, preview, publish, response collection all functional |
| Reports | NBA/NAAC PDF exports contain all required data tables |
| Analytics | All charts update within 5 seconds of new response |
| Email | Delivery rate > 95%, reminders triggered correctly |

---

## 9. Constraints

- System must comply with NBA Tier-1 and Tier-2 criteria definitions for indirect attainment
- CO-PO mapping weights must be configurable per program
- Attainment targets must be institution-configurable (default: 60% of max scale)
- Token links must expire after configured number of days (default: 30 days)
- SMTP configuration must support both Gmail and institutional SMTP servers

---

## 10. Assumptions

1. Academic module exists and exposes REST APIs for CO/PO/PSO data
2. Student and Faculty modules provide authenticated user data
3. Institution has valid SMTP credentials
4. MongoDB Atlas or self-hosted MongoDB 6.0+ is available
5. Redis 7.x is available for Celery task queue
6. Server has minimum 4 CPU, 8GB RAM for production deployment

---

## 11. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Low response rates | High | High | Automated reminders, gamification |
| Integration API unavailability | Medium | High | Fallback manual data entry |
| Data migration from existing systems | Medium | Medium | CSV import tools provided |
| SMTP delivery failures | Low | High | Retry queue via Celery, fallback SMTP |
| Incorrect attainment calculation | Low | Critical | Unit tests, manual verification mode |

---

*End of BRD — Version 1.0*
