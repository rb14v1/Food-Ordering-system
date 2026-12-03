import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { useDispatch } from 'react-redux';
import toast from 'react-hot-toast';
import { MapPin, Trash2 } from 'lucide-react';
import { authService } from '../../services/authService';
import { setUser } from '../../store/authSlice';
import { getErrorMessage } from '../../utils/format';
import { PageLoader } from '../../components/Skeletons';

export default function ProfilePage() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const dispatch = useDispatch();

  const { register: regProfile, handleSubmit: handleProfileSubmit, reset: resetProfile } =
    useForm();
  const { register: regAddr, handleSubmit: handleAddrSubmit, reset: resetAddr } = useForm();

  useEffect(() => {
    authService
      .getProfile()
      .then((res) => {
        setProfile(res);
        resetProfile({ full_name: res.full_name, phone: res.phone || '' });
      })
      .catch((err) => toast.error(getErrorMessage(err, 'Failed to load profile')))
      .finally(() => setLoading(false));
  }, [resetProfile]);

  const onUpdateProfile = async (data) => {
    try {
      const updated = await authService.updateProfile(data);
      setProfile(updated);
      dispatch(setUser(updated));
      toast.success('Profile updated');
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to update profile'));
    }
  };

  const onAddAddress = async (data) => {
    try {
      const updated = await authService.addAddress(data);
      setProfile(updated);
      resetAddr();
      toast.success('Address added');
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to add address'));
    }
  };

  const onDeleteAddress = async (addressId) => {
    try {
      const updated = await authService.deleteAddress(addressId);
      setProfile(updated);
      toast.success('Address removed');
    } catch (err) {
      toast.error(getErrorMessage(err, 'Failed to remove address'));
    }
  };

  if (loading) return <PageLoader label="Loading profile..." />;
  if (!profile) return null;

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <h1 className="text-3xl font-extrabold text-slate-900">My Profile</h1>

      <form
        onSubmit={handleProfileSubmit(onUpdateProfile)}
        className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6"
      >
        <h2 className="text-lg font-bold text-slate-900">Personal Information</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-sm font-medium text-slate-700">Full Name</label>
            <input
              {...regProfile('full_name', { required: true })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Phone</label>
            <input
              {...regProfile('phone')}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>
        <button
          type="submit"
          className="rounded-xl bg-orange-600 px-5 py-2 text-sm font-semibold text-white hover:bg-orange-700"
        >
          Save Changes
        </button>
      </form>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div className="space-y-3 rounded-2xl border border-slate-200 bg-white p-6">
          <h2 className="text-lg font-bold text-slate-900">Saved Addresses</h2>
          {profile.addresses?.length === 0 ? (
            <p className="text-sm text-slate-500">No saved addresses yet.</p>
          ) : (
            profile.addresses?.map((addr) => (
              <div
                key={addr.id}
                className="flex items-start justify-between rounded-xl border border-slate-100 bg-slate-50 p-3"
              >
                <div className="text-sm">
                  <p className="inline-flex items-center gap-1 font-bold text-slate-900">
                    <MapPin className="h-3.5 w-3.5 text-orange-600" /> {addr.label}
                  </p>
                  <p className="text-slate-600">
                    {addr.street}, {addr.city} {addr.postal_code}
                  </p>
                </div>
                <button
                  onClick={() => onDeleteAddress(addr.id)}
                  className="text-slate-400 hover:text-red-600"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))
          )}
        </div>

        <form
          onSubmit={handleAddrSubmit(onAddAddress)}
          className="space-y-3 rounded-2xl border border-slate-200 bg-white p-6"
        >
          <h2 className="text-lg font-bold text-slate-900">Add New Address</h2>
          <input
            {...regAddr('label', { required: true })}
            placeholder="Label (e.g. Home)"
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            {...regAddr('street', { required: true })}
            placeholder="Street address"
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="grid grid-cols-2 gap-2">
            <input
              {...regAddr('city', { required: true })}
              placeholder="City"
              className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              {...regAddr('postal_code', { required: true })}
              placeholder="Postal Code"
              className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <label className="flex items-center gap-2 text-sm text-slate-600">
            <input type="checkbox" {...regAddr('is_default')} /> Set as default address
          </label>
          <button
            type="submit"
            className="w-full rounded-xl bg-slate-900 py-2 text-sm font-semibold text-white hover:bg-slate-800"
          >
            Add Address
          </button>
        </form>
      </div>
    </div>
  );
}
