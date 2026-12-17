import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import { ProtectedRoute } from '../src/permissions/ProtectedRoute';
import { useAuthStore } from '../src/store/authStore';

describe('ProtectedRoute', () => {
  it('blocks access when role does not match', () => {
    useAuthStore.setState({
      user: {
        id: 1,
        public_id: 'abc',
        email: 'buyer@test.in',
        full_name: 'Buyer',
        account_status: 'ACTIVE',
        is_email_verified: true,
        state: 'MH',
        city: 'Pune',
        pincode: '411001',
        roles: ['INDIVIDUAL_BUYER'],
        permissions: ['orders.create'],
        created_at: '',
      },
      accessToken: 'tok',
    });

    render(
      <MemoryRouter>
        <ProtectedRoute allowedRoles={['SUPER_ADMIN']}>
          <div>Secret Admin Panel</div>
        </ProtectedRoute>
      </MemoryRouter>
    );
    expect(screen.getByText('Access Denied')).toBeInTheDocument();
    expect(screen.queryByText('Secret Admin Panel')).not.toBeInTheDocument();
  });

  it('allows SUPER_ADMIN unrestricted access', () => {
    useAuthStore.setState({
      user: {
        id: 2,
        public_id: 'xyz',
        email: 'super@test.in',
        full_name: 'Super',
        account_status: 'ACTIVE',
        is_email_verified: true,
        state: 'MH',
        city: 'Pune',
        pincode: '411001',
        roles: ['SUPER_ADMIN'],
        permissions: [],
        created_at: '',
      },
      accessToken: 'tok',
    });

    render(
      <MemoryRouter>
        <ProtectedRoute allowedRoles={['FARMER']}>
          <div>Farmer Workspace</div>
        </ProtectedRoute>
      </MemoryRouter>
    );
    expect(screen.getByText('Farmer Workspace')).toBeInTheDocument();
  });
});
