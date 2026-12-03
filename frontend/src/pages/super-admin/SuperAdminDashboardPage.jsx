import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { adminService } from '../../services/adminService';
import { formatCurrency, getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function SuperAdminDashboardPage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminService
      .getSuperAnalytics()
      .then(setStats)
      .catch((err) => toast.error(getErrorMessage(err, 'Failed to load metrics')))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader label="Loading platform dashboard..." />;
  if (!stats) return null;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Super Admin Dashboard</h1>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">Platform GMV</p>
          <p className="mt-2 text-2xl font-extrabold text-slate-900">
            {formatCurrency(stats.total_gmv_cents)}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">Total Users</p>
          <p className="mt-2 text-2xl font-extrabold text-slate-900">{stats.total_users}</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">
            Approved Restaurants
          </p>
          <p className="mt-2 text-2xl font-extrabold text-emerald-600">
            {stats.approved_restaurants} / {stats.total_restaurants}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <p className="text-xs font-semibold uppercase text-slate-400">
            Pending Approvals
          </p>
          <p className="mt-2 text-2xl font-extrabold text-amber-600">
            {stats.pending_restaurants}
          </p>
        </div>
      </div>
    </div>
  );
}
