import { UtensilsCrossed } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 py-8 text-sm text-slate-500 sm:flex-row sm:px-6 lg:px-8">
        <div className="flex items-center gap-2 font-semibold text-slate-800">
          <UtensilsCrossed className="h-5 w-5 text-orange-600" />
          <span>CraveDash</span>
        </div>
        <div className="flex gap-6">
          <Link to="/restaurants" className="hover:text-orange-600">
            Restaurants
          </Link>
          <Link to="/menu" className="hover:text-orange-600">
            Menu
          </Link>
          <Link to="/register" className="hover:text-orange-600">
            Partner with us
          </Link>
        </div>
        <p>© {new Date().getFullYear()} CraveDash. All rights reserved.</p>
      </div>
    </footer>
  );
}
