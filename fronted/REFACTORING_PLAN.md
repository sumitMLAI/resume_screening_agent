# Frontend Refactoring Plan

## Problem
- Frontend uses Supabase which requires environment credentials
- Shows white screen when Supabase is not configured

## Solution
Replace Supabase with direct calls to the backend FastAPI API

## Files to Create/Modify

### 1. Create API Service (`fronted/src/lib/api.ts`)
- HTTP client with JWT token management
- Auth endpoints (login, register, get profile)
- HR screening endpoints
- History endpoints

### 2. Create Types (`fronted/src/types/api.ts`)
- API response types
- Request/response interfaces

### 3. Update AuthContext (`fronted/src/contexts/AuthContext.tsx`)
- Replace Supabase with backend API
- Use localStorage for JWT token storage
- Handle authentication state with backend

### 4. Update Pages
- `Auth.tsx` - Use new API for login/register
- `Dashboard.tsx` - Fetch data from backend
- `ScreenResume.tsx` - Call screening API
- `Results.tsx` - Display results from backend
- `History.tsx` - Show history from backend

### 5. Remove Supabase Dependency
- Delete or comment out `supabase.ts`
- Remove `@supabase/supabase-js` from package.json (optional)

## Backend API Endpoints to Use

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register` | POST | Register new user |
| `/api/auth/login` | POST | Login and get tokens |
| `/api/auth/me` | GET | Get current user profile |
| `/api/auth/refresh` | POST | Refresh access token |
| `/api/hr/screen` | POST | Screen resume (JSON) |
| `/api/hr/screen/pdf` | POST | Screen resume (PDF upload) |
| `/api/history/my-history` | GET | Get user screening history |

## Environment Variables Needed

```
VITE_API_URL=http://localhost:8000
```

## Steps

1. ✅ Create types file
2. ✅ Create API service
3. ✅ Update AuthContext
4. ✅ Test the application

Note: Backend must be running at `http://localhost:8000` for frontend to work.

