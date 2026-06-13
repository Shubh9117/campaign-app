/// <reference types="vite/client" />

// User types
export enum UserRole {
  SUPER_ADMIN = 'super_admin',
  INSTITUTION_ADMIN = 'institution_admin',
  IQAC = 'iqac',
  HOD = 'hod',
  FACULTY = 'faculty',
  STUDENT = 'student',
  ALUMNI = 'alumni',
  EXTERNAL = 'external',
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  institution_id: string;
  department_id?: string;
  is_active: boolean;
  created_at: string;
}

// Campaign types
export enum CampaignStatus {
  DRAFT = 'draft',
  SCHEDULED = 'scheduled',
  ACTIVE = 'active',
  PAUSED = 'paused',
  CLOSED = 'closed',
  ARCHIVED = 'archived',
}

export enum FeedbackType {
  COURSE_EXIT = 'course_exit',
  PROGRAM_EXIT = 'program_exit',
  ALUMNI = 'alumni',
  EMPLOYER = 'employer',
  PARENT = 'parent',
  FACULTY_SELF = 'faculty_self',
  PEER_REVIEW = 'peer_review',
  STUDENT_SATISFACTION = 'student_satisfaction',
  CURRICULUM_REVIEW = 'curriculum_review',
  EVENT = 'event',
  INFRASTRUCTURE = 'infrastructure',
  LIBRARY = 'library',
  ICT = 'ict',
  PLACEMENT = 'placement',
  MENTORING = 'mentoring',
  INTERNSHIP = 'internship',
}

export interface CampaignStats {
  total_tokens: number;
  submitted: number;
  pending: number;
  expired: number;
  response_rate: number;
}

export interface Campaign {
  id: string;
  title: string;
  feedback_type: FeedbackType;
  status: CampaignStatus;
  stats: CampaignStats;
  academic_year: string;
  semester?: number;
  subject_id?: string;
  program_id?: string;
  template_id?: string;
  close_date?: string;
  created_at: string;
  updated_at: string;
  institution_id: string;
  created_by: string;
}

// Template types
export enum QuestionType {
  RATING_SCALE = 'rating_scale',
  LIKERT = 'likert',
  MCQ_SINGLE = 'mcq_single',
  MCQ_MULTIPLE = 'mcq_multiple',
  TEXT_SHORT = 'text_short',
  TEXT_LONG = 'text_long',
  YES_NO = 'yes_no',
  MATRIX_RATING = 'matrix_rating',
  DROPDOWN = 'dropdown',
  RANKING = 'ranking',
  DATE = 'date',
  NUMBER = 'number',
}

export interface QuestionOption {
  value: string;
  label: string;
}

export interface MatrixRow {
  id: string;
  text: string;
}

export interface Question {
  question_id: string;
  type: QuestionType;
  text: string;
  description?: string;
  scale?: number;
  options?: QuestionOption[];
  matrix_rows?: MatrixRow[];
  is_required: boolean;
  is_co_mapped: boolean;
  co_id?: string;
  is_po_mapped: boolean;
  po_id?: string;
  order: number;
  conditional_logic?: ConditionalLogic;
}

export interface ConditionalLogic {
  show_if?: {
    question_id: string;
    operator: 'equals' | 'not_equals' | 'contains';
    value: string;
  };
}

export interface Section {
  section_id: string;
  title: string;
  description?: string;
  order: number;
  questions: Question[];
}

export interface TemplateSettings {
  allow_anonymous: boolean;
  allow_multiple_submissions: boolean;
  show_progress_bar: boolean;
  randomize_questions: boolean;
  token_expiry_days: number;
  reminder_days: number[];
  thank_you_message: string;
}

export interface Template {
  id: string;
  name: string;
  description?: string;
  feedback_type: FeedbackType;
  sections: Section[];
  settings: TemplateSettings;
  is_system: boolean;
  is_active: boolean;
  question_count: number;
  created_at: string;
  updated_at: string;
}

