# User Stories
## AccrediFlow — Feedback & Indirect Attainment Management System

---

## Epic 1: Authentication & User Management

### US-001: Admin Login
**As an** Institution Admin  
**I want to** log in with my credentials  
**So that** I can access the accreditation feedback management system

**Acceptance Criteria:**
- [ ] Login with email and password
- [ ] JWT token issued on success
- [ ] Failed login shows clear error message
- [ ] Account locked after 5 failed attempts for 15 minutes
- [ ] Remember me option extends session to 7 days

### US-002: Role-Based Dashboard
**As a** logged-in user  
**I want to** see a dashboard relevant to my role  
**So that** I only see data and actions relevant to my responsibilities

**Acceptance Criteria:**
- [ ] Admin sees all departments and all feedback campaigns
- [ ] HOD sees only their department's data
- [ ] Faculty sees only their subjects' feedback
- [ ] IQAC sees institution-wide analytics

### US-003: User Profile Management
**As a** faculty member  
**I want to** update my profile information  
**So that** my email and contact details are current for notifications

---

## Epic 2: CO Feedback

### US-101: Create CO Feedback Campaign
**As a** Faculty Member  
**I want to** create a CO feedback campaign for my subject  
**So that** I can collect student feedback on Course Outcomes

**Acceptance Criteria:**
- [ ] Select subject from dropdown (fetched from Academic module)
- [ ] COs are automatically populated from the subject
- [ ] Each CO displayed as a ratable row (scale 1-5)
- [ ] Can add optional open-ended questions
- [ ] Set campaign open and close dates
- [ ] Preview form before publishing

**Story Points:** 8

### US-102: Add Additional Questions to CO Feedback
**As a** Faculty Member  
**I want to** add custom questions alongside CO rating questions  
**So that** I can collect qualitative feedback along with CO ratings

**Acceptance Criteria:**
- [ ] Can add text, MCQ, or rating questions
- [ ] Custom questions appear after CO rating section
- [ ] Question order can be rearranged
- [ ] Questions can be marked required or optional

### US-103: Distribute CO Feedback to Students
**As a** Faculty Member  
**I want to** send CO feedback links to enrolled students  
**So that** they can rate the Course Outcomes

**Acceptance Criteria:**
- [ ] System fetches enrolled students from Student module
- [ ] Unique token generated per student
- [ ] Email sent to each student's registered email
- [ ] Batch selection supported (specific section/group)
- [ ] Send confirmation shows count of emails sent

**Story Points:** 5

### US-104: Student Submits CO Feedback
**As a** Student  
**I want to** click the feedback link in my email and rate the COs  
**So that** I can provide my feedback on the course outcomes

**Acceptance Criteria:**
- [ ] Link opens form without login required
- [ ] COs displayed with their code and full description
- [ ] Each CO has a 1-5 star/numeric rating input
- [ ] Form shows progress indicator
- [ ] Submit button disabled until all required fields filled
- [ ] After submission: token marked used, thank-you page shown
- [ ] Re-using expired/used token shows appropriate message

**Story Points:** 5

### US-105: View CO Attainment Dashboard
**As a** Faculty Member  
**I want to** see a real-time dashboard of CO attainment  
**So that** I can monitor how students are rating each CO

**Acceptance Criteria:**
- [ ] Bar chart showing average score per CO
- [ ] Response rate (X of Y students responded)
- [ ] Attainment status (met/not met) per CO
- [ ] Drill down to individual responses
- [ ] Filter by batch/section

**Story Points:** 5

### US-106: Export CO Feedback Report
**As a** HOD  
**I want to** export CO feedback data as PDF and Excel  
**So that** I can include it in accreditation documentation

**Acceptance Criteria:**
- [ ] PDF contains: campaign details, CO attainment table, charts
- [ ] Excel contains: raw responses sheet + summary sheet
- [ ] NBA format table included in PDF
- [ ] Export available after minimum 10 responses

---

## Epic 3: PO Feedback

