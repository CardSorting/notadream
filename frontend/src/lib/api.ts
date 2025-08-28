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
  category: 'apparel' | 'accessories' | 'print';
  template_type: string;
  template_type_display: string;
  color?: string;
  color_display?: string;
  size?: string;
  size_display?: string;
  description: string;
  preview_image?: string;
  is_active: boolean;
  credit_cost: string;
  created_at: string;
  updated_at: string;
}

export interface CategoryOverview {
  id: number;
  name: string;
  slug: string;
  description: string;
  subcategories: SubcategoryInfo[];
  total_templates: number;
}

export interface SubcategoryInfo {
  id: number;
  name: string;
  slug: string;
  description: string;
  template_count: number;
}

export interface CategoryTemplatesResponse {
  parent_category: {
    id: number;
    name: string;
    slug: string;
    description: string;
  };
  subcategories: SubcategoryInfo[];
  templates: MockupTemplate[];
  total_count: number;
}

export interface SubcategoryTemplatesResponse {
  subcategory: {
    id: number;
    name: string;
    slug: string;
    description: string;
    parent: {
      id: number;
      name: string;
      slug: string;
    };
  };
  templates: MockupTemplate[];
  total_count: number;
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

  // Category-based Mockup Templates
  getCategoryOverview: () => api.get<{categories: CategoryOverview[], total_categories: number}>('/mockup/categories/'),
  getTemplatesByParentCategory: (slug: string, filters?: {
    template_type?: string;
    color?: string;
    size?: string;
    max_cost?: string;
  }) => {
    const params = new URLSearchParams();
    if (filters?.template_type) params.append('template_type', filters.template_type);
    if (filters?.color) params.append('color', filters.color);
    if (filters?.size) params.append('size', filters.size);
    if (filters?.max_cost) params.append('max_cost', filters.max_cost);
    
    const queryString = params.toString();
    const url = `/mockup/categories/${slug}/${queryString ? `?${queryString}` : ''}`;
    return api.get<CategoryTemplatesResponse>(url);
  },
  getTemplatesBySubcategory: (slug: string, filters?: {
    template_type?: string;
    color?: string;
    size?: string;
    max_cost?: string;
  }) => {
    const params = new URLSearchParams();
    if (filters?.template_type) params.append('template_type', filters.template_type);
    if (filters?.color) params.append('color', filters.color);
    if (filters?.size) params.append('size', filters.size);
    if (filters?.max_cost) params.append('max_cost', filters.max_cost);
    
    const queryString = params.toString();
    const url = `/mockup/subcategories/${slug}/${queryString ? `?${queryString}` : ''}`;
    return api.get<SubcategoryTemplatesResponse>(url);
  },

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