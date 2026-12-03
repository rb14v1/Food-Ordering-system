import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { CreditCard } from 'lucide-react';
import { authService } from '../../services/authService';
import { orderService } from '../../services/orderService';
import { fetchCart, resetCartState } from '../../store/cartSlice';
import { formatCurrency, getErrorMessage } from '../../utils/format';

export default function CheckoutPage() {
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm();
  const [submitting, setSubmitting] = useState(false);
  const [savedAddresses, setSavedAddresses] = useState([]);
  const cart = useSelector((state) => state.cart.data);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  useEffect(() => {
    dispatch(fetchCart());
    authService
      .getProfile()
      .then((profile) => {
        setSavedAddresses(profile.addresses || []);
        const def = profile.addresses?.find((a) => a.is_default) || profile.addresses?.[0];
        if (def) {
          setValue('label', def.label);
          setValue('street', def.street);
          setValue('city', def.city);
          setValue('postal_code', def.postal_code);
        }
        if (profile.phone) setValue('phone', profile.phone);
      })
      .catch(() => {});
  }, [dispatch, setValue]);

  const onSubmit = async (data) => {
    if (!cart?.items?.length) {
      toast.error('Your cart is empty');
      return;
    }
    setSubmitting(true);
    try {
      const order = await orderService.placeOrder({
        delivery_address: {
          label: data.label,
          street: data.street,
          city: data.city,
          postal_code: data.postal_code,
          phone: data.phone,
        },
        special_instructions: data.special_instructions || undefined,
        promo_code: data.promo_code?.trim() || undefined,
      });

      const intent = await orderService.createPaymentIntent({
        order_id: order.id,
        payment_method: 'card_test',
      });
      await orderService.confirmPayment({
        provider_payment_id: intent.provider_payment_id,
        simulate_failure: false,
      });

      dispatch(resetCartState());
      toast.success('Order placed and payment confirmed!');
      navigate(`/orders/${order.id}/confirmation`, { state: { order } });
    } catch (err) {
      toast.error(getErrorMessage(err, 'Checkout failed'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <h1 className="text-3xl font-extrabold text-slate-900">Checkout</h1>

      {savedAddresses.length > 0 && (
        <div className="rounded-2xl border border-slate-200 bg-white p-4">
          <p className="mb-2 text-xs font-bold uppercase text-slate-500">
            Quick-fill Saved Address
          </p>
          <div className="flex flex-wrap gap-2">
            {savedAddresses.map((addr) => (
              <button
                key={addr.id}
                type="button"
                onClick={() => {
                  setValue('label', addr.label);
                  setValue('street', addr.street);
                  setValue('city', addr.city);
                  setValue('postal_code', addr.postal_code);
                }}
                className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-medium hover:border-orange-500 hover:text-orange-600"
              >
                {addr.label}: {addr.street}
              </button>
            ))}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-2">
          <h2 className="text-lg font-bold text-slate-900">Delivery Details</h2>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-slate-700">Address Label</label>
              <input
                {...register('label', { required: 'Label is required' })}
                placeholder="Home / Work"
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
              {errors.label && <p className="text-xs text-red-600">{errors.label.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700">Contact Phone</label>
              <input
                {...register('phone', { required: 'Phone is required', minLength: 7 })}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
              {errors.phone && <p className="text-xs text-red-600">{errors.phone.message}</p>}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700">Street Address</label>
            <input
              {...register('street', { required: 'Street is required', minLength: 3 })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
            {errors.street && <p className="text-xs text-red-600">{errors.street.message}</p>}
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-slate-700">City</label>
              <input
                {...register('city', { required: 'City is required' })}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700">Postal Code</label>
              <input
                {...register('postal_code', { required: 'Postal code is required' })}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700">
              Promo Code (Optional — try SAVE10 or WELCOME5)
            </label>
            <input
              {...register('promo_code')}
              placeholder="SAVE10"
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm uppercase"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700">
              Delivery Instructions (Optional)
            </label>
            <textarea
              rows={2}
              {...register('special_instructions')}
              placeholder="Ring doorbell, leave at front porch..."
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="h-fit space-y-4 rounded-2xl border border-slate-200 bg-white p-6">
          <h2 className="text-lg font-bold text-slate-900">Payment Summary</h2>
          <div className="space-y-2 text-sm text-slate-600">
            <div className="flex justify-between">
              <span>Subtotal</span>
              <span>{formatCurrency(cart?.subtotal_cents || 0)}</span>
            </div>
            <div className="flex justify-between">
              <span>Delivery Fee</span>
              <span>$2.99</span>
            </div>
            <div className="flex justify-between">
              <span>Estimated Tax (5%)</span>
              <span>{formatCurrency(Math.round((cart?.subtotal_cents || 0) * 0.05))}</span>
            </div>
            <div className="flex justify-between border-t border-slate-100 pt-2 text-base font-extrabold text-slate-900">
              <span>Total</span>
              <span>
                {formatCurrency(
                  (cart?.subtotal_cents || 0) +
                    299 +
                    Math.round((cart?.subtotal_cents || 0) * 0.05)
                )}
              </span>
            </div>
          </div>

          <div className="rounded-xl bg-slate-50 p-3 text-xs text-slate-600">
            <p className="flex items-center gap-1.5 font-semibold text-slate-800">
              <CreditCard className="h-4 w-4 text-orange-600" /> Test Payment Gateway
            </p>
            <p className="mt-1">Processed securely in sandbox mode.</p>
          </div>

          <button
            type="submit"
            disabled={submitting || !cart?.items?.length}
            className="w-full rounded-xl bg-orange-600 py-3 text-sm font-semibold text-white hover:bg-orange-700 disabled:opacity-50"
          >
            {submitting ? 'Processing Payment...' : 'Place Order & Pay'}
          </button>
        </div>
      </form>
    </div>
  );
}
