# Database Design
## AccrediFlow — MongoDB Collections & Schema Design
**Version:** 1.0 | **Database:** MongoDB 6.0

---

## 1. Design Principles

1. **Embed vs Reference:** Embed for 1:few static sub-documents; reference for 1:many dynamic collections
2. **Denormalize for reads:** Store computed values (avg_score, attainment%) alongside raw data
3. **Index strategy:** Compound indexes on (department_id + academic_year + status) for common queries
4. **Audit fields:** Every document has `created_at`, `updated_at`, `created_by`, `updated_by`
5. **Soft deletes:** `is_deleted: bool` field; never hard delete accreditation data

---

## 2. Collections Overview

```
accredflow_db/
├── users                      # All system users
├── departments                # Academic departments
├── programs                   # Academic programs (B.Tech, MBA etc.)
├── subjects                   # Subject/Course master
├── course_outcomes            # CO definitions per subject
├── program_outcomes           # PO definitions per program
├── program_specific_outcomes  # PSO definitions per program
├── co_po_mapping              # CO-PO correlation matrix
├── feedback_templates         # Reusable form templates
├── feedback_campaigns         # Each feedback cycle instance
├── feedback_tokens            # One-per-respondent secure tokens
├── feedback_responses         # Submitted responses
├── question_bank              # Reusable question repository
├── email_campaigns            # Email distribution records
├── email_logs                 # Individual email delivery logs
├── attainment_records         # Computed attainment (CO/PO/PSO)
├── report_cache               # Generated report metadata
├── ai_insights_cache          # AI analysis cache
├── audit_logs                 # Admin action audit trail
└── system_config              # Institution-level configuration
```

---

## 3. Collection Schemas

### 3.1 users

```javascript
{
  _id: ObjectId,
  
  // Identity
  email: String,              // Unique, indexed
  password_hash: String,      // bcrypt hash
  full_name: String,
  employee_id: String,        // For faculty/staff
  roll_number: String,        // For students
  
  // Role & Access
  role: String,               // ENUM: super_admin|institution_admin|iqac|hod|faculty|student|alumni|external
  permissions: [String],      // Additional specific permissions
  
  // Organization
  institution_id: ObjectId,
  department_id: ObjectId,    // Ref: departments
  program_id: ObjectId,       // Ref: programs (for students)
  
  // Profile
  phone: String,
  designation: String,
  profile_image_url: String,
  
  // External Respondent (for alumni, recruiter, parent)
  respondent_type: String,    // alumni|recruiter|parent|external
  external_metadata: {
    company_name: String,     // For recruiters
    graduation_year: String,  // For alumni
    student_id: ObjectId,     // For parents (ref to student)
    mou_id: ObjectId          // For recruiter linked to MOU
  },
  
  // Status
  is_active: Boolean,
  is_deleted: Boolean,
  email_verified: Boolean,
  last_login: Date,
  login_count: Number,
  
  // Audit
  created_at: Date,
  updated_at: Date,
  created_by: ObjectId
}

// Indexes:
// { email: 1 } unique
// { department_id: 1, role: 1 }
// { institution_id: 1, role: 1 }
```

### 3.2 departments

```javascript
{
  _id: ObjectId,
  institution_id: ObjectId,
  name: String,               // "Computer Science & Engineering"
  code: String,               // "CSE"
  short_name: String,         // "CS"
  hod_id: ObjectId,           // Ref: users
  programs: [ObjectId],       // Ref: programs[]
  
  accreditation: {
    nba_status: String,       // applied|accredited|expired
    naac_grade: String,
    last_accreditation_year: Number,
    next_renewal_year: Number
  },
  
  contact_email: String,
  is_active: Boolean,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}
```

### 3.3 programs

```javascript
{
  _id: ObjectId,
  department_id: ObjectId,
  institution_id: ObjectId,
  
  name: String,               // "Bachelor of Technology in CSE"
  short_name: String,         // "B.Tech CSE"
  code: String,               // "BTCSE"
  level: String,              // UG|PG|PhD|Diploma
  duration_years: Number,     // 4
  
  program_vision: String,
  program_mission: [String],  // Array of mission statements
  
  pos: [ObjectId],            // Ref: program_outcomes
  psos: [ObjectId],           // Ref: program_specific_outcomes
  
  nba_category: String,       // Tier1|Tier2
  accreditation_year: Number,
  
  is_active: Boolean,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}
```

