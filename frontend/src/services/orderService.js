import api from './api';

export const orderService = {
  placeOrder: (payload) => api.post('/orders', payload).then((r) => r.data),
  listMyOrders: (params) => api.get('/orders', { params }).then((r) => r.data),
  listRestaurantOrders: (params) =>
    api.get('/orders/restaurant', { params }).then((r) => r.data),
  getById: (id) => api.get(`/orders/${id}`).then((r) => r.data),
  cancelOrder: (id) => api.post(`/orders/${id}/cancel`).then((r) => r.data),
  updateStatus: (id, payload) =>
    api.patch(`/orders/${id}/status`, payload).then((r) => r.data),
  createPaymentIntent: (payload) =>
    api.post('/payments/intent', payload).then((r) => r.data),
  confirmPayment: (payload) =>
    api.post('/payments/confirm', payload).then((r) => r.data),
};
