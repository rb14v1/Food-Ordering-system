import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Search, ArrowRight, Sparkles } from 'lucide-react';
import toast from 'react-hot-toast';
import { useDispatch } from 'react-redux';
import { restaurantService } from '../../services/restaurantService';
import { foodService } from '../../services/foodService';
import { addToCart } from '../../store/cartSlice';
import { useAuth } from '../../hooks/useAuth';
import { getErrorMessage } from '../../utils/format';
import RestaurantCard from '../../components/RestaurantCard';
import FoodItemCard from '../../components/FoodItemCard';
import { CardSkeleton } from '../../components/Skeletons';

export default function HomePage() {
  const [restaurants, setRestaurants] = useState([]);
  const [foodItems, setFoodItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const { isAuthenticated, user } = useAuth();

  useEffect(() => {
    const loadHome = async () => {
      try {
        const [restRes, foodRes] = await Promise.all([
          restaurantService.list({ limit: 6 }),
          foodService.search({ limit: 6 }),
        ]);
        setRestaurants(restRes.items || []);
        setFoodItems(foodRes.items || []);
      } catch (err) {
        toast.error(getErrorMessage(err, 'Failed to load featured items'));
      } finally {
        setLoading(false);
      }
    };
    loadHome();
  }, []);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    navigate(`/menu?search=${encodeURIComponent(query.trim())}`);
  };

  const handleAddToCart = async (item) => {
    if (!isAuthenticated) {
      toast.error('Please log in as a customer to add items to cart');
      navigate('/login');
      return;
    }
    if (user?.role !== 'customer') {
      toast.error('Only customer accounts can place orders');
      return;
    }
    try {
      await dispatch(addToCart({ food_item_id: item.id, quantity: 1 })).unwrap();
      toast.success(`Added ${item.name} to cart`);
    } catch (err) {
      toast.error(typeof err === 'string' ? err : 'Could not add item to cart');
    }
  };

  return (
    <div className="space-y-12">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-orange-600 via-orange-500 to-amber-500 px-6 py-14 text-white shadow-lg sm:px-12">
        <div className="max-w-2xl space-y-5">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1 text-xs font-semibold backdrop-blur">
            <Sparkles className="h-3.5 w-3.5" /> Freshly prepared, delivered fast
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-5xl">
            Craving something delicious? Order in minutes.
          </h1>
          <p className="text-base text-orange-50 sm:text-lg">
            Explore top-rated local restaurants, filter by cuisine or price, and track your delivery live.
          </p>
          <form onSubmit={handleSearchSubmit} className="flex flex-col gap-2 sm:flex-row">
            <div className="relative flex-1">
              <Search className="absolute left-3.5 top-3.5 h-5 w-5 text-slate-400" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search pizzas, tacos, sushi..."
                className="w-full rounded-xl bg-white py-3 pl-11 pr-4 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-orange-300"
              />
            </div>
            <button
              type="submit"
              className="rounded-xl bg-slate-900 px-6 py-3 text-sm font-semibold text-white hover:bg-slate-800"
            >
              Search Food
            </button>
          </form>
        </div>
      </section>

      <section className="space-y-5">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Featured Restaurants</h2>
            <p className="text-sm text-slate-500">Top-rated kitchens open near you</p>
          </div>
          <Link
            to="/restaurants"
            className="inline-flex items-center gap-1 text-sm font-semibold text-orange-600 hover:text-orange-700"
          >
            View all <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        {loading ? (
          <CardSkeleton count={3} />
        ) : restaurants.length === 0 ? (
          <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
            No approved restaurants yet. Check back soon!
          </p>
        ) : (
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {restaurants.map((rest) => (
              <RestaurantCard key={rest.id} restaurant={rest} />
            ))}
          </div>
        )}
      </section>

      <section className="space-y-5">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Popular Dishes</h2>
            <p className="text-sm text-slate-500">Hand-picked favorites from our menu</p>
          </div>
          <Link
            to="/menu"
            className="inline-flex items-center gap-1 text-sm font-semibold text-orange-600 hover:text-orange-700"
          >
            Browse menu <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        {loading ? (
          <CardSkeleton count={3} />
        ) : foodItems.length === 0 ? (
          <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
            No dishes available yet.
          </p>
        ) : (
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {foodItems.map((item) => (
              <FoodItemCard key={item.id} item={item} onAddToCart={handleAddToCart} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
