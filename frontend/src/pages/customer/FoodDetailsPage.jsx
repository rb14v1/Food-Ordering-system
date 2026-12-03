import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Clock, Minus, Plus, ShoppingBag } from 'lucide-react';
import toast from 'react-hot-toast';
import { useDispatch } from 'react-redux';
import { foodService } from '../../services/foodService';
import { addToCart } from '../../store/cartSlice';
import { useAuth } from '../../hooks/useAuth';
import { FALLBACK_FOOD_IMG, formatCurrency, getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function FoodDetailsPage() {
  const { id } = useParams();
  const [item, setItem] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);

  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuth();

  useEffect(() => {
    const load = async () => {
      try {
        const res = await foodService.getById(id);
        setItem(res);
      } catch (err) {
        toast.error(getErrorMessage(err, 'Failed to load dish details'));
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  const handleAdd = async () => {
    if (!isAuthenticated) {
      toast.error('Please log in to add items to cart');
      navigate('/login');
      return;
    }
    if (user?.role !== 'customer') {
      toast.error('Only customer accounts can order food');
      return;
    }
    try {
      await dispatch(addToCart({ food_item_id: item.id, quantity })).unwrap();
      toast.success(`Added ${quantity} × ${item.name} to cart`);
    } catch (err) {
      toast.error(typeof err === 'string' ? err : 'Could not add item');
    }
  };

  if (loading) return <PageLoader label="Loading dish..." />;
  if (!item) return <p className="text-center text-slate-500">Food item not found.</p>;

  return (
    <div className="space-y-6">
      <Link
        to={`/restaurants/${item.restaurant_id}`}
        className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-600 hover:text-orange-600"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Restaurant
      </Link>

      <div className="grid grid-cols-1 gap-8 overflow-hidden rounded-3xl border border-slate-200 bg-white p-6 shadow-sm md:grid-cols-2 md:p-8">
        <div className="h-72 overflow-hidden rounded-2xl bg-slate-100 md:h-96">
          <img
            src={item.image_url || FALLBACK_FOOD_IMG}
            alt={item.name}
            className="h-full w-full object-cover"
          />
        </div>

        <div className="flex flex-col justify-between space-y-6">
          <div className="space-y-3">
            <span
              className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-bold ${
                item.is_veg
                  ? 'bg-emerald-100 text-emerald-800'
                  : 'bg-rose-100 text-rose-800'
              }`}
            >
              {item.is_veg ? 'VEGETARIAN' : 'NON-VEGETARIAN'}
            </span>
            <h1 className="text-3xl font-extrabold text-slate-900">{item.name}</h1>
            <p className="text-base text-slate-600">{item.description}</p>
            <div className="flex items-center gap-4 pt-2 text-sm text-slate-500">
              <span className="inline-flex items-center gap-1">
                <Clock className="h-4 w-4 text-orange-600" />
                Prep time: {item.preparation_time_mins} mins
              </span>
            </div>
            {item.tags?.length > 0 && (
              <div className="flex flex-wrap gap-2 pt-2">
                {item.tags.map((tag) => (
                  <span
                    key={tag}
                    className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600"
                  >
                    #{tag}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="space-y-4 border-t border-slate-100 pt-6">
            <div className="flex items-center justify-between">
              <span className="text-2xl font-extrabold text-slate-900">
                {formatCurrency(item.price_cents * quantity)}
              </span>
              <div className="flex items-center gap-3 rounded-xl border border-slate-200 px-3 py-1.5">
                <button
                  onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                  className="p-1 text-slate-600 hover:text-orange-600"
                >
                  <Minus className="h-4 w-4" />
                </button>
                <span className="w-6 text-center text-sm font-bold">{quantity}</span>
                <button
                  onClick={() => setQuantity((q) => Math.min(20, q + 1))}
                  className="p-1 text-slate-600 hover:text-orange-600"
                >
                  <Plus className="h-4 w-4" />
                </button>
              </div>
            </div>

            <button
              disabled={!item.is_available}
              onClick={handleAdd}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-orange-600 py-3.5 text-sm font-bold text-white hover:bg-orange-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              <ShoppingBag className="h-4 w-4" />
              {item.is_available ? 'Add to Cart' : 'Currently Unavailable'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
