import { useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { Minus, Plus, ShoppingBag, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { clearCart, fetchCart, updateCartItem } from '../../store/cartSlice';
import { formatCurrency } from '../../utils/format';

export default function CartPage() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const cart = useSelector((state) => state.cart.data);

  useEffect(() => {
    dispatch(fetchCart());
  }, [dispatch]);

  const handleQtyChange = async (food_item_id, quantity) => {
    try {
      await dispatch(updateCartItem({ food_item_id, quantity })).unwrap();
    } catch (err) {
      toast.error(typeof err === 'string' ? err : 'Failed to update quantity');
    }
  };

  const handleClear = async () => {
    try {
      await dispatch(clearCart()).unwrap();
      toast.success('Cart cleared');
    } catch {
      toast.error('Failed to clear cart');
    }
  };

  if (!cart?.items || cart.items.length === 0) {
    return (
      <div className="mx-auto max-w-lg rounded-3xl border border-dashed border-slate-300 bg-white p-12 text-center">
        <ShoppingBag className="mx-auto h-12 w-12 text-slate-300" />
        <h1 className="mt-4 text-xl font-bold text-slate-900">Your cart is empty</h1>
        <p className="mt-1 text-sm text-slate-500">
          Add delicious dishes from any restaurant to get started.
        </p>
        <Link
          to="/restaurants"
          className="mt-6 inline-block rounded-xl bg-orange-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-orange-700"
        >
          Browse Restaurants
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-extrabold text-slate-900">Shopping Cart</h1>
        <button
          onClick={handleClear}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-red-600 hover:underline"
        >
          <Trash2 className="h-4 w-4" /> Clear Cart
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-3 lg:col-span-2">
          {cart.items.map((item) => (
            <div
              key={item.food_item_id}
              className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4"
            >
              <div>
                <h3 className="font-bold text-slate-900">{item.name}</h3>
                <p className="text-sm text-slate-500">
                  {formatCurrency(item.unit_price_cents)} each
                </p>
              </div>
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2 rounded-xl border border-slate-200 px-2 py-1">
                  <button
                    onClick={() => handleQtyChange(item.food_item_id, item.quantity - 1)}
                    className="p-1 text-slate-600 hover:text-orange-600"
                  >
                    <Minus className="h-4 w-4" />
                  </button>
                  <span className="w-6 text-center text-sm font-bold">{item.quantity}</span>
                  <button
                    onClick={() => handleQtyChange(item.food_item_id, item.quantity + 1)}
                    className="p-1 text-slate-600 hover:text-orange-600"
                  >
                    <Plus className="h-4 w-4" />
                  </button>
                </div>
                <p className="w-20 text-right font-bold text-slate-900">
                  {formatCurrency(item.subtotal_cents)}
                </p>
              </div>
            </div>
          ))}
        </div>

        <div className="h-fit rounded-2xl border border-slate-200 bg-white p-6 space-y-4">
          <h2 className="text-lg font-bold text-slate-900">Order Summary</h2>
          <div className="space-y-2 text-sm text-slate-600">
            <div className="flex justify-between">
              <span>Items ({cart.total_items})</span>
              <span>{formatCurrency(cart.subtotal_cents)}</span>
            </div>
            <div className="flex justify-between">
              <span>Estimated Delivery</span>
              <span>$2.99</span>
            </div>
            <div className="flex justify-between border-t border-slate-100 pt-2 text-base font-extrabold text-slate-900">
              <span>Estimated Subtotal</span>
              <span>{formatCurrency(cart.subtotal_cents + 299)}</span>
            </div>
          </div>
          <button
            onClick={() => navigate('/checkout')}
            className="w-full rounded-xl bg-orange-600 py-3 text-sm font-semibold text-white hover:bg-orange-700"
          >
            Proceed to Checkout
          </button>
        </div>
      </div>
    </div>
  );
}
