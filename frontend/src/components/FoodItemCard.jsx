import { Link } from 'react-router-dom';
import { Clock, Plus } from 'lucide-react';
import { FALLBACK_FOOD_IMG, formatCurrency } from '../utils/format';

export default function FoodItemCard({ item, onAddToCart, adding = false }) {
  return (
    <div className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white transition hover:shadow-md">
      <Link to={`/food/${item.id}`} className="relative h-40 w-full overflow-hidden bg-slate-100">
        <img
          src={item.image_url || FALLBACK_FOOD_IMG}
          alt={item.name}
          loading="lazy"
          className="h-full w-full object-cover transition duration-300 hover:scale-105"
        />
        <span
          className={`absolute left-3 top-3 rounded-full px-2 py-0.5 text-[11px] font-bold ${
            item.is_veg
              ? 'bg-emerald-600 text-white'
              : 'bg-rose-600 text-white'
          }`}
        >
          {item.is_veg ? 'VEG' : 'NON-VEG'}
        </span>
      </Link>
      <div className="flex flex-1 flex-col justify-between p-4">
        <div>
          <Link
            to={`/food/${item.id}`}
            className="text-base font-bold text-slate-900 hover:text-orange-600"
          >
            {item.name}
          </Link>
          <p className="mt-1 line-clamp-2 text-sm text-slate-600">{item.description}</p>
        </div>
        <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
          <div>
            <p className="text-base font-extrabold text-slate-900">
              {formatCurrency(item.price_cents)}
            </p>
            <p className="inline-flex items-center gap-1 text-xs text-slate-500">
              <Clock className="h-3 w-3" /> {item.preparation_time_mins} mins
            </p>
          </div>
          {onAddToCart && (
            <button
              disabled={!item.is_available || adding}
              onClick={() => onAddToCart(item)}
              className="inline-flex items-center gap-1 rounded-xl bg-orange-600 px-3 py-2 text-xs font-semibold text-white hover:bg-orange-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              <Plus className="h-4 w-4" />
              {item.is_available ? 'Add' : 'Sold Out'}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
