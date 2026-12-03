import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Search } from 'lucide-react';
import toast from 'react-hot-toast';
import { useDispatch } from 'react-redux';
import { foodService } from '../../services/foodService';
import { addToCart } from '../../store/cartSlice';
import { useAuth } from '../../hooks/useAuth';
import { getErrorMessage } from '../../utils/format';
import FoodItemCard from '../../components/FoodItemCard';
import Pagination from '../../components/Pagination';
import { CardSkeleton } from '../../components/Skeletons';

export default function FoodMenuPage() {
  const [searchParams] = useSearchParams();
  const [data, setData] = useState({ items: [], meta: null });
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    page: 1,
    limit: 12,
    search: searchParams.get('search') || '',
    maxPriceDollars: '',
    is_veg: '',
    sort_by: 'created_at',
    sort_order: 'desc',
  });

  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuth();

  useEffect(() => {
    const loadMenu = async () => {
      setLoading(true);
      try {
        const params = {
          page: filters.page,
          limit: filters.limit,
          sort_by: filters.sort_by,
          sort_order: filters.sort_order,
        };
        if (filters.search) params.search = filters.search;
        if (filters.maxPriceDollars) {
          params.max_price_cents = Math.round(Number(filters.maxPriceDollars) * 100);
        }
        if (filters.is_veg !== '') params.is_veg = filters.is_veg === 'true';

        const res = await foodService.search(params);
        setData(res);
      } catch (err) {
        toast.error(getErrorMessage(err, 'Failed to load food menu'));
      } finally {
        setLoading(false);
      }
    };
    loadMenu();
  }, [filters]);

  const handleAddToCart = async (item) => {
    if (!isAuthenticated) {
      toast.error('Please log in to add items to cart');
      navigate('/login');
      return;
    }
    if (user?.role !== 'customer') {
      toast.error('Only customer accounts can add items to cart');
      return;
    }
    try {
      await dispatch(addToCart({ food_item_id: item.id, quantity: 1 })).unwrap();
      toast.success(`Added ${item.name} to cart`);
    } catch (err) {
      toast.error(typeof err === 'string' ? err : 'Could not add item');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-extrabold text-slate-900">Food Menu</h1>
        <p className="text-sm text-slate-500">Search dishes across all approved restaurants</p>
      </div>

      <div className="grid grid-cols-1 gap-3 rounded-2xl border border-slate-200 bg-white p-4 sm:grid-cols-4">
        <div className="relative">
          <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search dish name..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value, page: 1 })}
            className="w-full rounded-xl border border-slate-200 py-2 pl-9 pr-3 text-sm focus:border-orange-500 focus:outline-none"
          />
        </div>
        <input
          type="number"
          min="1"
          placeholder="Max price ($)"
          value={filters.maxPriceDollars}
          onChange={(e) =>
            setFilters({ ...filters, maxPriceDollars: e.target.value, page: 1 })
          }
          className="rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-orange-500 focus:outline-none"
        />
        <select
          value={filters.is_veg}
          onChange={(e) => setFilters({ ...filters, is_veg: e.target.value, page: 1 })}
          className="rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-orange-500 focus:outline-none"
        >
          <option value="">All Dietary</option>
          <option value="true">Vegetarian Only</option>
          <option value="false">Non-Vegetarian</option>
        </select>
        <select
          value={`${filters.sort_by}:${filters.sort_order}`}
          onChange={(e) => {
            const [sort_by, sort_order] = e.target.value.split(':');
            setFilters({ ...filters, sort_by, sort_order, page: 1 });
          }}
          className="rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-orange-500 focus:outline-none"
        >
          <option value="created_at:desc">Newest First</option>
          <option value="price_cents:asc">Price: Low to High</option>
          <option value="price_cents:desc">Price: High to Low</option>
          <option value="name:asc">Name: A-Z</option>
        </select>
      </div>

      {loading ? (
        <CardSkeleton count={6} />
      ) : data.items.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center text-slate-500">
          No dishes matched your filters.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((item) => (
              <FoodItemCard key={item.id} item={item} onAddToCart={handleAddToCart} />
            ))}
          </div>
          <Pagination
            meta={data.meta}
            onPageChange={(page) => setFilters({ ...filters, page })}
          />
        </>
      )}
    </div>
  );
}
