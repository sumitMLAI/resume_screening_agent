# Fix UI to Match Backend Response

## Issue
Backend returns detailed response with fields like `reasoning`, `project_score`, `bias_detected`, `shortlist`, but UI doesn't display them.

## Backend Response Format
```json
{
  "final_score": 0.88,
  "shortlist": true,
  "decision": "Accept",
  "reasoning": [
    "Strong skill match (85%)",
    "Good experience level (3.0 years)",
    "Domain relevance: DomainRelevance.HIGH",
    "Relevant project experience with ImpactLevel.HIGH impact"
  ],
  "skill_match_score": 85,
  "experience_score": 90,
  "project_score": 90,
  "bias_detected": false,
  "matched_skills": [...],
  "missing_skills": [...]
}
```

## Tasks

### Step 1: Update API Types
- [x] Update `fronted/src/types/api.ts` - Add missing fields to `ScreeningResponse` interface

### Step 2: Update ScreenResume
- [x] Update `fronted/src/pages/ScreenResume.tsx` - Map all fields from backend response

### Step 3: Update Results UI
- [x] Update `fronted/src/pages/Results.tsx`:
  - Add project score card
  - Show reasoning/reasons for the decision
  - Show bias detection status
  - Fix decision display
  - Handle uppercase/lowercase decision values

## Changes Made

### 1. fronted/src/types/api.ts
- Added `reasoning: string[]`
- Added `skill_match_score: number`
- Added `experience_score: number`
- Added `project_score: number`
- Added `bias_detected: boolean`
- Added `shortlist: boolean`
- Updated `decision` to support both uppercase and lowercase values

### 2. fronted/src/pages/ScreenResume.tsx
- Updated mapping to convert `final_score` from 0.88 to 88
- Added mapping for `shortlist`, `decision`, `reasoning`
- Added mapping for `project_score`, `bias_detected`
- Used direct values from backend instead of calculating

### 3. fronted/src/pages/Results.tsx
- Added `shortlist`, `project_score`, `reasoning`, `bias_detected` to interface
- Added Project Score card with green styling
- Added AI Reasoning section displaying all reasoning items
- Added "Shortlisted" badge when `shortlist: true`
- Added "Bias Detected" warning badge when `bias_detected: true`
- Fixed decision badge to show actual decision text (Accept/Reject)
- Normalized decision values for comparison (handles both uppercase/lowercase)
- Added Shield and Zap icons for bias detection and shortlist indicators

