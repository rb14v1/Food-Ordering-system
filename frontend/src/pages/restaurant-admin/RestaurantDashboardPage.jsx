import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { adminService } from '../../services/adminService';
import { restaurantService } from '../../services/restaurantService';
import { formatCurrency } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import { PageLoader } from '../../components/Skeletons';

export default function RestaurantDashboardPage() {
  const [restaurant, setRestaurant] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const rest = await restaurantService.getMine();
        setRestaurant(rest);
        const stats = await adminService.getRestaurantAnalytics();
        setAnalytics(stats);
      } catch {
        setRestaurant(null);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <PageLoader label="Loading dashboard..." />;

  if (!restaurant) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center">
        <h1 className="text-xl font-bold text-slate-900">Set Up Your Restaurant</h1>
        <p className="mt-1 text-sm text-slate-500">
          Create your restaurant profile before adding categories and menu items.
        </p>
        <Link
          to="/restaurant-admin/profile"
          className="mt-5 inline-block rounded-xl bg-orange-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-orange-700"
        >
          Create Restaurant Profile
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">{restaurant.name}</h1>
          <p className="text-sm text-slate-500">Restaurant Overview</p>
        </div>
        <StatusBadge status={restaurant.status} />
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">Total Revenue</p>
          <p className="mt-2 text-2xl font-extrabold text-slate-900">
            {formatCurrency(analytics?.total_revenue_cents || 0)}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">Total Orders</p>
          <p className="mt-2 text-2xl font-extrabold text-slate-900">
            {analytics?.total_orders || 0}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">Delivered</p>
          <p className="mt-2 text-2xl font-extrabold text-emerald-600">
            {analytics?.delivered_orders || 0}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">Avg Rating</p>
          <p className="mt-2 text-2xl font-extrabold text-amber-600">
            {Number(analytics?.avg_rating || 0).toFixed(1)} ({analytics?.review_count || 0})
          </p>
        </div>
      </div>
    </div>
  );
}
