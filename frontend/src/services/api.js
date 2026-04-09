import axios from 'axios';

/**
 * Requirement 2: Backend Connection
 * Axios instance configured for the FastAPI server
 */
const API = axios.create({ 
    baseURL: 'http://127.0.0.1:8000', 
    headers: {
        'Content-Type': 'application/json'
    }
});

/**
 * Requirement 1: Authentication (JWT Attachment)
 * Request Interceptor: Automatically attaches the token to every request
 */
API.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
}, (error) => {
    return Promise.reject(error);
});

/**
 * Response Interceptor: Handles session cleanup if the token expires (401)
 */
API.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            console.warn("Unauthorized! Clearing session...");
            localStorage.removeItem('token');
            // Optional: window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// --- API ENDPOINTS ---

export const authAPI = {
    signup: (userData) => API.post('/auth/signup', userData),
    login: (credentials) => API.post('/auth/login', credentials),
    /**
     * Requirement 5: Needed for Admin to see list of employees to assign tasks
     */
    getAllUsers: () => API.get('/auth/users') 
};

export const taskAPI = {
    /**
     * Requirement 6: Dynamic Filtering API
     * Handles calls like: getTasks({ status: 'Pending' }) 
     * Results in: GET /tasks?status=Pending
     */
    getTasks: (filterParams) => {
        // Clean params to ensure we don't send empty strings to the backend
        const params = {};
        if (filterParams?.status) params.status = filterParams.status;
        if (filterParams?.assigned_to) params.assigned_to = filterParams.assigned_to;
        
        return API.get('/tasks', { params });
    },

    /**
     * Requirement 5: Task Creation (Admin Only)
     */
    createTask: (taskData) => API.post('/tasks', taskData),

    /**
     * Requirement 5 & 7: Update Status & Logging
     * Triggered when a User clicks "Complete" or "Reopen"
     */
    updateTaskStatus: (taskId, status) => API.patch(`/tasks/${taskId}`, { status }),
};

export const documentAPI = {
    /**
     * Requirement 3 & 7: Document Upload & Logging
     * Uses FormData for file transmission
     */
    upload: (file, description) => {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('description', description);

        return API.post('/documents/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
    }
};

export const aiAPI = {
    /**
     * Requirement 4 & 7: AI Search & Logging
     * Sends the user's natural language query to the RAG pipeline
     */
    search: (queryText) => API.post('/search', { query: queryText }),
};

export const analyticsAPI = {
    /**
     * Requirement 8: Basic Analytics
     * Fetches counts for the Admin Dashboard metrics
     */
    getStats: () => API.get('/analytics/'),
};

export default API;