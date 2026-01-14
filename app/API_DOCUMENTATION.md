# HR Resume Screening System - API Documentation

## Base URL
```
http://localhost:8000
```

## API Endpoints Overview

### 1. Root & Info Endpoints

#### GET /
Root endpoint with API information

**Response:**
```json
{
  "name": "HR Resume Screening System",
  "version": "1.0.0",
  "description": "Enterprise-Grade Multi-Agent AI System for HR Resume Screening with User Management",
  "endpoints": {
    "register": "POST /api/auth/register",
    "login": "POST /api/auth/login",
    "refresh": "POST /api/auth/refresh",
    "forgot_password": "POST /api/auth/forgot-password",
    "reset_password": "POST /api/auth/reset-password",
    "profile": "GET /api/auth/me",
    "my_history": "GET /api/history/my-history",
    "recent_screenings": "GET /api/history/recent",
    "history_count": "GET /api/history/count",
    "screen": "POST /api/hr/screen",
    "screen_authenticated": "POST /api/hr/screen/authenticated",
    "screen_pdf": "POST /api/hr/screen/pdf",
    "screen_pdf_authenticated": "POST /api/hr/screen/pdf/authenticated",
    "screen_mock": "POST /api/hr/screen/mock",
    "test": "POST /api/hr/test",
    "health": "GET /api/hr/health",
    "docs": "GET /docs"
  }
}
```

#### GET /info
Detailed API information

**Response:**
```json
{
  "system": "HR Resume Screening Multi-Agent System",
  "version": "1.0.0",
  "architecture": "Hierarchical Multi-Agent Design",
  "features": {
    "authentication": "JWT-based user authentication",
    "user_management": "User registration, login, and profile management",
    "history_tracking": "Track last 3 screening records per user",
    "password_reset": "Forgot password with email reset links"
  },
  "agents": {
    "parent": "HR Manager - Orchestrates child agents",
    "children": [
      "Skill Matching Agent",
      "Experience Scoring Agent",
      "Project Relevance Agent",
      "Bias Detection Agent"
    ]
  },
  "model": "llama-3.3-70b-versatile",
  "api_provider": "Groq (xAI)",
  "supported_formats": {
    "text": "POST /api/hr/screen",
    "pdf": "POST /api/hr/screen/pdf"
  }
}
```

---

## 2. Authentication Endpoints (`/api/auth`)

### POST /api/auth/register
Register a new user account.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"
}
```

**Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "user",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z",
    "last_login": null
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Email already registered"
}
```

---

### POST /api/auth/login
Authenticate user and return JWT tokens.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "user",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z",
    "last_login": "2024-01-15T11:00:00Z"
  }
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid email or password"
}
```

---

### POST /api/auth/refresh
Refresh access token using refresh token.

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

---

### POST /api/auth/forgot-password
Initiate password reset process.

**Request:**
```json
{
  "email": "user@example.com"
}
```

**Response (200 OK):**
```json
{
  "message": "Password reset link sent to email",
  "success": true
}
```

**Note:** In development mode, the reset token is included in the response.

---

### POST /api/auth/reset-password
Reset user password using reset token.

**Request:**
```json
{
  "token": "reset_token_here",
  "new_password": "newsecurepassword456"
}
```

**Response (200 OK):**
```json
{
  "message": "Password reset successful",
  "success": true
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Invalid or expired reset token"
}
```

---

### GET /api/auth/me
Get current authenticated user's profile.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "last_login": "2024-01-15T11:00:00Z"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired token"
}
```

---

## 3. HR Screening Endpoints (`/api/hr`)

### POST /api/hr/screen
Screen a resume against a job description (text format).

**Headers (Optional):**
```
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "resume_text": "John Doe is a Python developer with 5 years of experience...",
  "job_description": "We are looking for a Senior Python Developer with experience in FastAPI..."
}
```

**Response (200 OK):**
```json
{
  "final_score": 85.5,
  "shortlist": true,
  "decision": "Accept",
  "reasoning": [
    "Excellent Python skills with 5 years of experience",
    "Strong FastAPI experience matches job requirements",
    "Relevant project experience in web development"
  ],
  "skill_match_score": 90.0,
  "experience_score": 85.0,
  "project_score": 80.0,
  "bias_detected": false,
  "matched_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
  "missing_skills": ["AWS", "Kubernetes"]
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Resume text cannot be empty"
}
```

