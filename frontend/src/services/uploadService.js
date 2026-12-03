import api from './api';

const API_ORIGIN = (
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
).replace(/\/api\/v1\/?$/, '');

export const uploadService = {
  uploadImage: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await api.post('/uploads/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    const url = res.data.url || '';
    return url.startsWith('http') ? url : `${API_ORIGIN}${url}`;
  },
};
