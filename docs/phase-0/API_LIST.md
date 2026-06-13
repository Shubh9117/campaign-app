# Complete API Reference
## AccrediFlow — REST API Documentation
**Base URL:** `/api/v1`  
**Authentication:** Bearer JWT (except public feedback endpoints)

---

## Authentication APIs

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/auth/login` | User login, returns JWT tokens | Public |
| POST | `/auth/logout` | Invalidate refresh token | Bearer |
| POST | `/auth/refresh` | Refresh access token | Refresh Token |
| POST | `/auth/forgot-password` | Send password reset email | Public |
| POST | `/auth/reset-password` | Reset password with token | Public |
| GET | `/auth/me` | Get current user profile | Bearer |
| PUT | `/auth/me` | Update current user profile | Bearer |
| PUT | `/auth/me/password` | Change password | Bearer |

---

## User Management APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/users` | List all users (paginated) | Admin, IQAC |
| POST | `/users` | Create user | Admin |
| GET | `/users/{id}` | Get user by ID | Admin, IQAC |
| PUT | `/users/{id}` | Update user | Admin |
| DELETE | `/users/{id}` | Soft delete user | Admin |
| POST | `/users/bulk-import` | Bulk import users from CSV | Admin |
| GET | `/users/departments/{dept_id}` | Users by department | HOD, Admin |

---

## Department & Program APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/departments` | List departments | All |
| POST | `/departments` | Create department | Admin |
| GET | `/departments/{id}` | Get department | All |
| PUT | `/departments/{id}` | Update department | Admin |
| GET | `/programs` | List programs | All |
| POST | `/programs` | Create program | Admin |
| GET | `/programs/{id}` | Get program with POs/PSOs | All |
| GET | `/programs/{id}/outcomes` | Get POs and PSOs | All |
| GET | `/departments/{id}/programs` | Programs in department | All |

---

## Academic Data APIs (Integration Layer)

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/academic/subjects` | List subjects | Faculty, HOD |
| GET | `/academic/subjects/{id}` | Get subject details | Faculty, HOD |
| GET | `/academic/subjects/{id}/cos` | Get COs for subject | All |
| GET | `/academic/programs/{id}/pos` | Get POs for program | All |
| GET | `/academic/programs/{id}/psos` | Get PSOs for program | All |
| GET | `/academic/students` | List students | Faculty, HOD |
| GET | `/academic/faculty` | List faculty | HOD, Admin |
| POST | `/academic/co-po-mapping` | Set CO-PO mapping | HOD, Faculty |
| GET | `/academic/co-po-mapping/{subject_id}` | Get CO-PO matrix | All |

---

## Feedback Template APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/templates` | List all templates | All |
| POST | `/templates` | Create template | IQAC, HOD, Faculty |
| GET | `/templates/{id}` | Get template | All |
| PUT | `/templates/{id}` | Update template | Creator, Admin |
| DELETE | `/templates/{id}` | Delete template | Creator, Admin |
| POST | `/templates/{id}/clone` | Clone template | All |
| GET | `/templates/by-type/{type}` | Templates by feedback type | All |
| POST | `/templates/{id}/preview` | Get preview data | All |
| GET | `/templates/system` | Get system templates | All |

---

## Feedback Campaign APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/campaigns` | List campaigns | Role-scoped |
| POST | `/campaigns` | Create campaign | IQAC, HOD, Faculty |
| GET | `/campaigns/{id}` | Get campaign details | Role-scoped |
| PUT | `/campaigns/{id}` | Update campaign | Creator, HOD |
| DELETE | `/campaigns/{id}` | Delete campaign (draft only) | Creator, Admin |
| POST | `/campaigns/{id}/publish` | Publish campaign | Creator, HOD |
| POST | `/campaigns/{id}/pause` | Pause active campaign | Creator, HOD |
| POST | `/campaigns/{id}/resume` | Resume paused campaign | Creator, HOD |
| POST | `/campaigns/{id}/close` | Close campaign | Creator, HOD |
| POST | `/campaigns/{id}/distribute` | Send feedback to respondents | Creator, HOD |
| GET | `/campaigns/{id}/stats` | Get real-time stats | Creator, HOD |
| GET | `/campaigns/{id}/tokens` | List tokens + status | Creator, HOD |
| POST | `/campaigns/{id}/remind` | Send reminders to non-respondents | Creator, HOD |
| GET | `/campaigns/{id}/responses` | Get all responses | Creator, HOD, IQAC |
| POST | `/campaigns/{id}/respondents` | Add manual respondents | Creator, HOD |

---

