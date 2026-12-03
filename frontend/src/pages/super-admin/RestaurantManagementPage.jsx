import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { adminService } from '../../services/adminService';
import { getErrorMessage } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import { TableSkeleton } from '../../components/Skeletons';

export default function RestaurantManagementPage() {
  const [restaurants, setRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await adminService.listAllRestaurants({ limit: 50 });
      setRestaurants(res.items || []);
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to load restaurants'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleStatus = async (id, status) => {
    try {
      await adminService.updateRestaurantStatus(id, status);
      toast.success(`Restaurant ${status}`);
      load();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Status update failed'));
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Restaurant Management</h1>
      {loading ? (
        <TableSkeleton rows={5} />
      ) : (
        <div className="space-y-3">
          {restaurants.map((rest) => (
            <div
              key={rest.id}
              className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5"
            >
              <div>
                <p className="font-bold text-slate-900">{rest.name}</p>
                <p className="text-xs text-slate-500">
                  {rest.city} • {(rest.cuisines || []).join(', ')}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge status={rest.status} />
                {rest.status !== 'approved' && (
                  <button
                    onClick={() => handleStatus(rest.id, 'approved')}
                    className="rounded-xl bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
                  >
                    Approve
                  </button>
                )}
                {rest.status !== 'suspended' && (
                  <button
                    onClick={() => handleStatus(rest.id, 'suspended')}
                    className="rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-50"
                  >
                    Suspend
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
