import api from './api';

export const authService = {
  register: (payload) => api.post('/auth/register', payload).then((r) => r.data),
  getProfile: () => api.get('/users/me').then((r) => r.data),
  updateProfile: (payload) => api.put('/users/me', payload).then((r) => r.data),
  addAddress: (payload) => api.post('/users/me/addresses', payload).then((r) => r.data),
  deleteAddress: (addressId) =>
    api.delete(`/users/me/addresses/${addressId}`).then((r) => r.data),
};
