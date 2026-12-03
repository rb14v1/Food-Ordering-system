import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { Trash2 } from 'lucide-react';
import { restaurantService } from '../../services/restaurantService';
import { foodService } from '../../services/foodService';
import { uploadService } from '../../services/uploadService';
import { formatCurrency, getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function FoodManagementPage() {
  const [restaurant, setRestaurant] = useState(null);
  const [categories, setCategories] = useState([]);
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const { register, handleSubmit, reset, setValue } = useForm({
    defaultValues: { preparation_time_mins: 15, is_veg: false },
  });

  const loadData = async () => {
    try {
      const rest = await restaurantService.getMine();
      setRestaurant(rest);
      const [catRes, foodRes] = await Promise.all([
        restaurantService.listCategories(rest.id),
        foodService.search({ restaurant_id: rest.id, available_only: false, limit: 100 }),
      ]);
      setCategories(catRes.items || []);
      setItems(foodRes.items || []);
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to load menu items'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const onCreate = async (data) => {
    if (!restaurant) return;
    try {
      await foodService.create(restaurant.id, {
        category_id: data.category_id,
        name: data.name,
        description: data.description,
        price_cents: Math.round(Number(data.price_dollars) * 100),
        preparation_time_mins: Number(data.preparation_time_mins || 15),
        is_veg: Boolean(data.is_veg),
        image_url: data.image_url || undefined,
      });
      toast.success('Food item added');
      reset();
      loadData();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to add food item'));
    }
  };

  const toggleAvailability = async (item) => {
    try {
      await foodService.update(item.id, { is_available: !item.is_available });
      toast.success('Availability updated');
      loadData();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Update failed'));
    }
  };

  const onDelete = async (id) => {
    try {
      await foodService.remove(id);
      toast.success('Item deleted');
      loadData();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Delete failed'));
    }
  };

  if (loading) return <PageLoader label="Loading food items..." />;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Food Management</h1>

      <form
        onSubmit={handleSubmit(onCreate)}
        className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5"
      >
        <h2 className="text-base font-bold text-slate-900">Add New Dish</h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <select
            {...register('category_id', { required: true })}
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="">Select Category...</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          <input
            {...register('name', { required: true })}
            placeholder="Dish name"
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            type="number"
            step="0.01"
            min="0.5"
            {...register('price_dollars', { required: true })}
            placeholder="Price ($ e.g. 12.99)"
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <input
            {...register('description', { required: true })}
            placeholder="Short description"
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm sm:col-span-2"
          />
          <div>
            <input
              {...register('image_url')}
              placeholder="Image URL (optional)"
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              type="file"
              accept="image/*"
              disabled={uploading}
              onChange={async (e) => {
                const file = e.target.files?.[0];
                if (!file) return;
                setUploading(true);
                try {
                  const url = await uploadService.uploadImage(file);
                  setValue('image_url', url);
                  toast.success('Dish image uploaded');
                } catch (err) {
                  toast.error(getErrorMessage(err, 'Image upload failed'));
                } finally {
                  setUploading(false);
                }
              }}
              className="mt-1.5 block w-full text-xs text-slate-500 file:mr-2 file:rounded-lg file:border-0 file:bg-orange-50 file:px-2.5 file:py-1 file:text-xs file:font-semibold file:text-orange-700"
            />
          </div>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input type="checkbox" {...register('is_veg')} /> Vegetarian
          </label>
          <button
            type="submit"
            className="rounded-xl bg-orange-600 px-5 py-2 text-sm font-semibold text-white hover:bg-orange-700"
          >
            Add Food Item
          </button>
        </div>
      </form>

      <div className="space-y-2">
        {items.map((item) => (
          <div
            key={item.id}
            className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4"
          >
            <div>
              <p className="font-bold text-slate-900">{item.name}</p>
              <p className="text-xs text-slate-500">
                {formatCurrency(item.price_cents)} • {item.is_veg ? 'Veg' : 'Non-Veg'}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={() => toggleAvailability(item)}
                className={`rounded-xl px-3 py-1.5 text-xs font-semibold ${
                  item.is_available
                    ? 'bg-emerald-100 text-emerald-800'
                    : 'bg-slate-200 text-slate-600'
                }`}
              >
                {item.is_available ? 'Available' : 'Sold Out'}
              </button>
              <button
                onClick={() => onDelete(item.id)}
                className="rounded-lg p-2 text-slate-400 hover:bg-red-50 hover:text-red-600"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
