import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

if (!supabaseUrl || !supabaseAnonKey) {
  throw new Error('Missing Supabase environment variables');
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey);

export interface Profile {
  id: string;
  full_name: string;
  avatar_url?: string;
  created_at: string;
  updated_at: string;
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
