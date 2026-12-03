import api from './api';

export const restaurantService = {
  list: (params) => api.get('/restaurants', { params }).then((r) => r.data),
  getById: (id) => api.get(`/restaurants/${id}`).then((r) => r.data),
  create: (payload) => api.post('/restaurants', payload).then((r) => r.data),
  getMine: () => api.get('/restaurants/me').then((r) => r.data),
  update: (id, payload) => api.patch(`/restaurants/${id}`, payload).then((r) => r.data),
  listCategories: (restaurantId, params) =>
    api.get(`/restaurants/${restaurantId}/categories`, { params }).then((r) => r.data),
  createCategory: (restaurantId, payload) =>
    api.post(`/restaurants/${restaurantId}/categories`, payload).then((r) => r.data),
  updateCategory: (categoryId, payload) =>
    api.patch(`/categories/${categoryId}`, payload).then((r) => r.data),
  deleteCategory: (categoryId) => api.delete(`/categories/${categoryId}`),
  listReviews: (restaurantId, params) =>
    api.get(`/restaurants/${restaurantId}/reviews`, { params }).then((r) => r.data),
  createReview: (restaurantId, payload) =>
    api.post(`/restaurants/${restaurantId}/reviews`, payload).then((r) => r.data),
};