### 3.4 subjects

```javascript
{
  _id: ObjectId,
  program_id: ObjectId,
  department_id: ObjectId,
  institution_id: ObjectId,
  
  subject_code: String,       // "CS6001"
  name: String,               // "Machine Learning"
  credits: Number,
  
  semester: Number,           // 1-8
  year: Number,               // 1-4
  subject_type: String,       // core|elective|lab|project
  
  // Academic year specific
  academic_year: String,      // "2025-26"
  section: String,
  faculty_id: ObjectId,       // Assigned faculty
  
  cos: [ObjectId],            // Ref: course_outcomes
  
  is_active: Boolean,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}

// Indexes:
// { program_id: 1, academic_year: 1, semester: 1 }
// { faculty_id: 1, academic_year: 1 }
```

### 3.5 course_outcomes

```javascript
{
  _id: ObjectId,
  subject_id: ObjectId,       // Ref: subjects
  department_id: ObjectId,
  institution_id: ObjectId,
  
  co_code: String,            // "CO1", "CO2"
  co_number: Number,          // 1, 2, 3...
  description: String,        // Full CO statement
  bloom_level: String,        // Remember|Understand|Apply|Analyze|Evaluate|Create
  
  // CO-PO Mapping
  po_mapping: [
    {
      po_id: ObjectId,        // Ref: program_outcomes
      correlation: Number     // 1=Low, 2=Medium, 3=High
    }
  ],
  pso_mapping: [
    {
      pso_id: ObjectId,
      correlation: Number
    }
  ],
  
  is_active: Boolean,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}

// Indexes:
// { subject_id: 1 }
// { department_id: 1 }
```

### 3.6 program_outcomes

```javascript
{
  _id: ObjectId,
  program_id: ObjectId,
  institution_id: ObjectId,
  
  po_code: String,            // "PO1"
  po_number: Number,          // 1
  title: String,              // "Engineering Knowledge"
  description: String,        // Full PO description
  
  // NBA standard POs for engineering
  is_nba_standard: Boolean,   // True for PO1-PO12
  
  target_attainment: Number,  // Institution target (e.g., 60)
  
  is_active: Boolean,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}
```

### 3.7 program_specific_outcomes

```javascript
{
  _id: ObjectId,
  program_id: ObjectId,
  institution_id: ObjectId,
  
  pso_code: String,           // "PSO1"
  pso_number: Number,
  title: String,
  description: String,
  
  target_attainment: Number,
  
  is_active: Boolean,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}
```

### 3.8 feedback_templates

```javascript
{
  _id: ObjectId,
  institution_id: ObjectId,
  department_id: ObjectId,    // null = institution-wide template
  
  name: String,               // "CO Feedback - Standard Template"
  description: String,
  feedback_type: String,      // ENUM: co_feedback|po_feedback|pso_feedback|
                              //       alumni_feedback|recruiter_feedback|parent_feedback|
                              //       faculty_feedback|exit_survey|curriculum_feedback|
                              //       event_feedback|infrastructure_feedback|library_feedback|
                              //       ict_feedback|placement_feedback|mentoring_feedback|custom
  
  sections: [
    {
      section_id: String,     // UUID
      order: Number,
      title: String,
      description: String,
      is_co_section: Boolean, // Dynamic CO questions section
      is_po_section: Boolean, // Dynamic PO questions section
      
      questions: [
        {
          question_id: String, // UUID
          order: Number,
          type: String,        // ENUM: rating_scale|likert|mcq_single|mcq_multiple|
                               //       text_short|text_long|yes_no|matrix_rating|dropdown|date
          text: String,
          help_text: String,
          is_required: Boolean,
          
          // For rating_scale
          scale: {
            min: Number,      // 1
            max: Number,      // 5 or 10
            step: Number,     // 1
            labels: [String]  // ["Poor", ..., "Excellent"]
          },
          
          // For MCQ
          options: [
            {
              option_id: String,
              text: String,
              value: String
            }
          ],
          
          // For matrix_rating
          matrix_rows: [String],    // Row labels
          matrix_columns: [String], // Column labels
          
          // CO/PO mapping reference
          is_co_mapped: Boolean,    // This question represents a CO
          co_id: ObjectId,          // Set dynamically during campaign creation
          is_po_mapped: Boolean,
          po_id: ObjectId,
          
          // Conditional display
          show_if: {
            question_id: String,
            value: String
          }
        }
      ]
    }
  ],
  
  settings: {
    allow_anonymous: Boolean,
    show_progress_bar: Boolean,
    one_time_submission: Boolean,
    token_expiry_days: Number,      // 30
    send_confirmation_email: Boolean,
    enable_reminders: Boolean,
    reminder_days: [Number],        // [3, 7, 14]
    min_responses_for_report: Number // 10
  },
  
  is_system_template: Boolean,      // Provided by AccrediFlow, not editable
  is_active: Boolean,
  is_deleted: Boolean,
  created_by: ObjectId,
  created_at: Date,
  updated_at: Date
}
```

