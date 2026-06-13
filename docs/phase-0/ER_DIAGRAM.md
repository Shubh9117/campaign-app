# Entity Relationship Diagram
## AccrediFlow — MongoDB Document Relationships

---

## 1. Core Entity Relationships (Mermaid ERD)

```mermaid
erDiagram
    INSTITUTION ||--o{ DEPARTMENT : has
    INSTITUTION ||--o{ SYSTEM_CONFIG : configures
    
    DEPARTMENT ||--o{ PROGRAM : offers
    DEPARTMENT ||--o{ SUBJECT : owns
    DEPARTMENT ||--o{ USER : employs
    
    PROGRAM ||--o{ PROGRAM_OUTCOME : defines
    PROGRAM ||--o{ PROGRAM_SPECIFIC_OUTCOME : defines
    PROGRAM ||--o{ SUBJECT : includes
    
    SUBJECT ||--o{ COURSE_OUTCOME : has
    COURSE_OUTCOME }o--o{ PROGRAM_OUTCOME : maps_to
    COURSE_OUTCOME }o--o{ PROGRAM_SPECIFIC_OUTCOME : maps_to
    
    USER ||--o{ FEEDBACK_CAMPAIGN : creates
    FEEDBACK_TEMPLATE ||--o{ FEEDBACK_CAMPAIGN : instantiates
    
    FEEDBACK_CAMPAIGN ||--o{ FEEDBACK_TOKEN : generates
    FEEDBACK_CAMPAIGN ||--o{ FEEDBACK_RESPONSE : collects
    FEEDBACK_CAMPAIGN ||--o{ EMAIL_CAMPAIGN : triggers
    
    FEEDBACK_TOKEN ||--|| FEEDBACK_RESPONSE : authorizes
    USER ||--o{ FEEDBACK_TOKEN : assigned
    
    FEEDBACK_RESPONSE ||--o{ RESPONSE_ANSWER : contains
    RESPONSE_ANSWER }o--o| COURSE_OUTCOME : rates
    RESPONSE_ANSWER }o--o| PROGRAM_OUTCOME : rates
    RESPONSE_ANSWER }o--o| PROGRAM_SPECIFIC_OUTCOME : rates
    
    FEEDBACK_CAMPAIGN ||--o{ ATTAINMENT_RECORD : produces
    SUBJECT ||--o{ ATTAINMENT_RECORD : tracked_in
    PROGRAM ||--o{ ATTAINMENT_RECORD : tracked_in
```

---

## 2. Detailed Relationship Map

```
INSTITUTION (1)
    │
    ├──── (M) DEPARTMENT
    │          │
    │          ├──── (M) PROGRAM
    │          │          │
    │          │          ├──── (M) PROGRAM_OUTCOME (PO1-PO12)
    │          │          ├──── (M) PROGRAM_SPECIFIC_OUTCOME (PSO1-PSO3)
    │          │          └──── (M) SUBJECT
    │          │                    │
    │          │                    └──── (M) COURSE_OUTCOME
    │          │                               │
    │          │                               └──── CO_PO_MAPPING (weights)
    │          │
    │          ├──── (M) USER (Faculty, Students, etc.)
    │          │
    │          └──── (M) FEEDBACK_CAMPAIGN
    │                    │
    │                    ├──── [ref] FEEDBACK_TEMPLATE
    │                    ├──── [ref] SUBJECT (for CO campaigns)
    │                    ├──── [ref] PROGRAM (for PO/PSO campaigns)
    │                    │
    │                    ├──── (M) FEEDBACK_TOKEN
    │                    │          │
    │                    │          ├──── [ref] USER (respondent)
    │                    │          └──── (1) FEEDBACK_RESPONSE
    │                    │                    │
    │                    │                    └──── (M) ANSWER (embedded)
    │                    │                              ├──── [ref] COURSE_OUTCOME
    │                    │                              ├──── [ref] PROGRAM_OUTCOME
    │                    │                              └──── [ref] PSO
    │                    │
    │                    └──── (M) EMAIL_CAMPAIGN
    │                               └──── (M) EMAIL_LOG
    │
    ├──── (M) ATTAINMENT_RECORD
    │          ├──── [ref] PROGRAM
    │          ├──── [ref] SUBJECT
    │          └──── CO_ATTAINMENT[] + PO_ATTAINMENT[] (embedded)
    │
    └──── (1) SYSTEM_CONFIG
```

