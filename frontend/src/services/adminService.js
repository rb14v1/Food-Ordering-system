import api from './api';

export const adminService = {
  getRestaurantAnalytics: () =>
    api.get('/admin/restaurant/analytics').then((r) => r.data),
  getSuperAnalytics: () => api.get('/admin/super/analytics').then((r) => r.data),
  listAllRestaurants: (params) =>
    api.get('/admin/super/restaurants', { params }).then((r) => r.data),
  updateRestaurantStatus: (id, status) =>
    api.patch(`/admin/super/restaurants/${id}/status`, { status }).then((r) => r.data),
  listAllUsers: (params) => api.get('/admin/super/users', { params }).then((r) => r.data),
  updateUserStatus: (id, is_active) =>
    api.patch(`/admin/super/users/${id}/status`, { is_active }).then((r) => r.data),
  listAllOrders: (params) =>
    api.get('/admin/super/orders', { params }).then((r) => r.data),
};