### 3.9 feedback_campaigns

```javascript
{
  _id: ObjectId,
  institution_id: ObjectId,
  department_id: ObjectId,
  
  // Campaign Identity
  title: String,              // "CO Feedback - CS6001 - ODD 2025-26"
  description: String,
  feedback_type: String,      // Same ENUM as template
  template_id: ObjectId,      // Ref: feedback_templates
  
  // Academic Context
  academic_year: String,      // "2025-26"
  semester: Number,           // 1 or 2
  
  // Subject/Program Link
  subject_id: ObjectId,       // For CO feedback
  program_id: ObjectId,       // For PO/PSO/Alumni/Exit feedback
  event_id: ObjectId,         // For event feedback
  
  // Resolved Questions (snapshot at campaign creation)
  // Includes dynamic CO/PO questions resolved from Academic module
  resolved_sections: [...],   // Same structure as template sections
                              // but with actual CO/PO data embedded
  
  // Target Respondents
  respondent_config: {
    type: String,             // student|alumni|faculty|recruiter|parent|external|mixed
    filter: {
      batch: String,
      section: String,
      graduation_year: String,
      program_id: ObjectId,
      department_id: ObjectId
    },
    total_invited: Number,    // Set after distribution
    manual_respondents: [     // For external respondents
      {
        name: String,
        email: String,
        phone: String,
        metadata: Object
      }
    ]
  },
  
  // Status
  status: String,             // draft|scheduled|active|paused|closed|archived
  
  // Dates
  scheduled_start: Date,
  actual_start: Date,
  close_date: Date,
  actual_close: Date,
  
  // Distribution
  distribution_status: String, // pending|in_progress|completed|failed
  distribution_completed_at: Date,
  
  // Stats (updated in real-time)
  stats: {
    total_invited: Number,
    total_responses: Number,
    response_rate: Number,    // percentage
    last_response_at: Date,
    avg_completion_time_seconds: Number
  },
  
  // Settings override from template
  settings: { ... },
  
  // Notifications
  notification_config: {
    send_initial: Boolean,
    reminders_sent: [Number], // Which reminder days have been sent
    last_reminder_at: Date
  },
  
  created_by: ObjectId,
  is_deleted: Boolean,
  created_at: Date,
  updated_at: Date
}

// Indexes:
// { department_id: 1, feedback_type: 1, academic_year: 1, status: 1 }
// { subject_id: 1, academic_year: 1 }
// { program_id: 1, academic_year: 1 }
// { status: 1, close_date: 1 }  -- for reminder scheduler
```

### 3.10 feedback_tokens

