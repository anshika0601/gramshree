/**
 * API Service for GramShree
 * Centralized HTTP client for all backend communication
 */
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds (rural connectivity)
});

// Request interceptor (for auth tokens in future)
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor (error handling)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ============ LISTINGS ============
export const listingsAPI = {
  getAll: (params = {}) => api.get('/api/listings', { params }),
  getById: (id) => api.get(`/api/listings/${id}`),
  create: (data, sellerPhone) => 
    api.post('/api/listings', data, { params: { seller_phone: sellerPhone } }),
  updateStatus: (id, status) => 
    api.patch(`/api/listings/${id}/status`, null, { params: { status } }),
  getSellerListings: (sellerPhone) => 
    api.get(`/api/listings/seller/${sellerPhone}`),
};

// ============ ORDERS ============
export const ordersAPI = {
  getAll: (userPhone, role, status) => 
    api.get('/api/orders', { params: { user_phone: userPhone, role, status } }),
  getById: (id) => api.get(`/api/orders/${id}`),
  create: (data) => api.post('/api/orders', data),
  updateStatus: (id, newStatus) => 
    api.patch(`/api/orders/${id}/status`, null, { params: { new_status: newStatus } }),
};

// ============ LOGISTICS ============
export const logisticsAPI = {
  getJobs: (driverPhone, status = 'assigned') => 
    api.get('/api/logistics/jobs', { params: { driver_phone: driverPhone, status } }),
  scanQR: (jobId, scannedCode) => 
    api.post(`/api/logistics/jobs/${jobId}/scan`, { scanned_code: scannedCode }),
  updateJobStatus: (jobId, newStatus) => 
    api.patch(`/api/logistics/jobs/${jobId}/status`, null, { params: { new_status: newStatus } }),
  optimizeRoute: (driverPhone) => 
    api.post('/api/logistics/optimize_route', null, { params: { driver_phone: driverPhone } }),
  assignJobs: () => api.post('/api/logistics/assign_jobs'),
};

// ============ VOICE ============
export const voiceAPI = {
  processListing: (listingId) => 
    api.post(`/api/voice/process_listing/${listingId}`),
  confirmOrder: (code, fromPhone) => 
    api.post(`/api/voice/confirm_order/${code}`, { From: fromPhone }),
};

// Helper function for error handling
export const handleAPIError = (error) => {
  if (error.response) {
    // Server responded with error
    return error.response.data?.detail || 'An error occurred';
  } else if (error.request) {
    // No response received
    return 'Network error. Please check your connection.';
  } else {
    return error.message || 'Unknown error';
  }
};

export default api;