---

## 3. Cardinality Rules

| Relationship | Cardinality | Notes |
|---|---|---|
| Institution → Department | 1:N | One institution, many departments |
| Department → Program | 1:N | One dept, many programs |
| Program → PO | 1:N | One program, up to 12 POs (NBA) + custom |
| Program → PSO | 1:N | One program, 2-4 PSOs typically |
| Subject → CO | 1:N | One subject, typically 5-7 COs |
| CO → PO (mapping) | M:N | Each CO maps to multiple POs with correlation weights |
| Template → Campaign | 1:N | One template can be used for many campaigns |
| Campaign → Token | 1:N | One token per respondent |
| Token → Response | 1:1 | One-time submission enforced |
| Campaign → Attainment | 1:1 (per academic year) | One attainment record per campaign period |

---

## 4. MongoDB Document Embedding Strategy

### Embedded (same document):
```
feedback_campaign {
  resolved_sections: [...]    ← Sections/questions embedded (snapshot)
  stats: { ... }              ← Computed stats embedded (denormalized)
  respondent_config: { ... }  ← Config embedded
}

feedback_response {
  answers: [...]              ← All answers embedded
  co_scores: [...]            ← Pre-computed scores embedded
  po_scores: [...]            ← Pre-computed scores embedded
}

feedback_template {
  sections: [                 ← Sections + questions fully embedded
    questions: [...]
  ]
}

attainment_record {
  co_attainments: [...]       ← All CO results embedded
  po_attainments: [...]       ← All PO results embedded
}
```

### Referenced (foreign key):
```
feedback_campaign → template_id      (ObjectId ref to feedback_templates)
feedback_campaign → subject_id       (ObjectId ref to subjects)
feedback_campaign → program_id       (ObjectId ref to programs)
feedback_campaign → created_by       (ObjectId ref to users)
feedback_token    → campaign_id      (ObjectId ref to feedback_campaigns)
feedback_token    → respondent_id    (ObjectId ref to users)
feedback_response → campaign_id      (ObjectId ref to feedback_campaigns)
feedback_response → token_id         (ObjectId ref to feedback_tokens)
response.answer   → co_id            (ObjectId ref to course_outcomes)
response.answer   → po_id            (ObjectId ref to program_outcomes)
```

---

## 5. Aggregation Query Patterns

### CO Attainment Query
```javascript
db.feedback_responses.aggregate([
  { $match: { campaign_id: campaign_id } },
  { $unwind: "$co_scores" },
  {
    $group: {
      _id: "$co_scores.co_id",
      avg_score: { $avg: "$co_scores.score" },
      max_score: { $first: "$co_scores.max_score" },
      response_count: { $sum: 1 }
    }
  },
  {
    $project: {
      co_id: "$_id",
      attainment_pct: {
        $multiply: [
          { $divide: ["$avg_score", "$max_score"] },
          100
        ]
      }
    }
  }
])
```

### Response Rate Query
```javascript
db.feedback_tokens.aggregate([
  { $match: { campaign_id: campaign_id } },
  {
    $group: {
      _id: null,
      total: { $sum: 1 },
      submitted: {
        $sum: { $cond: [{ $eq: ["$status", "submitted"] }, 1, 0] }
      }
    }
  },
  {
    $project: {
      response_rate: {
        $multiply: [{ $divide: ["$submitted", "$total"] }, 100]
      }
    }
  }
])
```

---

*End of ER Diagram — Version 1.0*
