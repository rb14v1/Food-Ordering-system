import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../services/api';

export const fetchCart = createAsyncThunk(
  'cart/fetchCart',
  async (_, { rejectWithValue }) => {
    try {
      const res = await api.get('/cart');
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.error?.message || 'Failed to load cart');
    }
  }
);

export const addToCart = createAsyncThunk(
  'cart/addToCart',
  async ({ food_item_id, quantity = 1 }, { rejectWithValue }) => {
    try {
      const res = await api.post('/cart/items', { food_item_id, quantity });
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.error?.message || 'Failed to add item');
    }
  }
);

export const updateCartItem = createAsyncThunk(
  'cart/updateCartItem',
  async ({ food_item_id, quantity }, { rejectWithValue }) => {
    try {
      const res = await api.patch(`/cart/items/${food_item_id}`, { quantity });
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.error?.message || 'Failed to update cart');
    }
  }
);

export const clearCart = createAsyncThunk(
  'cart/clearCart',
  async (_, { rejectWithValue }) => {
    try {
      await api.delete('/cart');
      return { items: [], subtotal_cents: 0, total_items: 0, restaurant_id: null };
    } catch (err) {
      return rejectWithValue(err.response?.data?.error?.message || 'Failed to clear cart');
    }
  }
);

const cartSlice = createSlice({
  name: 'cart',
  initialState: {
    data: { items: [], subtotal_cents: 0, total_items: 0, restaurant_id: null },
    loading: false,
  },
  reducers: {
    resetCartState: (state) => {
      state.data = { items: [], subtotal_cents: 0, total_items: 0, restaurant_id: null };
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchCart.fulfilled, (state, action) => {
        state.data = action.payload;
      })
      .addCase(addToCart.fulfilled, (state, action) => {
        state.data = action.payload;
      })
      .addCase(updateCartItem.fulfilled, (state, action) => {
        state.data = action.payload;
      })
      .addCase(clearCart.fulfilled, (state, action) => {
        state.data = action.payload;
      });
  },
});

export const { resetCartState } = cartSlice.actions;
export default cartSlice.reducer;