## CO Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/co-feedback/campaigns` | List CO feedback campaigns | Faculty, HOD |
| POST | `/co-feedback/campaigns` | Create CO feedback campaign | Faculty, HOD |
| GET | `/co-feedback/campaigns/{id}` | Get CO campaign | Faculty, HOD |
| GET | `/co-feedback/campaigns/{id}/attainment` | CO attainment results | Faculty, HOD |
| GET | `/co-feedback/subjects/{subject_id}/attainment` | Subject CO attainment | Faculty, HOD |
| GET | `/co-feedback/departments/{dept_id}/attainment` | Dept CO attainment summary | HOD |

---

## PO Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/po-feedback/campaigns` | List PO feedback campaigns | IQAC, HOD |
| POST | `/po-feedback/campaigns` | Create PO feedback campaign | IQAC, HOD |
| GET | `/po-feedback/campaigns/{id}` | Get PO campaign | IQAC, HOD |
| GET | `/po-feedback/programs/{id}/attainment` | PO attainment for program | IQAC, HOD |
| GET | `/po-feedback/programs/{id}/indirect` | Indirect PO attainment | IQAC, HOD |

---

## PSO Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/pso-feedback/campaigns` | List PSO campaigns | IQAC, HOD |
| POST | `/pso-feedback/campaigns` | Create PSO campaign | IQAC, HOD |
| GET | `/pso-feedback/programs/{id}/attainment` | PSO attainment | IQAC, HOD |

---

## Alumni Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/alumni-feedback/campaigns` | List alumni campaigns | IQAC, Placement |
| POST | `/alumni-feedback/campaigns` | Create alumni campaign | IQAC |
| POST | `/alumni-feedback/campaigns/{id}/import` | Import alumni from module | IQAC |
| POST | `/alumni-feedback/campaigns/{id}/upload-csv` | Upload alumni CSV | IQAC |
| GET | `/alumni-feedback/campaigns/{id}/analytics` | Alumni feedback analytics | IQAC |

---

## Recruiter Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/recruiter-feedback/campaigns` | List recruiter campaigns | Placement, IQAC |
| POST | `/recruiter-feedback/campaigns` | Create recruiter campaign | Placement, IQAC |
| POST | `/recruiter-feedback/campaigns/{id}/import-mou` | Import from MOU module | Placement |
| GET | `/recruiter-feedback/campaigns/{id}/analytics` | Recruiter analytics | Placement, IQAC |

---

## Parent Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/parent-feedback/campaigns` | List parent campaigns | Faculty, HOD |
| POST | `/parent-feedback/campaigns` | Create parent campaign | HOD, Admin |
| GET | `/parent-feedback/campaigns/{id}/analytics` | Parent feedback analytics | HOD |

---

## Faculty Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/faculty-feedback/campaigns` | List faculty campaigns | HOD, IQAC |
| POST | `/faculty-feedback/campaigns` | Create faculty feedback | HOD |
| GET | `/faculty-feedback/self-assessment` | Faculty self-assessment list | Faculty |
| POST | `/faculty-feedback/self-assessment/{id}/submit` | Submit self-assessment | Faculty |
| GET | `/faculty-feedback/peer-review/{faculty_id}` | Peer review for faculty | HOD |

---

## Exit Survey APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/exit-survey/campaigns` | List exit surveys | IQAC, HOD |
| POST | `/exit-survey/campaigns` | Create exit survey | IQAC |
| GET | `/exit-survey/campaigns/{id}/analytics` | Exit survey analytics | IQAC, HOD |
| GET | `/exit-survey/batch/{batch_year}/analytics` | Batch-wise exit analytics | IQAC |

---

## Curriculum Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/curriculum-feedback/campaigns` | List curriculum feedback | IQAC, HOD |
| POST | `/curriculum-feedback/campaigns` | Create curriculum feedback | IQAC, HOD |
| GET | `/curriculum-feedback/programs/{id}/analytics` | Curriculum analytics | IQAC, HOD |

---

## Event Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/event-feedback/campaigns` | List event feedback | All |
| POST | `/event-feedback/campaigns` | Create event feedback | Faculty, HOD |
| GET | `/event-feedback/campaigns/{id}/qr` | Get QR code for event | Faculty |
| GET | `/event-feedback/events/{event_id}/analytics` | Event analytics | Faculty, HOD |

---

## Infrastructure Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/infrastructure-feedback/campaigns` | List campaigns | Admin, IQAC |
| POST | `/infrastructure-feedback/campaigns` | Create campaign | Admin, IQAC |
| GET | `/infrastructure-feedback/analytics` | Infrastructure analytics | Admin, IQAC |

---