### US-201: Create PO Feedback Campaign
**As an** IQAC Coordinator  
**I want to** create a PO feedback campaign for a program  
**So that** I can collect stakeholder feedback on Program Outcomes

**Acceptance Criteria:**
- [ ] Select program from dropdown
- [ ] All POs (PO1-PO12 for Engineering) auto-populated
- [ ] PO descriptions shown to respondents
- [ ] Multiple stakeholder types supported (student, alumni, employer)
- [ ] Campaign linked to academic year

### US-202: Compute Indirect PO Attainment
**As a** HOD  
**I want the** system to automatically calculate indirect PO attainment  
**So that** I can complete the NBA attainment computation

**Acceptance Criteria:**
- [ ] Indirect attainment = weighted average of all PO feedback surveys
- [ ] Formula: (Sum of avg_scores / (n × max_scale)) × 100
- [ ] Configurable weightage for each survey type
- [ ] Combined (direct + indirect) attainment computed
- [ ] Target vs actual gap highlighted

---

## Epic 4: Alumni Feedback

### US-301: Import Alumni List and Send Feedback
**As an** IQAC Coordinator  
**I want to** send feedback links to alumni  
**So that** I can collect their assessment of PO/PSO achievement

**Acceptance Criteria:**
- [ ] Import alumni from Alumni module or upload CSV
- [ ] Filter by graduation year, department, batch
- [ ] Token-based link valid for 60 days (longer than student)
- [ ] Track bounce rates and non-delivery

### US-302: Alumni Submits Feedback
**As an** Alumnus  
**I want to** rate how well the program prepared me for my career  
**So that** my experience contributes to accreditation quality

**Acceptance Criteria:**
- [ ] Form accessible without institutional login
- [ ] POs presented with industry-relevant descriptions
- [ ] Option to rate on career relevance (1-10 scale)
- [ ] Open-ended feedback on curriculum adequacy

---

## Epic 5: Recruiter Feedback

### US-401: Create Recruiter Feedback Campaign
**As a** Placement Officer  
**I want to** send feedback forms to company recruiters  
**So that** I can gather employer perspective on graduate competencies

**Acceptance Criteria:**
- [ ] Import recruiter contacts from MOU/Placement module
- [ ] Form addresses graduate skill assessment
- [ ] PO mapping to industry skills presented
- [ ] Professional email template used

---

## Epic 6: Parent Feedback

### US-501: Send Parent Feedback Campaign
**As a** Faculty/Admin  
**I want to** collect feedback from parents/guardians  
**So that** I can understand parent satisfaction with the program

**Acceptance Criteria:**
- [ ] Parent contacts imported from Student module
- [ ] Form available in simple language (no academic jargon)
- [ ] Covers: teaching quality, communication, campus facilities
- [ ] Anonymous submission option available

---

## Epic 7: Faculty Feedback

### US-601: Peer/Self Assessment Feedback
**As an** HOD  
**I want to** run faculty self-assessment and peer review cycles  
**So that** I can evaluate faculty performance for accreditation

**Acceptance Criteria:**
- [ ] Faculty self-evaluation form
- [ ] Peer review form (faculty reviewing another faculty)
- [ ] Student-on-faculty feedback (separate module)
- [ ] Anonymized peer reviews

---

## Epic 8: Exit Survey

### US-701: Create Exit Survey for Graduating Batch
**As an** IQAC Coordinator  
**I want to** conduct an exit survey for the final year students  
**So that** I can capture their overall program satisfaction

**Acceptance Criteria:**
- [ ] Filter students by graduation year/batch
- [ ] Covers: curriculum, infrastructure, faculty, placement, overall
- [ ] PO self-assessment section included
- [ ] Completion mandatory or incentivized (not technical enforcement)
- [ ] Anonymous responses supported

---

## Epic 9: Custom Feedback Builder

### US-1601: Build Custom Feedback Form
**As an** IQAC Coordinator  
**I want to** create a completely custom feedback form  
**So that** I can collect feedback for specific events or purposes

