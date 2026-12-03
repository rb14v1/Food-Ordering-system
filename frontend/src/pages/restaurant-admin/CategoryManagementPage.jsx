import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { Trash2 } from 'lucide-react';
import { restaurantService } from '../../services/restaurantService';
import { getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function CategoryManagementPage() {
  const [restaurant, setRestaurant] = useState(null);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const { register, handleSubmit, reset } = useForm();

  const loadData = async () => {
    try {
      const rest = await restaurantService.getMine();
      setRestaurant(rest);
      const cats = await restaurantService.listCategories(rest.id, { active_only: false });
      setCategories(cats.items || []);
    } catch (err) {
      toast.error(getErrorMessage(err, 'Create a restaurant profile first'));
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
      await restaurantService.createCategory(restaurant.id, {
        name: data.name,
        description: data.description,
        display_order: Number(data.display_order || 0),
      });
      toast.success('Category created');
      reset();
      loadData();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to create category'));
    }
  };

  const onDelete = async (id) => {
    try {
      await restaurantService.deleteCategory(id);
      toast.success('Category deleted');
      loadData();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to delete category'));
    }
  };

  if (loading) return <PageLoader label="Loading categories..." />;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">Category Management</h1>

      <form
        onSubmit={handleSubmit(onCreate)}
        className="grid grid-cols-1 gap-3 rounded-2xl border border-slate-200 bg-white p-5 sm:grid-cols-4"
      >
        <input
          {...register('name', { required: true })}
          placeholder="Category name (e.g. Pizzas)"
          className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          {...register('description')}
          placeholder="Description (optional)"
          className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          type="number"
          {...register('display_order')}
          placeholder="Order (0)"
          className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
        />
        <button
          type="submit"
          className="rounded-xl bg-orange-600 px-4 py-2 text-sm font-semibold text-white hover:bg-orange-700"
        >
          Add Category
        </button>
      </form>

      <div className="space-y-2">
        {categories.map((cat) => (
          <div
            key={cat.id}
            className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4"
          >
            <div>
              <p className="font-bold text-slate-900">{cat.name}</p>
              {cat.description && <p className="text-xs text-slate-500">{cat.description}</p>}
            </div>
            <button
              onClick={() => onDelete(cat.id)}
              className="rounded-lg p-2 text-slate-400 hover:bg-red-50 hover:text-red-600"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
