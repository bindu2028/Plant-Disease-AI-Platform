import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:5000';
export { API_BASE };

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// Attach access token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 with token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');

      if (refreshToken) {
        try {
          const res = await axios.post(`${API_BASE}/api/auth/refresh`, {}, {
            headers: { Authorization: `Bearer ${refreshToken}` },
          });
          const { access_token } = res.data;
          localStorage.setItem('access_token', access_token);
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        } catch (refreshError) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
        }
      } else {
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Prediction service
export const predictionService = {
  async predictDisease(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    return api.post('/api/predict/disease/sync', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    });
  },

  async predictDiseaseAsync(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    return api.post('/api/predict/disease/async', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  async predictCompound(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    return api.post('/api/predict/compound', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    });
  },

  async getHistory(page = 1, limit = 10) {
    return api.get(`/api/predict/history?page=${page}&limit=${limit}`);
  },

  async getResult(id) {
    return api.get(`/api/predict/history/${id}`);
  },
};

// Task service
export const taskService = {
  async getStatus(taskId) {
    return api.get(`/api/tasks/${taskId}/status`);
  },

  async getResult(taskId) {
    return api.get(`/api/tasks/${taskId}/result`);
  },

  async cancelTask(taskId) {
    return api.post(`/api/tasks/${taskId}/cancel`);
  },
};

export default api;
