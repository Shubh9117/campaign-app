import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { RootState } from '@/store';
import { clearCredentials } from '@/store/authSlice';
import { UserRole } from '@/types';

const roleHierarchy: Record<UserRole, number> = {
  [UserRole.SUPER_ADMIN]: 7,
  [UserRole.INSTITUTION_ADMIN]: 6,
  [UserRole.IQAC]: 5,
  [UserRole.HOD]: 4,
  [UserRole.FACULTY]: 3,
  [UserRole.STUDENT]: 2,
  [UserRole.ALUMNI]: 1,
  [UserRole.EXTERNAL]: 0,
};

export const useAuth = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user, token, isAuthenticated, role } = useSelector((state: RootState) => state.auth);

  const hasRole = (requiredRole: UserRole): boolean => {
    if (!role) return false;
    return role === requiredRole;
  };

  const hasMinRole = (minRole: UserRole): boolean => {
    if (!role) return false;
    return (roleHierarchy[role] ?? -1) >= (roleHierarchy[minRole] ?? 0);
  };

  const hasAnyRole = (...roles: UserRole[]): boolean => {
    if (!role) return false;
    return roles.includes(role);
  };

  const logout = () => {
    dispatch(clearCredentials());
    navigate('/login');
  };

  return {
    user,
    token,
    isAuthenticated,
    role,
    hasRole,
    hasMinRole,
    hasAnyRole,
    logout,
  };
};
