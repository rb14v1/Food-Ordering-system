import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { MemoryRouter } from 'react-router-dom';
import { configureStore } from '@reduxjs/toolkit';
import authReducer from '../store/authSlice';
import cartReducer from '../store/cartSlice';
import App from '../App';

vi.mock('../services/restaurantService', () => ({
  restaurantService: {
    list: vi.fn().mockResolvedValue({ items: [], meta: { page: 1, limit: 6, total: 0, total_pages: 1 } }),
    getById: vi.fn(),
    listCategories: vi.fn().mockResolvedValue({ items: [] }),
    listReviews: vi.fn().mockResolvedValue({ items: [] }),
  },
}));

vi.mock('../services/foodService', () => ({
  foodService: {
    search: vi.fn().mockResolvedValue({ items: [], meta: { page: 1, limit: 6, total: 0, total_pages: 1 } }),
  },
}));

function renderWithProviders(initialEntries = ['/'], preloadedState = {}) {
  const store = configureStore({
    reducer: { auth: authReducer, cart: cartReducer },
    preloadedState,
  });
  return render(
    <Provider store={store}>
      <MemoryRouter initialEntries={initialEntries}>
        <App />
      </MemoryRouter>
    </Provider>
  );
}

describe('CraveDash Frontend Integration & UI Tests', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('renders Home page hero and navigation links', async () => {
    renderWithProviders(['/']);
    expect(screen.getByText(/Craving something delicious/i)).toBeInTheDocument();
    expect(screen.getAllByRole('link', { name: /Restaurants/i }).length).toBeGreaterThan(0);
    expect(screen.getAllByRole('link', { name: /Food Menu/i }).length).toBeGreaterThan(0);
    await waitFor(() => {
      expect(screen.getByText(/Featured Restaurants/i)).toBeInTheDocument();
    });
  });

  it('validates Login form inputs before submitting', async () => {
    renderWithProviders(['/login']);
    fireEvent.click(screen.getByRole('button', { name: /Sign In/i }));
    await waitFor(() => {
      expect(screen.getByText(/Email is required/i)).toBeInTheDocument();
      expect(screen.getByText(/Password is required/i)).toBeInTheDocument();
    });
  });

  it('validates Register form inputs', async () => {
    renderWithProviders(['/register']);
    fireEvent.click(screen.getByRole('button', { name: /Create Account/i }));
    await waitFor(() => {
      expect(screen.getByText(/Full name is required/i)).toBeInTheDocument();
      expect(screen.getByText(/Email is required/i)).toBeInTheDocument();
    });
  });

  it('redirects unauthenticated user from /checkout to /login', async () => {
    renderWithProviders(['/checkout']);
    await waitFor(() => {
      expect(screen.getByText(/Sign in to CraveDash/i)).toBeInTheDocument();
    });
  });

  it('renders empty cart state for authenticated customer', async () => {
    renderWithProviders(['/cart'], {
      auth: {
        user: { id: 'u1', full_name: 'Alice', role: 'customer', email: 'a@b.com' },
        accessToken: 'fake-token',
        loading: false,
        error: null,
      },
      cart: {
        data: { items: [], subtotal_cents: 0, total_items: 0, restaurant_id: null },
        loading: false,
      },
    });
    expect(screen.getByText(/Your cart is empty/i)).toBeInTheDocument();
  });
});
