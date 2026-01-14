// API Types for the frontend

// Auth Types
export interface User {
  id: string;
  email: string;
  full_name: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user?: UserResponse;
}

export interface UserLogin {
  email: string;
  password: string;
}

export interface UserRegister {
  email: string;
  password: string;
  full_name: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: 'user' | 'admin';
  is_active: boolean;
  created_at: string;
  last_login?: string;
}

// Screening Types
export interface ScreeningRequest {
  resume_text: string;
  job_description: string;
}

export interface ScreeningResponse {
  final_score: number;
  shortlist: boolean;
  decision: 'Accept' | 'Reject' | 'Pending' | 'accept' | 'reject' | 'pending';
  reasoning: string[];
  skill_match_score: number;
  experience_score: number;
  project_score: number;
  bias_detected: boolean;
  matched_skills: string[];
  missing_skills: string[];
  explanation: string;
}

export interface ScreeningRecord {
  id: string;
  user_id?: string;
  resume_text: string;
  job_description: string;
  overall_score: number;
  skill_match_score: number;
  experience_score: number;
  matched_skills: string[];
  missing_skills: string[];
  ai_explanation: string;
  decision: 'accept' | 'reject' | 'pending';
  created_at: string;
}

// History Types
export interface ScreeningHistoryResponse {
  id: string;
  user_id: string;
  job_description: string;
  resume_text_hash: string;
  final_score: number;
  shortlist: boolean;
  decision: string;
  matched_skills: string[];
  missing_skills: string[];
  created_at: string;
}

export interface UserHistoryResponse {
  user: UserResponse;
  total_screenings: number;
  screenings: ScreeningHistoryResponse[];
}

// Error Types
export interface ApiError {
  detail?: string;
  status_code?: number;
  message?: string;
  errors?: Record<string, string[]>;
}

// Auth Error Response
export interface AuthErrorResponse {
  detail?: string;
}

