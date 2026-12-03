import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { restaurantService } from '../../services/restaurantService';
import { uploadService } from '../../services/uploadService';
import { getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function RestaurantProfilePage() {
  const [existing, setExisting] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const { register, handleSubmit, reset, setValue } = useForm();

  useEffect(() => {
    restaurantService
      .getMine()
      .then((res) => {
        setExisting(res);
        reset({
          ...res,
          cuisines: (res.cuisines || []).join(', '),
        });
      })
      .catch(() => setExisting(null))
      .finally(() => setLoading(false));
  }, [reset]);

  const onSubmit = async (data) => {
    const payload = {
      name: data.name,
      description: data.description,
      cuisines: data.cuisines
        .split(',')
        .map((c) => c.trim())
        .filter(Boolean),
      address: data.address,
      city: data.city,
      phone: data.phone,
      image_url: data.image_url || undefined,
    };

    try {
      if (existing) {
        const updated = await restaurantService.update(existing.id, {
          ...payload,
          is_open: Boolean(data.is_open),
        });
        setExisting(updated);
        toast.success('Restaurant profile updated');
      } else {
        const created = await restaurantService.create(payload);
        setExisting(created);
        toast.success('Restaurant created (pending Super Admin approval)');
      }
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to save restaurant profile'));
    }
  };

  if (loading) return <PageLoader label="Loading profile..." />;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-extrabold text-slate-900">
        {existing ? 'Manage Restaurant Profile' : 'Register Your Restaurant'}
      </h1>

      <form
        onSubmit={handleSubmit(onSubmit)}
        className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6"
      >
        <div>
          <label className="block text-sm font-medium text-slate-700">Restaurant Name</label>
          <input
            {...register('name', { required: true })}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Description</label>
          <textarea
            rows={3}
            {...register('description', { required: true })}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">
            Cuisines (comma-separated)
          </label>
          <input
            {...register('cuisines', { required: true })}
            placeholder="Italian, Pizza, Pasta"
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-sm font-medium text-slate-700">Address</label>
            <input
              {...register('address', { required: true })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">City</label>
            <input
              {...register('city', { required: true })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-sm font-medium text-slate-700">Phone</label>
            <input
              {...register('phone', { required: true })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">
              Image URL or Upload
            </label>
            <input
              {...register('image_url')}
              placeholder="https://..."
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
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
                  toast.success('Image uploaded');
                } catch (err) {
                  toast.error(getErrorMessage(err, 'Image upload failed'));
                } finally {
                  setUploading(false);
                }
              }}
              className="mt-2 block w-full text-xs text-slate-500 file:mr-3 file:rounded-lg file:border-0 file:bg-orange-50 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-orange-700"
            />
          </div>
        </div>
        {existing && (
          <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <input type="checkbox" {...register('is_open')} /> Accepting orders (Open)
          </label>
        )}
        <button
          type="submit"
          className="rounded-xl bg-orange-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-orange-700"
        >
          {existing ? 'Update Profile' : 'Create Restaurant'}
        </button>
      </form>
    </div>
  );
}
