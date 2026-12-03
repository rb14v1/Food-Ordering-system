import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { adminService } from '../../services/adminService';
import { formatCurrency, formatDate, getErrorMessage } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import { TableSkeleton } from '../../components/Skeletons';

export default function OrderMonitoringPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminService
      .listAllOrders({ limit: 50 })
      .then((res) => setOrders(res.items || []))
      .catch((err) => toast.error(getErrorMessage(err, 'Failed to load orders')))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Order Monitoring</h1>
      {loading ? (
        <TableSkeleton rows={5} />
      ) : (
        <div className="space-y-3">
          {orders.map((order) => (
            <div
              key={order.id}
              className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4"
            >
              <div>
                <p className="font-bold text-slate-900">{order.order_number}</p>
                <p className="text-xs text-slate-500">{formatDate(order.created_at)}</p>
              </div>
              <div className="flex items-center gap-3">
                <StatusBadge status={order.status} />
                <StatusBadge status={order.payment_status} />
                <span className="font-extrabold text-slate-900">
                  {formatCurrency(order.total_amount_cents)}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