## Library Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/library-feedback/campaigns` | List campaigns | Admin, IQAC |
| POST | `/library-feedback/campaigns` | Create campaign | Admin |
| GET | `/library-feedback/analytics` | Library analytics | Admin, IQAC |

---

## ICT Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/ict-feedback/campaigns` | List campaigns | Admin, IQAC |
| POST | `/ict-feedback/campaigns` | Create campaign | Admin |
| GET | `/ict-feedback/analytics` | ICT analytics | Admin, IQAC |

---

## Placement Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/placement-feedback/campaigns` | List campaigns | Placement, IQAC |
| POST | `/placement-feedback/campaigns` | Create campaign | Placement |
| GET | `/placement-feedback/analytics` | Placement analytics | Placement, IQAC |

---

## Mentoring Feedback APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/mentoring-feedback/campaigns` | List campaigns | Faculty, HOD |
| POST | `/mentoring-feedback/campaigns` | Create campaign | Faculty, HOD |
| GET | `/mentoring-feedback/mentor/{faculty_id}/analytics` | Mentor analytics | HOD |

---

## Custom Feedback Builder APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/custom-builder/forms` | List custom forms | All |
| POST | `/custom-builder/forms` | Create custom form | IQAC, HOD, Faculty |
| GET | `/custom-builder/forms/{id}` | Get form schema | All |
| PUT | `/custom-builder/forms/{id}` | Update form | Creator |
| DELETE | `/custom-builder/forms/{id}` | Delete form | Creator, Admin |
| POST | `/custom-builder/forms/{id}/publish` | Publish form as campaign | Creator |
| GET | `/custom-builder/forms/{id}/preview` | Preview form | All |
| POST | `/custom-builder/templates` | Save form as template | Creator |
| GET | `/custom-builder/question-bank` | Get question bank | All |

---

## Public Feedback (Respondent) APIs

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| GET | `/feedback/{token}` | Validate token + get form | Public (token) |
| POST | `/feedback/{token}/submit` | Submit feedback response | Public (token) |
| GET | `/feedback/{token}/status` | Check token status | Public (token) |

---

## Analytics APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/analytics/dashboard` | Main analytics dashboard | Role-scoped |
| GET | `/analytics/co-attainment` | CO attainment analytics | Faculty, HOD, IQAC |
| GET | `/analytics/po-attainment` | PO attainment analytics | HOD, IQAC |
| GET | `/analytics/pso-attainment` | PSO attainment analytics | HOD, IQAC |
| GET | `/analytics/feedback-type/{type}` | Analytics by feedback type | Role-scoped |
| GET | `/analytics/response-rates` | Response rate overview | HOD, IQAC, Admin |
| GET | `/analytics/trends` | Multi-year trend analysis | HOD, IQAC |
| GET | `/analytics/gap-analysis` | Attainment gap analysis | HOD, IQAC |
| GET | `/analytics/department/{id}` | Department analytics | HOD, IQAC |
| GET | `/analytics/program/{id}` | Program analytics | HOD, IQAC |
| POST | `/analytics/ai-insights/{campaign_id}` | Generate AI insights | HOD, IQAC |
| GET | `/analytics/ai-insights/{campaign_id}` | Get cached AI insights | HOD, IQAC |

---

## Report APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| POST | `/reports/generate` | Generate custom report | HOD, IQAC, Admin |
| GET | `/reports/{id}/pdf` | Download PDF report | Role-scoped |
| GET | `/reports/{id}/excel` | Download Excel export | Role-scoped |
| GET | `/reports/nba/co-attainment` | NBA CO attainment report | IQAC, HOD |
| GET | `/reports/nba/po-attainment` | NBA PO attainment report | IQAC, HOD |
| GET | `/reports/nba/sar` | Full NBA SAR ready report | IQAC |
| GET | `/reports/naac/criterion-1` | NAAC Criterion 1.4 report | IQAC |
| GET | `/reports/naac/ssr` | NAAC SSR feedback section | IQAC |
| GET | `/reports/campaigns/{id}` | Campaign summary report | Creator, HOD |
| GET | `/reports/history` | List generated reports | Role-scoped |

---

## System Configuration APIs

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/config` | Get system config | Admin, IQAC |
| PUT | `/config/attainment` | Update attainment settings | Admin, IQAC |
| PUT | `/config/smtp` | Update SMTP settings | Admin |
| POST | `/config/smtp/test` | Test SMTP connection | Admin |
| PUT | `/config/ai` | Update AI settings | Admin |
| PUT | `/config/report` | Update report branding | Admin, IQAC |
| GET | `/config/academic-years` | List academic years | All |
| POST | `/config/academic-years` | Add academic year | Admin |

---

## Total API Count: **112 endpoints**

---

*End of API List — Version 1.0*
