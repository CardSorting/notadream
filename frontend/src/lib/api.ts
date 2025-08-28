import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API Types
export interface ReplicateRequest {
  id: string;
  user?: number;
  prompt: string;
  image_urls: string[];
  model_name: string;
  credit_cost: number;
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'insufficient_credits';
  result_url?: string;
  b2_file_url?: string;
  error_message?: string;
  task_id?: string;
  created_at: string;
  updated_at: string;
}

export interface UserProfile {
  id: number;
  user: {
    id: number;
    username: string;
    email: string;
  };
  credit_balance: number;
  created_at: string;
  updated_at: string;
}

export interface CreditTransaction {
  id: string;
  transaction_type: 'credit' | 'debit';
  amount: number;
  balance_after: number;
  description: string;
  created_at: string;
}

export interface MockupTemplate {
  id: string;
  name: string;
  category: 'apparel' | 'accessories';
  template_type: string;
  color?: string;
  size?: string;
  description: string;
  preview_image?: string;
  is_active: boolean;
  credit_cost: number;
  created_at: string;
  updated_at: string;
}

export interface MockupRequest {
  id: string;
  template: MockupTemplate;
  artwork_url: string;
  artwork_description: string;
  custom_prompt_additions: string;
  mockup_url?: string;
  b2_mockup_url?: string;
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'insufficient_credits';
  error_message?: string;
  task_id?: string;
  credit_cost: number;
  processing_time?: number;
  created_at: string;
  updated_at: string;
}

// Auth API Functions
export const authService = {
  login: (credentials: { username: string; password: string }) => 
    api.post('/auth/login/', credentials),
  
  register: (userData: { username: string; email: string; password: string }) => 
    api.post('/auth/register/', userData),
  
  logout: () => api.post('/auth/logout/'),
  
  getCurrentUser: () => api.get('/auth/me/'),
};

// API Functions
export const apiService = {
  // Replicate Requests
  getRequests: () => api.get<ReplicateRequest[]>('/requests/'),
  createRequest: (data: Partial<ReplicateRequest>) => api.post<ReplicateRequest>('/requests/', data),
  getRequest: (id: string) => api.get<ReplicateRequest>(`/requests/${id}/`),
  downloadResult: (requestId: string) => api.post(`/requests/${requestId}/download/`),
  uploadToB2: (requestId: string) => api.post(`/requests/${requestId}/upload-b2/`),

  // Task Status
  getTaskStatus: (taskId: string) => api.get(`/tasks/${taskId}/`),

  // Gallery
  getGallery: () => api.get<ReplicateRequest[]>('/gallery/'),

  // User Profile & Credits
  getUserProfile: (userId?: number) => 
    userId 
      ? api.get<UserProfile>(`/profile/${userId}/`) 
      : api.get<UserProfile>('/profile/'),
  
  checkCredits: (userId?: number) => 
    userId 
      ? api.get(`/credits/check/${userId}/`) 
      : api.get('/credits/check/'),
  
  addCredits: (data: { amount: number; description: string }, userId?: number) => 
    userId 
      ? api.post(`/credits/add/${userId}/`, data) 
      : api.post('/credits/add/', data),
  
  deductCredits: (data: { amount: number; description: string }, userId?: number) => 
    userId 
      ? api.post(`/credits/deduct/${userId}/`, data) 
      : api.post('/credits/deduct/', data),

  getCreditTransactions: (userId?: number) => 
    userId 
      ? api.get<CreditTransaction[]>(`/credits/transactions/${userId}/`) 
      : api.get<CreditTransaction[]>('/credits/transactions/'),

  getPricingInfo: () => api.get('/pricing/'),

  // Mockup Templates
  getMockupTemplates: () => api.get<MockupTemplate[]>('/mockup/templates/'),
  getMockupTemplate: (id: string) => api.get<MockupTemplate>(`/mockup/templates/${id}/`),
  getMockupTemplateOptions: () => api.get('/mockup/templates/options/'),

  // Mockup Requests
  getMockupRequests: () => api.get<MockupRequest[]>('/mockup/requests/'),
  createMockupRequest: (data: Partial<MockupRequest>) => api.post<MockupRequest>('/mockup/requests/', data),
  getMockupRequest: (id: string) => api.get<MockupRequest>(`/mockup/requests/${id}/`),
  createBulkMockupRequest: (data: any) => api.post('/mockup/requests/bulk/', data),

  // Mockup Gallery
  getMockupGallery: () => api.get('/mockup/gallery/'),
  getUserMockupGallery: () => api.get('/mockup/gallery/user/'),
  likeMockup: (mockupId: string) => api.post(`/mockup/gallery/${mockupId}/like/`),
  viewMockup: (mockupId: string) => api.post(`/mockup/gallery/${mockupId}/view/`),
};