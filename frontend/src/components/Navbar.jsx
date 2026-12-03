import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import {
  ShoppingBag,
  UtensilsCrossed,
  User,
  LogOut,
  Menu,
  X,
  LayoutDashboard,
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

export default function Navbar() {
  const { user, isAuthenticated, signOut } = useAuth();
  const cartTotal = useSelector((state) => state.cart.data?.total_items || 0);
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    signOut();
    navigate('/login');
  };

  const dashboardPath =
    user?.role === 'super_admin'
      ? '/super-admin'
      : user?.role === 'restaurant_admin'
      ? '/restaurant-admin'
      : null;

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2 text-xl font-bold text-orange-600">
          <UtensilsCrossed className="h-6 w-6" />
          <span>CraveDash</span>
        </Link>

        <nav className="hidden items-center gap-6 text-sm font-medium text-slate-700 md:flex">
          <Link to="/" className="hover:text-orange-600">
            Home
          </Link>
          <Link to="/restaurants" className="hover:text-orange-600">
            Restaurants
          </Link>
          <Link to="/menu" className="hover:text-orange-600">
            Food Menu
          </Link>
          {isAuthenticated && user?.role === 'customer' && (
            <Link to="/orders" className="hover:text-orange-600">
              My Orders
            </Link>
          )}
          {dashboardPath && (
            <Link
              to={dashboardPath}
              className="inline-flex items-center gap-1 text-orange-600 hover:text-orange-700"
            >
              <LayoutDashboard className="h-4 w-4" />
              Dashboard
            </Link>
          )}
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          {(!isAuthenticated || user?.role === 'customer') && (
            <Link
              to="/cart"
              className="relative inline-flex items-center gap-1.5 rounded-full border border-slate-200 px-3.5 py-2 text-sm font-medium text-slate-700 hover:border-orange-300 hover:bg-orange-50"
            >
              <ShoppingBag className="h-4 w-4 text-orange-600" />
              <span>Cart</span>
              {cartTotal > 0 && (
                <span className="ml-1 inline-flex h-5 min-w-5 items-center justify-center rounded-full bg-orange-600 px-1.5 text-xs font-bold text-white">
                  {cartTotal}
                </span>
              )}
            </Link>
          )}

          {isAuthenticated ? (
            <div className="flex items-center gap-2">
              <Link
                to="/profile"
                className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3.5 py-2 text-sm font-medium text-slate-800 hover:bg-slate-200"
              >
                <User className="h-4 w-4" />
                <span>{user?.full_name?.split(' ')[0] || 'Profile'}</span>
              </Link>
              <button
                onClick={handleLogout}
                title="Sign out"
                className="inline-flex items-center rounded-full p-2 text-slate-500 hover:bg-red-50 hover:text-red-600"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                to="/login"
                className="rounded-lg px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
              >
                Log in
              </Link>
              <Link
                to="/register"
                className="rounded-lg bg-orange-600 px-4 py-2 text-sm font-semibold text-white hover:bg-orange-700"
              >
                Sign up
              </Link>
            </div>
          )}
        </div>

        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
          aria-label="Toggle Menu"
        >
          {mobileOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {mobileOpen && (
        <div className="border-t border-slate-200 bg-white px-4 py-3 md:hidden">
          <div className="flex flex-col gap-2 text-sm font-medium">
            <Link to="/" onClick={() => setMobileOpen(false)} className="py-2">
              Home
            </Link>
            <Link to="/restaurants" onClick={() => setMobileOpen(false)} className="py-2">
              Restaurants
            </Link>
            <Link to="/menu" onClick={() => setMobileOpen(false)} className="py-2">
              Food Menu
            </Link>
            {isAuthenticated && user?.role === 'customer' && (
              <>
                <Link to="/cart" onClick={() => setMobileOpen(false)} className="py-2">
                  Cart ({cartTotal})
                </Link>
                <Link to="/orders" onClick={() => setMobileOpen(false)} className="py-2">
                  My Orders
                </Link>
              </>
            )}
            {dashboardPath && (
              <Link
                to={dashboardPath}
                onClick={() => setMobileOpen(false)}
                className="py-2 text-orange-600"
              >
                Admin Dashboard
              </Link>
            )}
            {isAuthenticated ? (
              <>
                <Link to="/profile" onClick={() => setMobileOpen(false)} className="py-2">
                  Profile
                </Link>
                <button
                  onClick={() => {
                    setMobileOpen(false);
                    handleLogout();
                  }}
                  className="py-2 text-left text-red-600"
                >
                  Sign out
                </button>
              </>
            ) : (
              <div className="flex gap-2 pt-2">
                <Link
                  to="/login"
                  onClick={() => setMobileOpen(false)}
                  className="flex-1 rounded-lg border border-slate-300 py-2 text-center"
                >
                  Log in
                </Link>
                <Link
                  to="/register"
                  onClick={() => setMobileOpen(false)}
                  className="flex-1 rounded-lg bg-orange-600 py-2 text-center text-white"
                >
                  Sign up
                </Link>
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
