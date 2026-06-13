# Complete Folder Structure
## AccrediFlow — Production Project Layout

```
accredflow/
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env.example
├── README.md
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini                          # Not used (MongoDB), kept for reference
│   ├── celery_worker.py                     # Celery worker entrypoint
│   ├── main.py                              # FastAPI app entrypoint
│   │
│   └── app/
│       ├── __init__.py
│       │
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py                    # Pydantic settings from .env
│       │   ├── security.py                  # JWT, password hashing
│       │   ├── database.py                  # MongoDB Motor connection
│       │   ├── redis_client.py              # Redis connection
│       │   ├── exceptions.py                # Custom exception classes
│       │   ├── middleware.py                # Logging, CORS, rate limit middleware
│       │   └── dependencies.py             # FastAPI dependency injections
│       │
│       ├── models/                          # Beanie ODM document models
│       │   ├── __init__.py
│       │   ├── user.py
│       │   ├── department.py
│       │   ├── program.py
│       │   ├── subject.py
│       │   ├── course_outcome.py
│       │   ├── program_outcome.py
│       │   ├── program_specific_outcome.py
│       │   ├── co_po_mapping.py
│       │   ├── feedback_template.py
│       │   ├── feedback_campaign.py
│       │   ├── feedback_token.py
│       │   ├── feedback_response.py
│       │   ├── attainment_record.py
│       │   ├── email_campaign.py
│       │   ├── email_log.py
│       │   ├── report_cache.py
│       │   ├── ai_insights_cache.py
│       │   ├── audit_log.py
│       │   └── system_config.py
│       │
│       ├── schemas/                         # Pydantic request/response schemas
│       │   ├── __init__.py
│       │   ├── auth.py
│       │   ├── user.py
│       │   ├── department.py
│       │   ├── program.py
│       │   ├── subject.py
│       │   ├── outcome.py
│       │   ├── template.py
│       │   ├── campaign.py
│       │   ├── token.py
│       │   ├── response.py
│       │   ├── attainment.py
│       │   ├── analytics.py
│       │   ├── report.py
│       │   └── config.py
│       │
│       ├── routers/                         # FastAPI route handlers
│       │   ├── __init__.py
│       │   ├── auth.py
│       │   ├── users.py
│       │   ├── departments.py
│       │   ├── programs.py
│       │   ├── academic.py                  # Integration adapter
│       │   ├── templates.py
│       │   ├── campaigns.py                 # Base campaign operations
│       │   │
│       │   ├── feedback/
│       │   │   ├── __init__.py
│       │   │   ├── co_feedback.py           # Module 1
│       │   │   ├── po_feedback.py           # Module 2
│       │   │   ├── pso_feedback.py          # Module 3
│       │   │   ├── alumni_feedback.py       # Module 4
│       │   │   ├── recruiter_feedback.py    # Module 5
│       │   │   ├── parent_feedback.py       # Module 6
│       │   │   ├── faculty_feedback.py      # Module 7
│       │   │   ├── exit_survey.py           # Module 8
│       │   │   ├── curriculum_feedback.py   # Module 9
│       │   │   ├── event_feedback.py        # Module 10
│       │   │   ├── infrastructure_feedback.py # Module 11
│       │   │   ├── library_feedback.py      # Module 12
│       │   │   ├── ict_feedback.py          # Module 13
│       │   │   ├── placement_feedback.py    # Module 14
│       │   │   ├── mentoring_feedback.py    # Module 15
│       │   │   └── custom_builder.py        # Module 16
│       │   │
│       │   ├── public.py                    # Token-based public endpoints
│       │   ├── analytics.py
│       │   ├── reports.py
│       │   └── config.py
│       │
│       ├── services/                        # Business logic layer
│       │   ├── __init__.py
│       │   ├── auth_service.py
│       │   ├── user_service.py
│       │   ├── template_service.py
│       │   ├── campaign_service.py
│       │   ├── token_service.py
│       │   ├── response_service.py
│       │   ├── email_service.py
│       │   ├── attainment_service.py        # CO/PO/PSO calculation engine
│       │   ├── analytics_service.py
│       │   ├── ai_service.py                # OpenAI/Gemini integration
│       │   ├── report_service.py
│       │   └── integration_service.py       # External module adapters
│       │
│       ├── workers/                         # Celery tasks
│       │   ├── __init__.py
│       │   ├── celery_app.py                # Celery configuration
│       │   ├── email_tasks.py               # Async email sending
│       │   ├── reminder_tasks.py            # Scheduled reminder emails
│       │   ├── report_tasks.py              # Background report generation
│       │   ├── analytics_tasks.py           # Background analytics computation
│       │   └── cleanup_tasks.py             # Token expiry cleanup
│       │
│       ├── integrations/                    # External system connectors
│       │   ├── __init__.py
│       │   ├── base_integration.py          # Base class with retry logic
│       │   ├── academic_integration.py      # Academic module API client
│       │   ├── student_integration.py       # Student module API client
│       │   ├── faculty_integration.py       # Faculty module API client
│       │   ├── alumni_integration.py        # Alumni module API client
│       │   ├── placement_integration.py     # Placement module API client
│       │   ├── mou_integration.py           # MOU module API client
│       │   └── event_integration.py         # Event module API client
│       │
│       ├── analytics/
│       │   ├── __init__.py
│       │   ├── attainment_calculator.py     # CO/PO/PSO attainment engine
│       │   ├── aggregation_pipelines.py     # MongoDB aggregation queries
│       │   ├── trend_analyzer.py            # Year-over-year trends
│       │   └── gap_analyzer.py              # Target vs actual gap
│       │
│       ├── reports/
│       │   ├── __init__.py
│       │   ├── pdf_generator.py             # WeasyPrint PDF engine
│       │   ├── excel_generator.py           # openpyxl Excel engine
│       │   ├── nba_report.py                # NBA SAR format
│       │   ├── naac_report.py               # NAAC SSR format
│       │   └── templates/                   # HTML templates for PDF
│       │       ├── base_report.html
│       │       ├── co_attainment_report.html
│       │       ├── po_attainment_report.html
│       │       ├── campaign_summary.html
│       │       ├── nba_sar.html
│       │       └── naac_ssr.html
│       │
│       └── utils/
│           ├── __init__.py
│           ├── pagination.py
│           ├── validators.py
│           ├── sanitizers.py
│           ├── file_handlers.py
│           └── qr_generator.py              # QR code for event feedback
│
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── .env.example
│   │
│   └── src/
│       ├── main.tsx                         # React app entry
│       ├── App.tsx                          # Router + providers
│       │
│       ├── api/                             # RTK Query API slices
│       │   ├── baseApi.ts
│       │   ├── authApi.ts
│       │   ├── usersApi.ts
│       │   ├── campaignsApi.ts
│       │   ├── templatesApi.ts
│       │   ├── analyticsApi.ts
│       │   ├── reportsApi.ts
│       │   └── feedback/
│       │       ├── coFeedbackApi.ts
│       │       ├── poFeedbackApi.ts
│       │       ├── alumniApi.ts
│       │       └── ... (all 16 modules)
│       │
│       ├── store/                           # Redux store
│       │   ├── index.ts
│       │   ├── authSlice.ts
│       │   └── uiSlice.ts
│       │
│       ├── layouts/
│       │   ├── MainLayout.tsx               # Authenticated app layout
│       │   ├── AuthLayout.tsx               # Login/register layout
│       │   └── PublicLayout.tsx             # Public feedback form layout
│       │
│       ├── pages/
│       │   ├── auth/
│       │   │   ├── LoginPage.tsx
│       │   │   └── ForgotPasswordPage.tsx
│       │   │
│       │   ├── dashboard/
│       │   │   ├── DashboardPage.tsx        # Role-based main dashboard
│       │   │   ├── AdminDashboard.tsx
│       │   │   ├── IQACDashboard.tsx
│       │   │   ├── HODDashboard.tsx
│       │   │   └── FacultyDashboard.tsx
│       │   │
│       │   ├── campaigns/
│       │   │   ├── CampaignListPage.tsx
│       │   │   ├── CampaignDetailPage.tsx
│       │   │   ├── CampaignCreatePage.tsx
│       │   │   └── CampaignResponsesPage.tsx
│       │   │
│       │   ├── feedback/
│       │   │   ├── co/
│       │   │   │   ├── COFeedbackList.tsx
│       │   │   │   ├── COFeedbackCreate.tsx
│       │   │   │   └── COFeedbackAnalytics.tsx
│       │   │   ├── po/
│       │   │   ├── pso/
│       │   │   ├── alumni/
│       │   │   ├── recruiter/
│       │   │   ├── parent/
│       │   │   ├── faculty/
│       │   │   ├── exit/
│       │   │   ├── curriculum/
│       │   │   ├── event/
│       │   │   ├── infrastructure/
│       │   │   ├── library/
│       │   │   ├── ict/
│       │   │   ├── placement/
│       │   │   ├── mentoring/
│       │   │   └── custom/
│       │   │       ├── FormBuilder.tsx
│       │   │       ├── FormPreview.tsx
│       │   │       └── TemplateLibrary.tsx
│       │   │
│       │   ├── analytics/
│       │   │   ├── AnalyticsDashboard.tsx
│       │   │   ├── COAttainmentPage.tsx
│       │   │   ├── POAttainmentPage.tsx
│       │   │   ├── TrendAnalysisPage.tsx
│       │   │   └── GapAnalysisPage.tsx
│       │   │
│       │   ├── reports/
│       │   │   ├── ReportDashboard.tsx
│       │   │   ├── NBAReportPage.tsx
│       │   │   └── NAACReportPage.tsx
│       │   │
│       │   ├── public/
│       │   │   ├── FeedbackFormPage.tsx     # Token-based public form
│       │   │   ├── ThankYouPage.tsx
│       │   │   └── TokenExpiredPage.tsx
│       │   │
│       │   └── settings/
│       │       ├── SystemSettingsPage.tsx
│       │       ├── SMTPSettingsPage.tsx
│       │       └── AttainmentSettingsPage.tsx
│       │
│       ├── components/
│       │   ├── common/
│       │   │   ├── AppBar.tsx
│       │   │   ├── Sidebar.tsx
│       │   │   ├── DataTable.tsx
│       │   │   ├── StatCard.tsx
│       │   │   ├── LoadingSpinner.tsx
│       │   │   ├── ConfirmDialog.tsx
│       │   │   ├── ErrorBoundary.tsx
│       │   │   └── PageHeader.tsx
│       │   │
│       │   ├── charts/
│       │   │   ├── COAttainmentBar.tsx
│       │   │   ├── POAttainmentRadar.tsx
│       │   │   ├── ResponseRateGauge.tsx
│       │   │   ├── TrendLineChart.tsx
│       │   │   ├── AttainmentHeatmap.tsx
│       │   │   └── GapAnalysisBar.tsx
│       │   │
│       │   ├── feedback/
│       │   │   ├── form-renderer/           # Renders any feedback form
│       │   │   │   ├── FormRenderer.tsx
│       │   │   │   ├── RatingQuestion.tsx
│       │   │   │   ├── LikertQuestion.tsx
│       │   │   │   ├── MCQQuestion.tsx
│       │   │   │   ├── TextQuestion.tsx
│       │   │   │   ├── MatrixQuestion.tsx
│       │   │   │   └── YesNoQuestion.tsx
│       │   │   │
│       │   │   ├── builder/                 # Custom form builder
│       │   │   │   ├── FormBuilderCanvas.tsx
│       │   │   │   ├── QuestionPalette.tsx
│       │   │   │   ├── QuestionEditor.tsx
│       │   │   │   └── SectionEditor.tsx
│       │   │   │
│       │   │   └── CampaignStatusChip.tsx
│       │   │
│       │   └── reports/
│       │       ├── ReportPreview.tsx
│       │       └── ReportDownloadButton.tsx
│       │
│       ├── hooks/
│       │   ├── useAuth.ts
│       │   ├── usePermissions.ts
│       │   ├── usePagination.ts
│       │   └── useDebounce.ts
│       │
│       ├── types/
│       │   ├── index.ts
│       │   ├── auth.types.ts
│       │   ├── campaign.types.ts
│       │   ├── feedback.types.ts
│       │   ├── analytics.types.ts
│       │   └── report.types.ts
│       │
│       ├── utils/
│       │   ├── formatters.ts
│       │   ├── validators.ts
│       │   └── constants.ts
│       │
│       └── theme/
│           ├── theme.ts                     # MUI theme config
│           └── palette.ts
│
│
└── nginx/
    ├── nginx.conf
    └── ssl/
        ├── cert.pem
        └── key.pem
```

---

## Key Architecture Decisions

| Decision | Rationale |
|---|---|
| **Beanie ODM** | Async MongoDB access, Pydantic integration, type safety |
| **RTK Query** | Built-in caching, auto-refetch, eliminates manual fetch boilerplate |
| **Celery + Redis** | Async email sending at scale, scheduled reminders |
| **WeasyPrint** | HTML→PDF conversion, CSS-stylable NBA/NAAC report templates |
| **Module-per-feedback** | Clean separation, each module independently testable and extensible |
| **Token-per-respondent** | Enforces one-time submission without requiring respondent login |
| **Denormalized stats** | `stats` field on campaigns updated on each response — avoids expensive COUNT queries |

---

*End of Folder Structure — Version 1.0*
