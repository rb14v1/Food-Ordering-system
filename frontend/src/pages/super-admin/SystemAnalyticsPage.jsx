import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { adminService } from '../../services/adminService';
import { formatCurrency, getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function SystemAnalyticsPage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminService
      .getSuperAnalytics()
      .then(setStats)
      .catch((err) => toast.error(getErrorMessage(err, 'Failed to load analytics')))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader label="Loading system analytics..." />;
  if (!stats) return null;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">System Analytics</h1>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <p className="text-xs font-semibold uppercase text-slate-400">Total Platform GMV</p>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">
            {formatCurrency(stats.total_gmv_cents)}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <p className="text-xs font-semibold uppercase text-slate-400">Total Orders</p>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">{stats.total_orders}</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <p className="text-xs font-semibold uppercase text-slate-400">Delivered Orders</p>
          <p className="mt-2 text-3xl font-extrabold text-emerald-600">
            {stats.delivered_orders}
          </p>
        </div>
      </div>
    </div>
  );
}