// Attainment types
export interface COAttainment {
  co_id: string;
  co_code: string;
  description: string;
  avg_score: number;
  attainment_pct: number;
  target: number;
  is_attained: boolean;
  response_count: number;
}

export interface POAttainment {
  po_id: string;
  po_code: string;
  po_title: string;
  indirect_attainment: number;
  direct_attainment: number;
  final_attainment: number;
  target: number;
  is_attained: boolean;
}

// Dashboard types
export interface DashboardStats {
  total_campaigns: number;
  active_campaigns: number;
  total_responses: number;
  avg_response_rate: number;
  attained_pos: number;
  total_pos: number;
  avg_co_attainment: number;
}

export interface FeedbackTypeSummary {
  feedback_type: FeedbackType;
  campaign_count: number;
  response_count: number;
  avg_response_rate: number;
}

export interface RecentCampaign {
  id: string;
  title: string;
  feedback_type: FeedbackType;
  status: CampaignStatus;
  response_rate: number;
  created_at: string;
}

// Token types
export interface FeedbackToken {
  token_id: string;
  token: string;
  respondent_email?: string;
  respondent_name?: string;
  status: 'pending' | 'submitted' | 'expired';
  submitted_at?: string;
  expires_at: string;
}

// Response types
export interface FeedbackAnswer {
  question_id: string;
  value: string | string[] | number | Record<string, number>;
}

export interface FeedbackResponse {
  id: string;
  token_id: string;
  campaign_id: string;
  answers: FeedbackAnswer[];
  submitted_at: string;
  respondent_name?: string;
  respondent_email?: string;
}

// Report types
export interface ReportHistory {
  id: string;
  report_type: string;
  generated_at: string;
  file_url?: string;
  status: 'generating' | 'ready' | 'failed';
  parameters: Record<string, unknown>;
}

// Custom form types
export interface CustomForm {
  id: string;
  name: string;
  description?: string;
  sections: Section[];
  settings: TemplateSettings;
  status: 'draft' | 'published';
  question_count: number;
  created_at: string;
  updated_at: string;
}

// AI Insights types
export interface AIInsight {
  id: string;
  campaign_id: string;
  summary: string;
  key_findings: string[];
  recommendations: string[];
  sentiment_score: number;
  generated_at: string;
}

// Analytics types
export interface TrendDataPoint {
  year: string;
  value: number;
  po_code?: string;
}

export interface TrendData {
  po_code: string;
  po_title: string;
  data: TrendDataPoint[];
}

export interface GapAnalysisItem {
  id: string;
  code: string;
  title: string;
  current: number;
  target: number;
  gap: number;
  type: 'CO' | 'PO';
}

// API types
export interface PaginationMeta {
  page: number;
  per_page: number;
  total: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface APIResponse<T> {
  success: boolean;
  data: T;
  message?: string;
  meta?: PaginationMeta;
}

export interface ListResponse<T> {
  items: T[];
  meta: PaginationMeta;
}

// Auth types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginResponse {
  user: User;
  tokens: AuthTokens;
}

// Filter types
export interface CampaignFilters {
  feedback_type?: FeedbackType;
  status?: CampaignStatus;
  academic_year?: string;
  search?: string;
  page?: number;
  per_page?: number;
}

// Subject/Program types
export interface Subject {
  id: string;
  code: string;
  name: string;
  department_id: string;
  program_id: string;
  semester: number;
}

export interface Program {
  id: string;
  code: string;
  name: string;
  department_id: string;
  duration_years: number;
}

export interface Department {
  id: string;
  name: string;
  code: string;
  institution_id: string;
}

// Respondent config
export interface RespondentConfig {
  type: 'email_list' | 'csv_upload' | 'auto_enroll' | 'open_link';
  emails?: string[];
  csv_file?: string;
  send_immediately: boolean;
  send_date?: string;
}