```javascript
{
  _id: ObjectId,
  campaign_id: ObjectId,      // Ref: feedback_campaigns
  institution_id: ObjectId,
  
  // Token
  token: String,              // UUID v4, indexed unique
  
  // Respondent
  respondent_id: ObjectId,    // Ref: users (if internal)
  respondent_type: String,    // student|alumni|faculty|external
  respondent_name: String,    // Denormalized for quick access
  respondent_email: String,
  
  // Status
  status: String,             // pending|sent|opened|submitted|expired|bounced
  
  // Usage tracking
  email_sent_at: Date,
  email_opened_at: Date,
  form_first_opened_at: Date,
  submitted_at: Date,
  submission_ip: String,
  user_agent: String,
  
  // Expiry
  expires_at: Date,
  
  // Reminder tracking
  reminders_sent: [
    {
      sent_at: Date,
      reminder_number: Number  // 1st, 2nd, 3rd reminder
    }
  ],
  
  created_at: Date,
  updated_at: Date
}

// Indexes:
// { token: 1 } unique
// { campaign_id: 1, status: 1 }
// { campaign_id: 1, respondent_email: 1 }
// { expires_at: 1 }  -- for cleanup job
```

### 3.11 feedback_responses

```javascript
{
  _id: ObjectId,
  campaign_id: ObjectId,      // Ref: feedback_campaigns
  token_id: ObjectId,         // Ref: feedback_tokens
  institution_id: ObjectId,
  
  // Respondent (may be anonymized)
  respondent_id: ObjectId,    // null if anonymous
  respondent_type: String,
  is_anonymous: Boolean,
  
  // Submission metadata
  submitted_at: Date,
  submission_ip: String,
  user_agent: String,
  completion_time_seconds: Number,
  
  // Answers
  answers: [
    {
      question_id: String,    // UUID from template
      section_id: String,
      question_type: String,
      
      // The actual answer (type-dependent)
      value_number: Number,   // For rating/likert
      value_string: String,   // For text/mcq
      value_array: [String],  // For mcq_multiple
      value_matrix: [         // For matrix_rating
        { row: String, col: String, value: Number }
      ],
      
      // CO/PO reference (if question is CO/PO mapped)
      co_id: ObjectId,
      po_id: ObjectId,
      pso_id: ObjectId
    }
  ],
  
  // Computed aggregates (stored for performance)
  co_scores: [
    { co_id: ObjectId, score: Number, max_score: Number }
  ],
  po_scores: [
    { po_id: ObjectId, score: Number, max_score: Number }
  ],
  
  // Status
  status: String,             // complete|partial|void
  
  created_at: Date,
  updated_at: Date
}

// Indexes:
// { campaign_id: 1, submitted_at: -1 }
// { campaign_id: 1, respondent_id: 1 }
// { token_id: 1 } unique -- one response per token
```

### 3.12 attainment_records

```javascript
{
  _id: ObjectId,
  institution_id: ObjectId,
  department_id: ObjectId,
  program_id: ObjectId,
  
  // Context
  academic_year: String,
  semester: Number,
  
  // Type
  attainment_type: String,    // co|po|pso
  
  // For CO attainment
  subject_id: ObjectId,
  co_attainments: [
    {
      co_id: ObjectId,
      co_code: String,
      
      // Direct attainment (from marks)
      direct_attainment: Number,
      direct_weight: Number,          // 0.8
      
      // Indirect attainment (from feedback)
      indirect_attainment: Number,
      indirect_weight: Number,        // 0.2
      indirect_campaigns: [ObjectId], // Which campaigns contributed
      
      // Final
      final_attainment: Number,
      target: Number,
      is_attained: Boolean,
      
      calculation_details: Object     // Audit trail of calculation
    }
  ],
  
  // For PO attainment
  po_attainments: [
    {
      po_id: ObjectId,
      po_code: String,
      
      direct_attainment: Number,
      indirect_attainment: Number,
      final_attainment: Number,
      target: Number,
      is_attained: Boolean,
      
      // Sources of indirect attainment
      sources: [
        {
          campaign_id: ObjectId,
          campaign_type: String,    // alumni|student|recruiter etc.
          contribution: Number,
          weight: Number
        }
      ]
    }
  ],
  
  // PSO attainment (similar structure)
  pso_attainments: [ ... ],
  
  // Calculated by / when
  calculated_at: Date,
  calculated_by: String,      // "auto"|user_id
  version: Number,            // Increments on recalculation
  
  created_at: Date,
  updated_at: Date
}

// Indexes:
// { program_id: 1, academic_year: 1, attainment_type: 1 }
// { subject_id: 1, academic_year: 1, semester: 1 }
```

