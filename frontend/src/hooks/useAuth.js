import { useDispatch, useSelector } from 'react-redux';
import { logout } from '../store/authSlice';
import { resetCartState } from '../store/cartSlice';

export const useAuth = () => {
  const dispatch = useDispatch();
  const { user, accessToken, loading, error } = useSelector((state) => state.auth);

  const signOut = () => {
    dispatch(logout());
    dispatch(resetCartState());
  };

  return {
    user,
    isAuthenticated: Boolean(user && accessToken),
    loading,
    error,
    signOut,
  };
};