---

### POST /api/hr/screen/authenticated
Screen a resume and save to user history (requires authentication).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "resume_text": "John Doe is a Python developer with 5 years of experience...",
  "job_description": "We are looking for a Senior Python Developer..."
}
```

**Response (200 OK):**
```json
{
  "screening": {
    "final_score": 85.5,
    "shortlist": true,
    "decision": "Accept",
    "reasoning": [
      "Excellent Python skills with 5 years of experience"
    ],
    "skill_match_score": 90.0,
    "experience_score": 85.0,
    "project_score": 80.0,
    "bias_detected": false,
    "matched_skills": ["Python", "FastAPI"],
    "missing_skills": ["AWS"]
  },
  "history_record": {
    "id": "history_record_id",
    "user_id": "507f1f77bcf86cd799439011",
    "job_description": "We are looking for a Senior Python Developer...",
    "resume_text_hash": "abc123hash...",
    "final_score": 85.5,
    "shortlist": true,
    "decision": "Accept",
    "matched_skills": ["Python", "FastAPI"],
    "missing_skills": ["AWS"],
    "created_at": "2024-01-15T12:00:00Z"
  }
}
```

---

### POST /api/hr/screen/pdf
Screen a resume PDF file against a job description.

**Headers (Optional):**
```
Authorization: Bearer <access_token>
```

**Content-Type:** multipart/form-data

**Form Data:**
- `job_description`: "We are looking for a Senior Python Developer..."
- `resume_file`: (PDF file)

**Response (200 OK):**
```json
{
  "final_score": 82.0,
  "shortlist": true,
  "decision": "Accept",
  "reasoning": [
    "Strong technical background",
    "Good experience with required technologies"
  ],
  "skill_match_score": 85.0,
  "experience_score": 80.0,
  "project_score": 78.0,
  "bias_detected": false,
  "matched_skills": ["Python", "Django", "SQL"],
  "missing_skills": ["React", "Node.js"]
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Only PDF files are supported"
}
```

---

### POST /api/hr/screen/pdf/authenticated
Screen a PDF resume and save to user history (requires authentication).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Content-Type:** multipart/form-data

**Form Data:**
- `job_description`: "We are looking for a Senior Python Developer..."
- `resume_file`: (PDF file)

**Response (200 OK):**
```json
{
  "screening": {
    "final_score": 82.0,
    "shortlist": true,
    "decision": "Accept",
    "reasoning": [...],
    "matched_skills": ["Python", "Django"],
    "missing_skills": ["React"]
  },
  "history_record": {
    "id": "history_record_id",
    "user_id": "507f1f77bcf86cd799439011",
    "job_description": "We are looking for a Senior Python Developer...",
    "resume_text_hash": "abc123hash...",
    "final_score": 82.0,
    "shortlist": true,
    "decision": "Accept",
    "matched_skills": ["Python", "Django"],
    "missing_skills": ["React"],
    "created_at": "2024-01-15T12:00:00Z"
  }
}
```

---

### POST /api/hr/screen/mock
Screen a resume using mock LLM responses (for testing).

**Headers (Optional):**
```
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "resume_text": "John Doe is a Python developer...",
  "job_description": "We are looking for a Python Developer..."
}
```

**Response (200 OK):**
```json
{
  "final_score": 75.0,
  "shortlist": true,
  "decision": "Review",
  "reasoning": [
    "Mock response: Resume shows potential"
  ],
  "skill_match_score": 70.0,
  "experience_score": 80.0,
  "project_score": 75.0,
  "bias_detected": false,
  "matched_skills": ["Python"],
  "missing_skills": ["Docker", "AWS"]
}
```

---

### POST /api/hr/test
Test endpoint: Screen a PDF resume using default job description.

**Headers (Optional):**
```
Authorization: Bearer <access_token>
```

**Content-Type:** multipart/form-data

**Form Data:**
- `resume_file`: (PDF file)

**Response (200 OK):**
```json
{
  "final_score": 78.0,
  "shortlist": true,
  "decision": "Review",
  "reasoning": [
    "Candidate has relevant skills"
  ],
  "matched_skills": ["Python", "SQL"],
  "missing_skills": ["Cloud technologies"]
}
```

---

### GET /api/hr/health
Health check endpoint.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "HR Resume Screening API"
}
```