### 3.13 email_campaigns

```javascript
{
  _id: ObjectId,
  feedback_campaign_id: ObjectId,
  institution_id: ObjectId,
  
  type: String,               // initial|reminder_1|reminder_2|reminder_3|thank_you
  
  subject: String,
  body_html: String,
  body_text: String,
  
  // Sending stats
  total_recipients: Number,
  sent: Number,
  delivered: Number,
  opened: Number,
  bounced: Number,
  
  status: String,             // pending|in_progress|completed|failed
  started_at: Date,
  completed_at: Date,
  
  celery_task_id: String,     // Track async task
  
  created_at: Date,
  updated_at: Date
}
```

### 3.14 system_config

```javascript
{
  _id: ObjectId,
  institution_id: ObjectId,
  
  // Attainment settings
  attainment: {
    direct_weight: Number,          // 0.8
    indirect_weight: Number,        // 0.2
    target_percentage: Number,      // 60
    scale_mapping: {
      scale_5_target: Number,       // 3 (out of 5)
      scale_10_target: Number       // 6 (out of 10)
    }
  },
  
  // Email settings
  smtp: {
    host: String,
    port: Number,
    username: String,
    password: String,               // Encrypted
    use_tls: Boolean,
    from_email: String,
    from_name: String
  },
  
  // Token settings
  token: {
    expiry_days_student: Number,    // 30
    expiry_days_alumni: Number,     // 60
    expiry_days_external: Number    // 90
  },
  
  // AI settings
  ai: {
    provider: String,               // openai|gemini|disabled
    api_key: String,                // Encrypted
    model: String,
    max_tokens: Number
  },
  
  // Report settings
  report: {
    institution_name: String,
    institution_logo_url: String,
    institution_address: String,
    report_footer: String,
    nba_accreditation_number: String,
    naac_grade: String
  },
  
  updated_by: ObjectId,
  updated_at: Date
}
```

---

## 4. Indexes Summary

### Performance-Critical Indexes

```javascript
// feedback_campaigns
db.feedback_campaigns.createIndex({ "department_id": 1, "academic_year": 1, "status": 1 })
db.feedback_campaigns.createIndex({ "subject_id": 1, "academic_year": 1 })
db.feedback_campaigns.createIndex({ "status": 1, "close_date": 1 })  // Reminder scheduler

// feedback_tokens
db.feedback_tokens.createIndex({ "token": 1 }, { unique: true })
db.feedback_tokens.createIndex({ "campaign_id": 1, "status": 1 })
db.feedback_tokens.createIndex({ "expires_at": 1 }, { expireAfterSeconds: 0 })  // TTL

// feedback_responses
db.feedback_responses.createIndex({ "campaign_id": 1, "submitted_at": -1 })
db.feedback_responses.createIndex({ "token_id": 1 }, { unique: true })

// attainment_records
db.attainment_records.createIndex({ "program_id": 1, "academic_year": 1 })
db.attainment_records.createIndex({ "subject_id": 1, "academic_year": 1, "semester": 1 })

// users
db.users.createIndex({ "email": 1 }, { unique: true })
db.users.createIndex({ "department_id": 1, "role": 1 })
```

---

## 5. Data Flow Diagram

```
Academic Module
    │
    ├── subjects ──────────────► course_outcomes
    │                                │
    │                                ▼
    └── programs ──► program_outcomes ◄── co_po_mapping
                   └► program_specific_outcomes
                   
Feedback Workflow:
    
feedback_templates
    │
    ▼
feedback_campaigns ──────────────► feedback_tokens (1 per respondent)
    │                                      │
    │                                      ▼
    │                               email_campaigns
    │                                      │
    │                                      ▼ (respondent clicks link)
    └──────────────────────────► feedback_responses
                                           │
                                           ▼
                                   attainment_records
                                           │
                                           ▼
                                   report_cache / ai_insights_cache
```

---

*End of Database Design — Version 1.0*