**Acceptance Criteria:**
- [ ] Drag-and-drop form builder interface
- [ ] All question types available
- [ ] Sections and conditional logic supported
- [ ] Save as template for future reuse
- [ ] Preview form in respondent view

### US-1602: Reuse Templates
**As a** Faculty Member  
**I want to** create a feedback form from an existing template  
**So that** I save time creating standard feedback forms

**Acceptance Criteria:**
- [ ] Template library shows all saved templates
- [ ] Filter by type, department, creator
- [ ] Clone template and customize
- [ ] Institution-level and department-level templates

---

## Epic 10: Analytics & Reports

### US-901: View Program-Level Analytics Dashboard
**As a** HOD  
**I want to** see aggregated analytics for my department  
**So that** I can track progress toward accreditation targets

**Acceptance Criteria:**
- [ ] PO attainment radar chart (current vs target)
- [ ] CO attainment heatmap (subjects × COs)
- [ ] Response rate overview across all campaigns
- [ ] Trend graph: last 3 academic years
- [ ] Gap analysis table

### US-902: Generate NBA SAR Report
**As an** IQAC Coordinator  
**I want to** generate an NBA-ready attainment report  
**So that** I can include it directly in the Self Assessment Report

**Acceptance Criteria:**
- [ ] Criterion 3 format (CO/PO Attainment)
- [ ] All required tables populated
- [ ] PDF export with institution letterhead
- [ ] Separate section for direct and indirect attainment
- [ ] AI-generated narrative paragraph included

### US-903: Generate NAAC SSR Feedback Analysis
**As an** IQAC Coordinator  
**I want to** generate NAAC Criterion 1.4 feedback analysis  
**So that** I can document student/alumni/employer feedback analysis

**Acceptance Criteria:**
- [ ] Criterion 1.4 format followed
- [ ] Feedback types: students, alumni, employers
- [ ] Action taken report format
- [ ] Academic year wise comparison

### US-904: AI-Generated Insights
**As a** HOD  
**I want** the system to generate AI insights from feedback data  
**So that** I can quickly understand key issues without manually analyzing data

**Acceptance Criteria:**
- [ ] One-click AI analysis per feedback campaign
- [ ] Output: Strengths, Weaknesses, Recommendations
- [ ] Context-aware (knows if it's CO/PO/Alumni etc.)
- [ ] Narrative suitable for inclusion in reports
- [ ] Cached and regeneratable

---

## Epic 11: Infrastructure & Library Feedback

### US-1101: Infrastructure Feedback Collection
**As a** Student  
**I want to** rate the campus infrastructure  
**So that** the institution can improve facilities

**Acceptance Criteria:**
- [ ] Covers: classrooms, labs, hostel, canteen, sports, library
- [ ] Rating + comment per category
- [ ] Annual collection trigger

---

## Epic 12: Event Feedback

### US-1001: Collect Event Feedback
**As an** Event Organizer  
**I want to** collect participant feedback after an event  
**So that** I can improve future events

**Acceptance Criteria:**
- [ ] Link event from Event module
- [ ] Auto-populate event details (name, date, type)
- [ ] QR code generation for on-spot feedback
- [ ] Real-time response counter during event

---

## Story Point Summary

| Epic | Stories | Total Points |
|---|---|---|
| Authentication | 3 | 8 |
| CO Feedback | 6 | 28 |
| PO Feedback | 2 | 13 |
| Alumni Feedback | 2 | 10 |
| Recruiter Feedback | 1 | 8 |
| Parent Feedback | 1 | 5 |
| Faculty Feedback | 1 | 8 |
| Exit Survey | 1 | 8 |
| Custom Builder | 2 | 13 |
| Analytics & Reports | 4 | 20 |
| Infrastructure/Library | 1 | 5 |
| Event Feedback | 1 | 5 |
| **Total** | **25** | **131** |

**Estimated Velocity:** 25 points/sprint  
**Estimated Duration:** ~6 sprints (12 weeks)

---

*End of User Stories — Version 1.0*
