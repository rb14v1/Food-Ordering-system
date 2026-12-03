import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { orderService } from '../../services/orderService';
import { formatCurrency, formatDate, getErrorMessage } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import { TableSkeleton } from '../../components/Skeletons';

const NEXT_STATUS = {
  pending: ['confirmed', 'cancelled'],
  confirmed: ['preparing', 'cancelled'],
  preparing: ['out_for_delivery'],
  out_for_delivery: ['delivered'],
};

export default function RestaurantOrdersPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadOrders = async () => {
    setLoading(true);
    try {
      const res = await orderService.listRestaurantOrders({ limit: 50 });
      setOrders(res.items || []);
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to load orders'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOrders();
  }, []);

  const handleAdvance = async (orderId, nextStatus) => {
    try {
      await orderService.updateStatus(orderId, { status: nextStatus });
      toast.success(`Order marked ${nextStatus.replace(/_/g, ' ')}`);
      loadOrders();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to update status'));
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Order Management</h1>

      {loading ? (
        <TableSkeleton rows={5} />
      ) : orders.length === 0 ? (
        <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
          No orders yet.
        </p>
      ) : (
        <div className="space-y-3">
          {orders.map((order) => (
            <div
              key={order.id}
              className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5"
            >
              <div>
                <p className="font-bold text-slate-900">{order.order_number}</p>
                <p className="text-xs text-slate-500">
                  {formatDate(order.created_at)} • {formatCurrency(order.total_amount_cents)}
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <StatusBadge status={order.status} />
                {(NEXT_STATUS[order.status] || []).map((next) => (
                  <button
                    key={next}
                    onClick={() => handleAdvance(order.id, next)}
                    className={`rounded-xl px-3 py-1.5 text-xs font-semibold capitalize ${
                      next === 'cancelled'
                        ? 'border border-red-200 text-red-600 hover:bg-red-50'
                        : 'bg-orange-600 text-white hover:bg-orange-700'
                    }`}
                  >
                    Mark {next.replace(/_/g, ' ')}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
