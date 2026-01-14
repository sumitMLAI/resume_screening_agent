import {
  User,
  UserLogin,
  UserRegister,
  TokenResponse,
  UserResponse,
  ScreeningRequest,
  ScreeningResponse,
  ScreeningRecord,
  UserHistoryResponse,
  ApiError,
} from '../types/api';

const API_URL = import.meta.env.VITE_API_URL || 'http://192.168.29.200:8000';

class ApiService {
  private accessToken: string | null = null;

  constructor() {
    // Load token from localStorage on initialization
    this.accessToken = localStorage.getItem('access_token');
  }

  setAccessToken(token: string | null) {
    this.accessToken = token;
    if (token) {
      localStorage.setItem('access_token', token);
    } else {
      localStorage.removeItem('access_token');
    }
  }

  getAccessToken(): string | null {
    return this.accessToken;
  }

  isAuthenticated(): boolean {
    return !!this.accessToken;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${API_URL}${endpoint}`;

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (!response.ok) {
        let errorMessage = `HTTP Error: ${response.status}`;
        let errorData: unknown = null;

        try {
          const contentType = response.headers.get('content-type');
          if (contentType && contentType.includes('application/json')) {
            errorData = await response.json();
            console.error('Error response data:', errorData);

            // Handle various error formats from backend
            if (typeof errorData === 'string') {
              errorMessage = errorData;
            } else if (errorData && typeof errorData === 'object') {
              const dataObj = errorData as Record<string, unknown>;

              if (dataObj.detail) {
                // Handle Pydantic validation errors (422)
                const detail = dataObj.detail;
                if (Array.isArray(detail)) {
                  // Pydantic format: [{"loc": [...], "msg": "...", "type": "..."}]
                  const errorParts: string[] = [];
                  for (const err of detail) {
                    if (err && typeof err === 'object') {
                      const errObj = err as Record<string, unknown>;
                      const loc = errObj.loc;
                      const msg = errObj.msg;
                      const type = errObj.type;
                      
                      if (loc && Array.isArray(loc)) {
                        // Get the field name from location array (e.g., ["body", "email"] -> "email")
                        const fieldName = loc[loc.length - 1];
                        if (msg) {
                          errorParts.push(`${fieldName}: ${String(msg)}`);
                        }
                      } else if (msg) {
                        errorParts.push(String(msg));
                      }
                    }
                  }
                  if (errorParts.length > 0) {
                    errorMessage = errorParts.join('; ');
                  } else {
                    errorMessage = String(detail);
                  }
                } else if (typeof detail === 'string') {
                  errorMessage = detail;
                } else if (typeof detail === 'object') {
                  // Handle object format
                  errorMessage = JSON.stringify(detail, null, 2);
                } else {
                  errorMessage = String(detail);
                }
              } else if (dataObj.errors && typeof dataObj.errors === 'object') {
                // Format validation errors like "email: already registered"
                const errorParts: string[] = [];
                const errors = dataObj.errors as Record<string, unknown>;
                for (const [field, messages] of Object.entries(errors)) {
                  if (Array.isArray(messages)) {
                    errorParts.push(`${field}: ${messages.join(', ')}`);
                  } else if (typeof messages === 'string') {
                    errorParts.push(`${field}: ${messages}`);
                  } else {
                    errorParts.push(`${field}: ${String(messages)}`);
                  }
                }
                errorMessage = errorParts.join('; ');
              } else if (dataObj.msg) {
                errorMessage = String(dataObj.msg);
              } else {
                // Try to get first error message from object
                const keys = Object.keys(dataObj);
                if (keys.length > 0) {
                  const firstKey = keys[0];
                  const firstValue = dataObj[firstKey];
                  if (Array.isArray(firstValue) && firstValue.length > 0) {
                    errorMessage = `${firstKey}: ${String(firstValue[0])}`;
                  } else if (typeof firstValue === 'string') {
                    errorMessage = `${firstKey}: ${firstValue}`;
                  } else {
                    errorMessage = JSON.stringify(errorData, null, 2);
                  }
                } else {
                  errorMessage = JSON.stringify(errorData, null, 2);
                }
              }
            } else {
              errorMessage = String(errorData);
            }

            // For 422 errors, add more context
            if (response.status === 422) {
              errorMessage = `Validation Error: ${errorMessage}`;
            }
          } else {
            const text = await response.text();
            errorMessage = text || errorMessage;
          }
        } catch (parseError) {
          // If we can't parse the error, use default message
          console.error('Error parsing response:', parseError);
          errorMessage = `HTTP Error: ${response.status} - Could not parse error response`;
        }
        const error = new Error(errorMessage);
        (error as any).statusCode = response.status;
        throw error;
      }

      // Handle empty responses
      const text = await response.text();
      return text ? JSON.parse(text) : ({} as T);
    } catch (error) {
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('Network error occurred');
    }
  }

  // Auth Methods
  async register(data: UserRegister): Promise<TokenResponse> {
    console.log('Registration request data:', JSON.stringify(data, null, 2));

    const response = await this.request<TokenResponse>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });

    console.log('Registration successful:', response);
    if (response.access_token) {
      this.setAccessToken(response.access_token);
    }
    return response;
  }

  async login(data: UserLogin): Promise<TokenResponse> {
    const response = await this.request<TokenResponse>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (response.access_token) {
      this.setAccessToken(response.access_token);
    }
    return response;
  }

  async logout(): Promise<void> {
    this.setAccessToken(null);
  }

  async getCurrentUser(): Promise<UserResponse> {
    return this.request<UserResponse>('/api/auth/me', {
      headers: {
        Authorization: `Bearer ${this.accessToken}`,
      },
    });
  }

  async refreshToken(refresh_token: string): Promise<TokenResponse> {
    const response = await this.request<TokenResponse>('/api/auth/refresh', {
      method: 'POST',
      body: JSON.stringify({ refresh_token }),
    });
    if (response.access_token) {
      this.setAccessToken(response.access_token);
    }
    return response;
  }

  // Screening Methods
  async screenResume(request: ScreeningRequest): Promise<ScreeningResponse> {
    return this.request<ScreeningResponse>('/api/hr/screen', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  async screenResumeWithFile(
    jobDescription: string,
    file: File
  ): Promise<ScreeningResponse> {
    const formData = new FormData();
    formData.append('resume_file', file);
    
    const url = `${API_URL}/api/hr/screen/pdf?job_description=${encodeURIComponent(jobDescription)}`;
    
    const headers: Record<string, string> = {};
    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(url, {
      method: 'POST',
      body: formData,
      headers,
    });

    if (!response.ok) {
      let errorMessage = `HTTP Error: ${response.status}`;
      try {
        const errorData = await response.json();
        if (errorData.detail) {
          errorMessage = errorData.detail;
        } else if (errorData.errors) {
          const errorParts: string[] = [];
          for (const [field, messages] of Object.entries(errorData.errors)) {
            if (Array.isArray(messages)) {
              errorParts.push(`${field}: ${messages.join(', ')}`);
            }
          }
          errorMessage = errorParts.join('; ');
        }
      } catch {
        errorMessage = errorMessage;
      }
      throw new Error(errorMessage || `HTTP Error: ${response.status}`);
    }

    return response.json();
  }

  // History Methods
  async getHistory(): Promise<UserHistoryResponse | null> {
    try {
      return await this.request<UserHistoryResponse>('/api/history/my-history');
    } catch (error) {
      // Return null for auth errors (user not logged in)
      if (error instanceof Error && (
        error.message.includes('401') || 
        error.message.includes('Unauthorized') ||
        error.message.includes('credentials')
      )) {
        return null;
      }
      throw error;
    }
  }

  async getRecentScreenings(limit: number = 3): Promise<any[] | null> {
    try {
      return await this.request<any[]>(`/api/history/recent?limit=${limit}`);
    } catch (error) {
      // Return null for auth errors (user not logged in)
      if (error instanceof Error && (
        error.message.includes('401') || 
        error.message.includes('Unauthorized') ||
        error.message.includes('credentials')
      )) {
        return null;
      }
      throw error;
    }
  }

  async getHistoryCount(): Promise<number | null> {
    try {
      const response = await this.request<{ total_screenings: number }>('/api/history/count');
      return response.total_screenings;
    } catch (error) {
      // Return null for auth errors
      if (error instanceof Error && (
        error.message.includes('401') || 
        error.message.includes('Unauthorized') ||
        error.message.includes('credentials')
      )) {
        return null;
      }
      throw error;
    }
  }

  async deleteHistoryRecord(recordId: string): Promise<void> {
    await this.request(`/api/history/${recordId}`, {
      method: 'DELETE',
    });
  }

  async clearHistory(): Promise<void> {
    await this.request('/api/history/clear', {
      method: 'DELETE',
    });
  }

  // Health Check
  async healthCheck(): Promise<{ status: string; service: string }> {
    return this.request(`${API_URL}/api/hr/health`);
  }
}

export const api = new ApiService();
export default api;

