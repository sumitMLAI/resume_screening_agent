# History Fix Plan

## Issues Identified
1. **Field mismatch**: Frontend expects `overall_score` but backend returns `final_score`
2. **Missing field**: `shortlist` field is missing from frontend type
3. **Case sensitivity**: Frontend checks `decision === 'accept'` (lowercase) but backend returns `'Accept'` (capitalized)
4. **History limit**: Only 3 records are stored per user (`MAX_HISTORY_PER_USER = 3`)

## Tasks
- [x] 1. Update ScreeningHistoryResponse type in api.ts
- [x] 2. Update History.tsx to use correct field names (final_score instead of overall_score)
- [x] 3. Fix case-insensitive decision comparison in History.tsx
- [x] 4. Increase MAX_HISTORY_PER_USER in history_service.py from 3 to 50
- [x] 5. Fix Dashboard.tsx - update stats calculation to use final_score and case-insensitive decision
- [x] 6. Fix Dashboard.tsx - update recent screenings display to use final_score and case-insensitive decision

## Summary of Changes
1. **fronted/src/types/api.ts**: Added `resume_text_hash`, `final_score`, `shortlist`, and `missing_skills` fields to `ScreeningHistoryResponse`
2. **fronted/src/pages/History.tsx**: 
   - Changed `screening.overall_score%` to `Math.round(screening.final_score * 100)%`
   - Made decision comparison case-insensitive using `screening.decision?.toLowerCase() === 'accept'`
3. **fronted/src/pages/Dashboard.tsx**:
   - Updated stats calculation to use `final_score * 100` instead of `overall_score`
   - Made decision comparison case-insensitive
   - Updated score display and color coding logic
4. **app/services/history_service.py**: Increased `MAX_HISTORY_PER_USER` from 3 to 50

