import { useEffect, useState } from 'react';
import { Search } from 'lucide-react';
import toast from 'react-hot-toast';
import { restaurantService } from '../../services/restaurantService';
import { getErrorMessage } from '../../utils/format';
import RestaurantCard from '../../components/RestaurantCard';
import Pagination from '../../components/Pagination';
import { CardSkeleton } from '../../components/Skeletons';

export default function RestaurantsPage() {
  const [data, setData] = useState({ items: [], meta: null });
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    page: 1,
    limit: 9,
    search: '',
    cuisine: '',
    city: '',
    is_open: '',
  });

  useEffect(() => {
    const fetchList = async () => {
      setLoading(true);
      try {
        const params = { page: filters.page, limit: filters.limit };
        if (filters.search) params.search = filters.search;
        if (filters.cuisine) params.cuisine = filters.cuisine;
        if (filters.city) params.city = filters.city;
        if (filters.is_open !== '') params.is_open = filters.is_open === 'true';

        const res = await restaurantService.list(params);
        setData(res);
      } catch (err) {
        toast.error(getErrorMessage(err, 'Failed to load restaurants'));
      } finally {
        setLoading(false);
      }
    };
    fetchList();
  }, [filters]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-extrabold text-slate-900">All Restaurants</h1>
        <p className="text-sm text-slate-500">Discover approved kitchens by cuisine or city</p>
      </div>

      <div className="grid grid-cols-1 gap-3 rounded-2xl border border-slate-200 bg-white p-4 sm:grid-cols-4">
        <div className="relative">
          <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search name..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value, page: 1 })}
            className="w-full rounded-xl border border-slate-200 py-2 pl-9 pr-3 text-sm focus:border-orange-500 focus:outline-none"
          />
        </div>
        <input
          type="text"
          placeholder="Cuisine (e.g. Italian)"
          value={filters.cuisine}
          onChange={(e) => setFilters({ ...filters, cuisine: e.target.value, page: 1 })}
          className="rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-orange-500 focus:outline-none"
        />
        <input
          type="text"
          placeholder="City (e.g. Austin)"
          value={filters.city}
          onChange={(e) => setFilters({ ...filters, city: e.target.value, page: 1 })}
          className="rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-orange-500 focus:outline-none"
        />
        <select
          value={filters.is_open}
          onChange={(e) => setFilters({ ...filters, is_open: e.target.value, page: 1 })}
          className="rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-orange-500 focus:outline-none"
        >
          <option value="">All Status</option>
          <option value="true">Open Now</option>
          <option value="false">Closed</option>
        </select>
      </div>

      {loading ? (
        <CardSkeleton count={6} />
      ) : data.items.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center text-slate-500">
          No restaurants matched your filters.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((rest) => (
              <RestaurantCard key={rest.id} restaurant={rest} />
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
