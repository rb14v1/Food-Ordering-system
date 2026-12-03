import { Link } from 'react-router-dom';
import { MapPin, Star } from 'lucide-react';
import { FALLBACK_RESTAURANT_IMG } from '../utils/format';

export default function RestaurantCard({ restaurant }) {
  return (
    <Link
      to={`/restaurants/${restaurant.id}`}
      className="group flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white transition hover:-translate-y-0.5 hover:shadow-md"
    >
      <div className="relative h-44 w-full overflow-hidden bg-slate-100">
        <img
          src={restaurant.image_url || FALLBACK_RESTAURANT_IMG}
          alt={restaurant.name}
          loading="lazy"
          className="h-full w-full object-cover transition duration-300 group-hover:scale-105"
        />
        <span
          className={`absolute right-3 top-3 rounded-full px-2.5 py-1 text-xs font-semibold ${
            restaurant.is_open
              ? 'bg-emerald-500 text-white'
              : 'bg-slate-800/80 text-white'
          }`}
        >
          {restaurant.is_open ? 'Open' : 'Closed'}
        </span>
      </div>
      <div className="flex flex-1 flex-col justify-between p-4">
        <div>
          <div className="flex items-start justify-between gap-2">
            <h3 className="text-lg font-bold text-slate-900 group-hover:text-orange-600">
              {restaurant.name}
            </h3>
            <span className="inline-flex items-center gap-1 rounded-lg bg-amber-50 px-2 py-0.5 text-xs font-bold text-amber-700">
              <Star className="h-3.5 w-3.5 fill-amber-500 text-amber-500" />
              {Number(restaurant.avg_rating || 0).toFixed(1)}
            </span>
          </div>
          <p className="mt-1 line-clamp-2 text-sm text-slate-600">
            {restaurant.description}
          </p>
        </div>
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500">
          <span className="inline-flex items-center gap-1">
            <MapPin className="h-3.5 w-3.5 text-slate-400" />
            {restaurant.city}
          </span>
          <span className="font-medium text-orange-600">
            {(restaurant.cuisines || []).slice(0, 2).join(' • ')}
          </span>
        </div>
      </div>
    </Link>
  );
}
