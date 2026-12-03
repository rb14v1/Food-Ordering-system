import { useEffect, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import { CheckCircle2 } from 'lucide-react';
import { orderService } from '../../services/orderService';
import { formatCurrency } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import { PageLoader } from '../../components/Skeletons';

export default function OrderConfirmationPage() {
  const { id } = useParams();
  const location = useLocation();
  const [order, setOrder] = useState(location.state?.order || null);
  const [loading, setLoading] = useState(!location.state?.order);

  useEffect(() => {
    if (!order) {
      orderService
        .getById(id)
        .then(setOrder)
        .finally(() => setLoading(false));
    }
  }, [id, order]);

  if (loading) return <PageLoader label="Loading confirmation..." />;
  if (!order) return <p className="text-center text-slate-500">Order not found.</p>;

  return (
    <div className="mx-auto max-w-2xl rounded-3xl border border-slate-200 bg-white p-8 text-center shadow-sm">
      <CheckCircle2 className="mx-auto h-14 w-14 text-emerald-500" />
      <h1 className="mt-4 text-3xl font-extrabold text-slate-900">Order Confirmed!</h1>
      <p className="mt-1 text-sm text-slate-500">
        Order <span className="font-bold text-slate-800">{order.order_number}</span> has been
        sent to the kitchen.
      </p>

      <div className="mt-6 flex justify-center gap-3">
        <StatusBadge status={order.status} />
        <StatusBadge status={order.payment_status} />
      </div>

      <div className="mt-6 space-y-2 rounded-2xl bg-slate-50 p-4 text-left text-sm">
        {order.items.map((item) => (
          <div key={item.food_item_id} className="flex justify-between">
            <span>
              {item.quantity} × {item.name}
            </span>
            <span className="font-semibold">{formatCurrency(item.subtotal_cents)}</span>
          </div>
        ))}
        <div className="flex justify-between border-t border-slate-200 pt-2 font-extrabold text-slate-900">
          <span>Total Paid</span>
          <span>{formatCurrency(order.total_amount_cents)}</span>
        </div>
      </div>

      <div className="mt-8 flex flex-col justify-center gap-3 sm:flex-row">
        <Link
          to={`/orders/${order.id}`}
          className="rounded-xl bg-orange-600 px-6 py-3 text-sm font-semibold text-white hover:bg-orange-700"
        >
          Track Order Live
        </Link>
        <Link
          to="/orders"
          className="rounded-xl border border-slate-300 px-6 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50"
        >
          View Order History
        </Link>
      </div>
    </div>
  );
}