---

### POST /api/hr/reset
Reset the agent state (useful for testing).

**Response (200 OK):**
```json
{
  "status": "reset",
  "message": "Agent state cleared"
}
```

---

## 4. User History Endpoints (`/api/history`)

### GET /api/history/my-history
Get current user's screening history (last 3 records).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "user",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z",
    "last_login": "2024-01-15T12:00:00Z"
  },
  "total_screenings": 5,
  "screenings": [
    {
      "id": "screen_1",
      "user_id": "507f1f77bcf86cd799439011",
      "job_description": "Senior Python Developer position...",
      "resume_text_hash": "hash123...",
      "final_score": 85.5,
      "shortlist": true,
      "decision": "Accept",
      "matched_skills": ["Python", "FastAPI"],
      "missing_skills": ["AWS"],
      "created_at": "2024-01-15T12:00:00Z"
    },
    {
      "id": "screen_2",
      "user_id": "507f1f77bcf86cd799439011",
      "job_description": "Data Scientist role...",
      "resume_text_hash": "hash456...",
      "final_score": 72.0,
      "shortlist": false,
      "decision": "Reject",
      "matched_skills": ["Python", "SQL"],
      "missing_skills": ["Machine Learning", "TensorFlow"],
      "created_at": "2024-01-14T15:30:00Z"
    }
  ]
}
```

---

### GET /api/history/recent
Get recent screening records for current user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `limit`: Maximum number of records (default: 3, max: 10)

**Response (200 OK):**
```json
[
  {
    "id": "screen_1",
    "user_id": "507f1f77bcf86cd799439011",
    "job_description": "Senior Python Developer position...",
    "resume_text_hash": "hash123...",
    "final_score": 85.5,
    "shortlist": true,
    "decision": "Accept",
    "matched_skills": ["Python", "FastAPI"],
    "missing_skills": ["AWS"],
    "created_at": "2024-01-15T12:00:00Z"
  },
  {
    "id": "screen_2",
    "user_id": "507f1f77bcf86cd799439011",
    "job_description": "Data Scientist role...",
    "resume_text_hash": "hash456...",
    "final_score": 72.0,
    "shortlist": false,
    "decision": "Reject",
    "matched_skills": ["Python", "SQL"],
    "missing_skills": ["Machine Learning"],
    "created_at": "2024-01-14T15:30:00Z"
  }
]
```

---

### GET /api/history/count
Get total screening count for current user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "total_screenings": 5
}
```

---

### DELETE /api/history/clear
Clear all screening history for current user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "message": "History cleared successfully",
  "deleted_count": 5
}
```

---

### DELETE /api/history/{record_id}
Delete a specific screening record.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "message": "Record deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Record not found"
}
```

---

## Response Enums

### ShortlistDecision
```json
"Accept" | "Reject" | "Review"
```

### DomainRelevance
```json
"Low" | "Medium" | "High"
```

### ImpactLevel
```json
"Low" | "Medium" | "High"
```

---

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid or missing token |
| 404 | Not Found - Resource not found |
| 500 | Internal Server Error |

---

## Quick Start Examples

### cURL Examples

**Register a new user:**
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123", "full_name": "John Doe"}'
```

**Login:**
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'
```

**Screen a resume:**
```bash
curl -X POST "http://localhost:8000/api/hr/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Experienced Python developer...",
    "job_description": "Looking for a Python developer..."
  }'
```

**Screen a PDF resume:**
```bash
curl -X POST "http://localhost:8000/api/hr/screen/pdf" \
  -F "job_description=Looking for Python developer" \
  -F "resume_file=@resume.pdf"
```

**Get user history:**
```bash
curl -X GET "http://localhost:8000/api/history/my-history" \
  -H "Authorization: Bearer <access_token>"
```

---

## API Documentation
Interactive API documentation available at: **http://localhost:8000/docs**

