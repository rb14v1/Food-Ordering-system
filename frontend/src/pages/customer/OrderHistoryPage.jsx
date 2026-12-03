import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import toast from 'react-hot-toast';
import { orderService } from '../../services/orderService';
import { formatCurrency, formatDate, getErrorMessage } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import Pagination from '../../components/Pagination';
import { TableSkeleton } from '../../components/Skeletons';

export default function OrderHistoryPage() {
  const [data, setData] = useState({ items: [], meta: null });
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const res = await orderService.listMyOrders({ page, limit: 10 });
        setData(res);
      } catch (err) {
        toast.error(getErrorMessage(err, 'Failed to load orders'));
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [page]);

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <h1 className="text-3xl font-extrabold text-slate-900">Order History</h1>

      {loading ? (
        <TableSkeleton rows={4} />
      ) : data.items.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center text-slate-500">
          You haven&apos;t placed any orders yet.
        </div>
      ) : (
        <>
          <div className="space-y-3">
            {data.items.map((order) => (
              <Link
                key={order.id}
                to={`/orders/${order.id}`}
                className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-orange-300"
              >
                <div>
                  <p className="font-bold text-slate-900">{order.order_number}</p>
                  <p className="text-xs text-slate-500">
                    {formatDate(order.created_at)} • {order.items.length} item(s)
                  </p>
                </div>
                <div className="flex items-center gap-4">
                  <StatusBadge status={order.status} />
                  <span className="font-extrabold text-slate-900">
                    {formatCurrency(order.total_amount_cents)}
                  </span>
                </div>
              </Link>
            ))}
          </div>
          <Pagination meta={data.meta} onPageChange={setPage} />
        </>
      )}
    </div>
  );
}
