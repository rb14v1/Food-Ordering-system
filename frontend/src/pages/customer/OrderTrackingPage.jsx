import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import toast from 'react-hot-toast';
import { CheckCircle2, Clock } from 'lucide-react';
import { orderService } from '../../services/orderService';
import { restaurantService } from '../../services/restaurantService';
import { formatCurrency, formatDate, getErrorMessage } from '../../utils/format';
import StatusBadge from '../../components/StatusBadge';
import { PageLoader } from '../../components/Skeletons';

const STEPS = ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered'];

export default function OrderTrackingPage() {
  const { id } = useParams();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [reviewed, setReviewed] = useState(false);

  const loadOrder = async () => {
    try {
      const res = await orderService.getById(id);
      setOrder(res);
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to load order'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOrder();
  }, [id]);

  useEffect(() => {
    if (!order || order.status === 'delivered' || order.status === 'cancelled') {
      return undefined;
    }
    const timer = setInterval(() => {
      orderService.getById(id).then(setOrder).catch(() => {});
    }, 5000);
    return () => clearInterval(timer);
  }, [id, order?.status]);

  const handleCancel = async () => {
    try {
      const updated = await orderService.cancelOrder(id);
      setOrder(updated);
      toast.success('Order cancelled');
    } catch (err) {
      toast.error(getErrorMessage(err, 'Cannot cancel order'));
    }
  };

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    try {
      await restaurantService.createReview(order.restaurant_id, {
        order_id: order.id,
        rating: Number(rating),
        comment,
      });
      setReviewed(true);
      toast.success('Thank you for your review!');
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not submit review'));
    }
  };

  if (loading) return <PageLoader label="Tracking order..." />;
  if (!order) return <p className="text-center text-slate-500">Order not found.</p>;

  const activeIdx = STEPS.indexOf(order.status);

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6">
        <div>
          <p className="text-xs font-semibold uppercase text-slate-400">Order Number</p>
          <h1 className="text-2xl font-extrabold text-slate-900">{order.order_number}</h1>
          <p className="text-xs text-slate-500">Placed {formatDate(order.created_at)}</p>
        </div>
        <div className="flex items-center gap-3">
          <StatusBadge status={order.status} />
          {order.status === 'pending' && (
            <button
              onClick={handleCancel}
              className="rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-50"
            >
              Cancel Order
            </button>
          )}
        </div>
      </div>

      {order.status !== 'cancelled' && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <h2 className="mb-4 text-base font-bold text-slate-900">Delivery Progress</h2>
          <div className="grid grid-cols-5 gap-2">
            {STEPS.map((step, idx) => {
              const done = idx <= activeIdx;
              return (
                <div key={step} className="text-center">
                  <div
                    className={`mx-auto flex h-8 w-8 items-center justify-center rounded-full ${
                      done ? 'bg-orange-600 text-white' : 'bg-slate-100 text-slate-400'
                    }`}
                  >
                    {done ? <CheckCircle2 className="h-4 w-4" /> : <Clock className="h-4 w-4" />}
                  </div>
                  <p className="mt-2 text-[11px] font-semibold capitalize text-slate-700">
                    {step.replace(/_/g, ' ')}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      )}

      <div className="rounded-2xl border border-slate-200 bg-white p-6 space-y-3">
        <h2 className="text-base font-bold text-slate-900">Order Items</h2>
        {order.items.map((item) => (
          <div key={item.food_item_id} className="flex justify-between text-sm">
            <span>
              {item.quantity} × {item.name}
            </span>
            <span className="font-semibold">{formatCurrency(item.subtotal_cents)}</span>
          </div>
        ))}
        <div className="border-t border-slate-100 pt-2 text-sm space-y-1 text-slate-600">
          {order.discount_cents > 0 && (
            <div className="flex justify-between text-emerald-600">
              <span>Discount ({order.promo_code})</span>
              <span>-{formatCurrency(order.discount_cents)}</span>
            </div>
          )}
          <div className="flex justify-between">
            <span>Delivery Fee</span>
            <span>{formatCurrency(order.delivery_fee_cents)}</span>
          </div>
          <div className="flex justify-between">
            <span>Tax</span>
            <span>{formatCurrency(order.tax_cents)}</span>
          </div>
          <div className="flex justify-between font-extrabold text-slate-900">
            <span>Total</span>
            <span>{formatCurrency(order.total_amount_cents)}</span>
          </div>
        </div>
      </div>

      {order.status === 'delivered' && !reviewed && (
        <form
          onSubmit={handleReviewSubmit}
          className="rounded-2xl border border-slate-200 bg-white p-6 space-y-4"
        >
          <h2 className="text-base font-bold text-slate-900">Rate Your Experience</h2>
          <div className="flex items-center gap-3">
            <label className="text-sm font-medium">Rating:</label>
            <select
              value={rating}
              onChange={(e) => setRating(e.target.value)}
              className="rounded-xl border border-slate-300 px-3 py-1.5 text-sm"
            >
              {[5, 4, 3, 2, 1].map((n) => (
                <option key={n} value={n}>
                  {n} Stars
                </option>
              ))}
            </select>
          </div>
          <textarea
            rows={2}
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="How was the food and delivery?"
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
          <button
            type="submit"
            className="rounded-xl bg-orange-600 px-5 py-2 text-sm font-semibold text-white hover:bg-orange-700"
          >
            Submit Review
          </button>
        </form>
      )}
    </div>
  );
}
