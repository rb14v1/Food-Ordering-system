import api from './api';

export const foodService = {
  search: (params) => api.get('/food-items', { params }).then((r) => r.data),
  getById: (id) => api.get(`/food-items/${id}`).then((r) => r.data),
  create: (restaurantId, payload) =>
    api.post(`/restaurants/${restaurantId}/food-items`, payload).then((r) => r.data),
  update: (id, payload) => api.patch(`/food-items/${id}`, payload).then((r) => r.data),
  remove: (id) => api.delete(`/food-items/${id}`),
};
