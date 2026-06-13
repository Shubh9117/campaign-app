import { FeedbackType, CampaignStatus, UserRole } from '@/types';

export const FEEDBACK_TYPE_LABELS: Record<FeedbackType, string> = {
  [FeedbackType.COURSE_EXIT]: 'Course Exit',
  [FeedbackType.PROGRAM_EXIT]: 'Program Exit',
  [FeedbackType.ALUMNI]: 'Alumni',
  [FeedbackType.EMPLOYER]: 'Employer/Recruiter',
  [FeedbackType.PARENT]: 'Parent',
  [FeedbackType.FACULTY_SELF]: 'Faculty Self',
  [FeedbackType.PEER_REVIEW]: 'Peer Review',
  [FeedbackType.STUDENT_SATISFACTION]: 'Student Satisfaction',
  [FeedbackType.CURRICULUM_REVIEW]: 'Curriculum Review',
  [FeedbackType.EVENT]: 'Event',
  [FeedbackType.INFRASTRUCTURE]: 'Infrastructure',
  [FeedbackType.LIBRARY]: 'Library',
  [FeedbackType.ICT]: 'ICT Facilities',
  [FeedbackType.PLACEMENT]: 'Placement',
  [FeedbackType.MENTORING]: 'Mentoring',
  [FeedbackType.INTERNSHIP]: 'Internship',
};

export const FEEDBACK_TYPE_ICONS: Record<FeedbackType, string> = {
  [FeedbackType.COURSE_EXIT]: 'School',
  [FeedbackType.PROGRAM_EXIT]: 'EmojiEvents',
  [FeedbackType.ALUMNI]: 'People',
  [FeedbackType.EMPLOYER]: 'Business',
  [FeedbackType.PARENT]: 'FamilyRestroom',
  [FeedbackType.FACULTY_SELF]: 'Person',
  [FeedbackType.PEER_REVIEW]: 'Group',
  [FeedbackType.STUDENT_SATISFACTION]: 'Star',
  [FeedbackType.CURRICULUM_REVIEW]: 'MenuBook',
  [FeedbackType.EVENT]: 'Event',
  [FeedbackType.INFRASTRUCTURE]: 'Apartment',
  [FeedbackType.LIBRARY]: 'LocalLibrary',
  [FeedbackType.ICT]: 'Computer',
  [FeedbackType.PLACEMENT]: 'Work',
  [FeedbackType.MENTORING]: 'SupervisorAccount',
  [FeedbackType.INTERNSHIP]: 'Assignment',
};

export const ROLE_LABELS: Record<UserRole, string> = {
  [UserRole.SUPER_ADMIN]: 'Super Admin',
  [UserRole.INSTITUTION_ADMIN]: 'Institution Admin',
  [UserRole.IQAC]: 'IQAC',
  [UserRole.HOD]: 'Head of Department',
  [UserRole.FACULTY]: 'Faculty',
  [UserRole.STUDENT]: 'Student',
  [UserRole.ALUMNI]: 'Alumni',
  [UserRole.EXTERNAL]: 'External',
};

export const CAMPAIGN_STATUS_LABELS: Record<CampaignStatus, string> = {
  [CampaignStatus.DRAFT]: 'Draft',
  [CampaignStatus.SCHEDULED]: 'Scheduled',
  [CampaignStatus.ACTIVE]: 'Active',
  [CampaignStatus.PAUSED]: 'Paused',
  [CampaignStatus.CLOSED]: 'Closed',
  [CampaignStatus.ARCHIVED]: 'Archived',
};

export const QUESTION_TYPE_LABELS: Record<string, string> = {
  rating_scale: 'Rating Scale',
  likert: 'Likert Scale',
  mcq_single: 'Single Choice',
  mcq_multiple: 'Multiple Choice',
  text_short: 'Short Text',
  text_long: 'Long Text',
  yes_no: 'Yes / No',
  matrix_rating: 'Matrix Rating',
  dropdown: 'Dropdown',
  ranking: 'Ranking',
  date: 'Date',
  number: 'Number',
};

export const ACADEMIC_YEARS = [
  '2024-25',
  '2023-24',
  '2022-23',
  '2021-22',
  '2020-21',
];

export const SEMESTERS = [1, 2, 3, 4, 5, 6, 7, 8];

export const NBA_PO_LABELS: Record<string, string> = {
  PO1: 'Engineering Knowledge',
  PO2: 'Problem Analysis',
  PO3: 'Design/Development',
  PO4: 'Investigation',
  PO5: 'Modern Tool Usage',
  PO6: 'Engineer & Society',
  PO7: 'Environment & Sustainability',
  PO8: 'Ethics',
  PO9: 'Individual & Team Work',
  PO10: 'Communication',
  PO11: 'Project Management',
  PO12: 'Life-long Learning',
};

export const ATTAINMENT_TARGET_DEFAULT = 60;

export const SIDEBAR_WIDTH = 240;
export const COLLAPSED_SIDEBAR_WIDTH = 64;
