import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { MapPin, Phone, Star } from 'lucide-react';
import toast from 'react-hot-toast';
import { useDispatch } from 'react-redux';
import { restaurantService } from '../../services/restaurantService';
import { foodService } from '../../services/foodService';
import { addToCart } from '../../store/cartSlice';
import { useAuth } from '../../hooks/useAuth';
import { FALLBACK_RESTAURANT_IMG, formatDate, getErrorMessage } from '../../utils/format';
import FoodItemCard from '../../components/FoodItemCard';
import { PageLoader } from '../../components/Skeletons';

export default function RestaurantDetailsPage() {
  const { id } = useParams();
  const [restaurant, setRestaurant] = useState(null);
  const [categories, setCategories] = useState([]);
  const [items, setItems] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [selectedCat, setSelectedCat] = useState('');
  const [loading, setLoading] = useState(true);

  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuth();

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const [rest, catRes, foodRes, revRes] = await Promise.all([
          restaurantService.getById(id),
          restaurantService.listCategories(id),
          foodService.search({ restaurant_id: id, limit: 100 }),
          restaurantService.listReviews(id, { limit: 10 }),
        ]);
        setRestaurant(rest);
        setCategories(catRes.items || []);
        setItems(foodRes.items || []);
        setReviews(revRes.items || []);
      } catch (err) {
        toast.error(getErrorMessage(err, 'Failed to load restaurant'));
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  const handleAddToCart = async (item) => {
    if (!isAuthenticated) {
      toast.error('Please log in to add items to your cart');
      navigate('/login');
      return;
    }
    if (user?.role !== 'customer') {
      toast.error('Only customers can add items to cart');
      return;
    }
    try {
      await dispatch(addToCart({ food_item_id: item.id, quantity: 1 })).unwrap();
      toast.success(`Added ${item.name} to cart`);
    } catch (err) {
      toast.error(typeof err === 'string' ? err : 'Could not add item');
    }
  };

  if (loading) return <PageLoader label="Loading restaurant..." />;
  if (!restaurant) return <p className="text-center text-slate-500">Restaurant not found.</p>;

  const visibleItems = selectedCat
    ? items.filter((item) => item.category_id === selectedCat)
    : items;

  return (
    <div className="space-y-8">
      <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
        <div className="h-56 w-full bg-slate-200 sm:h-72">
          <img
            src={restaurant.image_url || FALLBACK_RESTAURANT_IMG}
            alt={restaurant.name}
            className="h-full w-full object-cover"
          />
        </div>
        <div className="p-6 sm:p-8">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h1 className="text-3xl font-extrabold text-slate-900">{restaurant.name}</h1>
              <p className="mt-1 text-sm text-slate-600">{restaurant.description}</p>
              <div className="mt-3 flex flex-wrap gap-4 text-sm text-slate-500">
                <span className="inline-flex items-center gap-1">
                  <MapPin className="h-4 w-4 text-orange-600" />
                  {restaurant.address}, {restaurant.city}
                </span>
                <span className="inline-flex items-center gap-1">
                  <Phone className="h-4 w-4 text-orange-600" />
                  {restaurant.phone}
                </span>
              </div>
            </div>
            <div className="flex items-center gap-2 rounded-2xl bg-amber-50 px-4 py-2 text-amber-800">
              <Star className="h-5 w-5 fill-amber-500 text-amber-500" />
              <span className="text-lg font-extrabold">
                {Number(restaurant.avg_rating || 0).toFixed(1)}
              </span>
              <span className="text-xs">({restaurant.review_count || 0} reviews)</span>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setSelectedCat('')}
          className={`rounded-full px-4 py-1.5 text-sm font-medium ${
            selectedCat === ''
              ? 'bg-orange-600 text-white'
              : 'bg-white text-slate-700 border border-slate-200'
          }`}
        >
          All Categories
        </button>
        {categories.map((cat) => (
          <button
            key={cat.id}
            onClick={() => setSelectedCat(cat.id)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium ${
              selectedCat === cat.id
                ? 'bg-orange-600 text-white'
                : 'bg-white text-slate-700 border border-slate-200'
            }`}
          >
            {cat.name}
          </button>
        ))}
      </div>

      <section className="space-y-4">
        <h2 className="text-xl font-bold text-slate-900">Menu</h2>
        {visibleItems.length === 0 ? (
          <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
            No food items in this category yet.
          </p>
        ) : (
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {visibleItems.map((item) => (
              <FoodItemCard key={item.id} item={item} onAddToCart={handleAddToCart} />
            ))}
          </div>
        )}
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-bold text-slate-900">Customer Reviews</h2>
        {reviews.length === 0 ? (
          <p className="text-sm text-slate-500">No reviews yet.</p>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {reviews.map((rev) => (
              <div key={rev.id} className="rounded-2xl border border-slate-200 bg-white p-4">
                <div className="flex items-center justify-between">
                  <span className="inline-flex items-center gap-1 font-bold text-amber-600">
                    <Star className="h-4 w-4 fill-amber-500 text-amber-500" />
                    {rev.rating}/5
                  </span>
                  <span className="text-xs text-slate-400">{formatDate(rev.created_at)}</span>
                </div>
                {rev.comment && <p className="mt-2 text-sm text-slate-700">{rev.comment}</p>}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
