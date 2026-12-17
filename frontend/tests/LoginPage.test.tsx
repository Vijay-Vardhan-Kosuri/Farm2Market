import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import { LoginPage } from '../src/pages/LoginPage';
import { api } from '../src/services/api';

describe('LoginPage', () => {
  it('fills demo credentials when clicking a seeded demo account button', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    await user.click(screen.getByText('Farmer (MH)'));
    expect(screen.getByPlaceholderText('name@farm2market.in')).toHaveValue('farmer.mh@farm2market.in');
    expect(screen.getByPlaceholderText('Enter password')).toHaveValue('Password@123');
    expect(screen.getByText(/Farmer \(MH\) credentials filled/i)).toBeInTheDocument();
  });

  it('toggles password visibility', async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    const pwInput = screen.getByPlaceholderText('Enter password');
    expect(pwInput).toHaveAttribute('type', 'password');
    await user.click(screen.getByRole('button', { name: /show password/i }));
    expect(pwInput).toHaveAttribute('type', 'text');
    await user.click(screen.getByRole('button', { name: /hide password/i }));
    expect(pwInput).toHaveAttribute('type', 'password');
  });

  it('shows clear backend-unreachable message on network error instead of invalid password', async () => {
    const user = userEvent.setup();
    const spy = vi.spyOn(api, 'post').mockRejectedValueOnce(new Error('Network Error'));
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    await user.click(screen.getByText('Super Admin'));
    await user.click(screen.getByRole('button', { name: 'Sign In' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(/Cannot reach the Farm2Market backend server/i);
    spy.mockRestore();
  });
});
