import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Store,
  Utensils,
  Tags,
  ClipboardList,
  BarChart3,
  Users,
  LogOut,
  ArrowLeft,
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

const RESTAURANT_LINKS = [
  { to: '/restaurant-admin', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/restaurant-admin/profile', label: 'Restaurant Profile', icon: Store },
  { to: '/restaurant-admin/categories', label: 'Categories', icon: Tags },
  { to: '/restaurant-admin/food', label: 'Food Items', icon: Utensils },
  { to: '/restaurant-admin/orders', label: 'Orders', icon: ClipboardList },
  { to: '/restaurant-admin/analytics', label: 'Sales Analytics', icon: BarChart3 },
];

const SUPER_LINKS = [
  { to: '/super-admin', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/super-admin/restaurants', label: 'Restaurants', icon: Store },
  { to: '/super-admin/customers', label: 'Customers & Users', icon: Users },
  { to: '/super-admin/orders', label: 'Order Monitoring', icon: ClipboardList },
  { to: '/super-admin/analytics', label: 'System Analytics', icon: BarChart3 },
];

export default function AdminLayout({ mode = 'restaurant' }) {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  const links = mode === 'super' ? SUPER_LINKS : RESTAURANT_LINKS;
  const title = mode === 'super' ? 'Super Admin' : 'Restaurant Portal';

  const handleLogout = () => {
    signOut();
    navigate('/login');
  };

  return (
    <div className="flex min-h-screen bg-slate-100">
      <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white md:flex">
        <div className="border-b border-slate-200 px-6 py-5">
          <p className="text-xs font-bold uppercase tracking-wider text-orange-600">
            CraveDash
          </p>
          <h2 className="text-lg font-extrabold text-slate-900">{title}</h2>
        </div>
        <nav className="flex-1 space-y-1 p-4">
          {links.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                    isActive
                      ? 'bg-orange-50 text-orange-700'
                      : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </NavLink>
            );
          })}
        </nav>
        <div className="border-t border-slate-200 p-4 space-y-2">
          <Link
            to="/"
            className="flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-50"
          >
            <ArrowLeft className="h-4 w-4" /> Back to Storefront
          </Link>
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
          >
            <LogOut className="h-4 w-4" /> Sign Out
          </button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
          <div className="flex items-center gap-3 md:hidden">
            <span className="font-bold text-orange-600">{title}</span>
          </div>
          <div className="hidden text-sm text-slate-500 md:block">
            Signed in as <span className="font-semibold text-slate-800">{user?.full_name}</span>
          </div>
          <div className="flex items-center gap-3 md:hidden">
            <Link to="/" className="text-xs font-medium text-slate-600">
              Storefront
            </Link>
            <button onClick={handleLogout} className="text-xs font-medium text-red-600">
              Logout
            </button>
          </div>
        </header>

        <div className="flex gap-2 overflow-x-auto border-b border-slate-200 bg-white px-4 py-2 md:hidden">
          {links.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `whitespace-nowrap rounded-lg px-3 py-1.5 text-xs font-semibold ${
                  isActive ? 'bg-orange-600 text-white' : 'bg-slate-100 text-slate-700'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </div>

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
