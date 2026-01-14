/*
  # Resume Screening System Database Schema
  
  1. New Tables
    - `profiles`
      - `id` (uuid, references auth.users, primary key)
      - `full_name` (text)
      - `avatar_url` (text, nullable)
      - `created_at` (timestamptz)
      - `updated_at` (timestamptz)
    
    - `screening_history`
      - `id` (uuid, primary key)
      - `user_id` (uuid, references profiles, nullable for guest screenings)
      - `resume_text` (text)
      - `job_description` (text)
      - `overall_score` (integer, 0-100)
      - `skill_match_score` (integer, 0-100)
      - `experience_score` (integer, 0-100)
      - `matched_skills` (jsonb, array of matched skills)
      - `missing_skills` (jsonb, array of missing skills)
      - `ai_explanation` (text)
      - `decision` (text, 'accept' or 'reject')
      - `created_at` (timestamptz)
  
  2. Security
    - Enable RLS on all tables
    - Users can read and update their own profile
    - Users can read their own screening history
    - Users can create screening history records
    - Users can delete their own screening history
*/

-- Create profiles table
CREATE TABLE IF NOT EXISTS profiles (
  id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  full_name text NOT NULL DEFAULT '',
  avatar_url text,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- Create screening_history table
CREATE TABLE IF NOT EXISTS screening_history (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES profiles(id) ON DELETE CASCADE,
  resume_text text NOT NULL DEFAULT '',
  job_description text NOT NULL DEFAULT '',
  overall_score integer NOT NULL DEFAULT 0,
  skill_match_score integer NOT NULL DEFAULT 0,
  experience_score integer NOT NULL DEFAULT 0,
  matched_skills jsonb DEFAULT '[]'::jsonb,
  missing_skills jsonb DEFAULT '[]'::jsonb,
  ai_explanation text NOT NULL DEFAULT '',
  decision text NOT NULL DEFAULT 'pending',
  created_at timestamptz DEFAULT now()
);

-- Enable RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE screening_history ENABLE ROW LEVEL SECURITY;

-- Profiles policies
CREATE POLICY "Users can view own profile"
  ON profiles FOR SELECT
  TO authenticated
  USING (auth.uid() = id);

CREATE POLICY "Users can update own profile"
  ON profiles FOR UPDATE
  TO authenticated
  USING (auth.uid() = id)
  WITH CHECK (auth.uid() = id);

CREATE POLICY "Users can insert own profile"
  ON profiles FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = id);

-- Screening history policies
CREATE POLICY "Users can view own screening history"
  ON screening_history FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert screening history"
  ON screening_history FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete own screening history"
  ON screening_history FOR DELETE
  TO authenticated
  USING (auth.uid() = user_id);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Add trigger to profiles table
DROP TRIGGER IF EXISTS update_profiles_updated_at ON profiles;
CREATE TRIGGER update_profiles_updated_at
  BEFORE UPDATE ON profiles
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS screening_history_user_id_idx ON screening_history(user_id);
CREATE INDEX IF NOT EXISTS screening_history_created_at_idx ON screening_history(created_at DESC);