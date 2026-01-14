# Fix API Registration Plan

## Issue Analysis
The frontend is getting 400 Bad Request and 422 Unprocessable Entity errors when trying to register. This indicates:
1. Validation errors from the backend
2. Possible mismatch between frontend API types and backend response format

## Root Causes Identified

### 1. Frontend Type Mismatch
- **Backend `TokenResponse`** has: `access_token`, `refresh_token`, `token_type`, `expires_in`, `user`
- **Frontend `TokenResponse`** only has: `access_token`, `refresh_token`, `token_type`
- This causes JSON parsing issues when the backend returns the full response

### 2. Missing Error Logging
- No detailed error logging to identify validation failures

## Fixes Implemented

### Fix 1: Update Frontend API Types ✅
- Updated `TokenResponse` interface in `types/api.ts` to include `expires_in` and `user`

### Fix 2: Update API Service ✅
- Updated `api.ts` to properly handle the full `TokenResponse` format
- Added proper error logging for debugging
- Added better 422 error handling

### Fix 3: Update AuthContext ✅
- Updated `AuthContext.tsx` to use the `user` field from the registration response directly
- Added fallback to refreshUser if user data is not in response

## Files Modified
1. `fronted/src/types/api.ts` - Updated `TokenResponse` interface
2. `fronted/src/lib/api.ts` - Updated registration method with logging and better error handling
3. `fronted/src/contexts/AuthContext.tsx` - Updated signUp to use user from response

## Status
- [x] Update TokenResponse type in api.ts
- [x] Update api.ts registration method with logging
- [x] Update AuthContext signUp method
- [ ] Test the fix

## Next Steps
If the issue persists after these changes:
1. Check browser console for validation error details (now logged)
2. Verify password is at least 8 characters
3. Verify email format is valid
4. Verify full_name is at least 2 characters

