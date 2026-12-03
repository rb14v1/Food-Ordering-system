import { useEffect } from 'react';
import { Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { useDispatch } from 'react-redux';
import { useAuth } from './hooks/useAuth';
import { fetchCart } from './store/cartSlice';

import CustomerLayout from './layouts/CustomerLayout';
import AdminLayout from './layouts/AdminLayout';
import ProtectedRoute from './routes/ProtectedRoute';

import HomePage from './pages/customer/HomePage';
import LoginPage from './pages/customer/LoginPage';
import RegisterPage from './pages/customer/RegisterPage';
import RestaurantsPage from './pages/customer/RestaurantsPage';
import RestaurantDetailsPage from './pages/customer/RestaurantDetailsPage';
import FoodMenuPage from './pages/customer/FoodMenuPage';
import FoodDetailsPage from './pages/customer/FoodDetailsPage';
import CartPage from './pages/customer/CartPage';
import CheckoutPage from './pages/customer/CheckoutPage';
import OrderConfirmationPage from './pages/customer/OrderConfirmationPage';
import OrderTrackingPage from './pages/customer/OrderTrackingPage';
import OrderHistoryPage from './pages/customer/OrderHistoryPage';
import ProfilePage from './pages/customer/ProfilePage';

import RestaurantDashboardPage from './pages/restaurant-admin/RestaurantDashboardPage';
import RestaurantProfilePage from './pages/restaurant-admin/RestaurantProfilePage';
import CategoryManagementPage from './pages/restaurant-admin/CategoryManagementPage';
import FoodManagementPage from './pages/restaurant-admin/FoodManagementPage';
import RestaurantOrdersPage from './pages/restaurant-admin/RestaurantOrdersPage';
import RestaurantAnalyticsPage from './pages/restaurant-admin/RestaurantAnalyticsPage';

import SuperAdminDashboardPage from './pages/super-admin/SuperAdminDashboardPage';
import CustomerManagementPage from './pages/super-admin/CustomerManagementPage';
import RestaurantManagementPage from './pages/super-admin/RestaurantManagementPage';
import OrderMonitoringPage from './pages/super-admin/OrderMonitoringPage';
import SystemAnalyticsPage from './pages/super-admin/SystemAnalyticsPage';

export default function App() {
  const { isAuthenticated, user } = useAuth();
  const dispatch = useDispatch();

  useEffect(() => {
    if (isAuthenticated && user?.role === 'customer') {
      dispatch(fetchCart());
    }
  }, [isAuthenticated, user?.role, dispatch]);

  return (
    <>
      <Toaster position="top-right" />
      <Routes>
        <Route element={<CustomerLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/restaurants" element={<RestaurantsPage />} />
          <Route path="/restaurants/:id" element={<RestaurantDetailsPage />} />
          <Route path="/menu" element={<FoodMenuPage />} />
          <Route path="/food/:id" element={<FoodDetailsPage />} />

          <Route element={<ProtectedRoute allowedRoles={['customer']} />}>
            <Route path="/cart" element={<CartPage />} />
            <Route path="/checkout" element={<CheckoutPage />} />
            <Route path="/orders" element={<OrderHistoryPage />} />
            <Route path="/orders/:id" element={<OrderTrackingPage />} />
            <Route path="/orders/:id/confirmation" element={<OrderConfirmationPage />} />
          </Route>

          <Route element={<ProtectedRoute />}>
            <Route path="/profile" element={<ProfilePage />} />
          </Route>
        </Route>

        <Route element={<ProtectedRoute allowedRoles={['restaurant_admin']} />}>
          <Route path="/restaurant-admin" element={<AdminLayout mode="restaurant" />}>
            <Route index element={<RestaurantDashboardPage />} />
            <Route path="profile" element={<RestaurantProfilePage />} />
            <Route path="categories" element={<CategoryManagementPage />} />
            <Route path="food" element={<FoodManagementPage />} />
            <Route path="orders" element={<RestaurantOrdersPage />} />
            <Route path="analytics" element={<RestaurantAnalyticsPage />} />
          </Route>
        </Route>

        <Route element={<ProtectedRoute allowedRoles={['super_admin']} />}>
          <Route path="/super-admin" element={<AdminLayout mode="super" />}>
            <Route index element={<SuperAdminDashboardPage />} />
            <Route path="customers" element={<CustomerManagementPage />} />
            <Route path="restaurants" element={<RestaurantManagementPage />} />
            <Route path="orders" element={<OrderMonitoringPage />} />
            <Route path="analytics" element={<SystemAnalyticsPage />} />
          </Route>
        </Route>
      </Routes>
    </>
  );
}
