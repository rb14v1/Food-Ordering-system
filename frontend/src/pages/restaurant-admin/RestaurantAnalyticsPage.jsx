import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { adminService } from '../../services/adminService';
import { formatCurrency, getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function RestaurantAnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminService
      .getRestaurantAnalytics()
      .then(setAnalytics)
      .catch((err) => toast.error(getErrorMessage(err, 'Failed to load analytics')))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader label="Loading sales analytics..." />;
  if (!analytics) return null;

  const completionRate =
    analytics.total_orders > 0
      ? Math.round((analytics.delivered_orders / analytics.total_orders) * 100)
      : 0;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Sales Analytics</h1>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <p className="text-xs font-semibold uppercase text-slate-400">Delivered Revenue</p>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">
            {formatCurrency(analytics.total_revenue_cents)}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <p className="text-xs font-semibold uppercase text-slate-400">Completion Rate</p>
          <p className="mt-2 text-3xl font-extrabold text-emerald-600">{completionRate}%</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <p className="text-xs font-semibold uppercase text-slate-400">Cancelled Orders</p>
          <p className="mt-2 text-3xl font-extrabold text-rose-600">
            {analytics.cancelled_orders}
          </p>
        </div>
      </div>
    </div>
  );
}
