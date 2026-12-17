import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import { Footer } from '../src/components/Footer';
import { Navbar } from '../src/components/Navbar';

describe('Navigation shell', () => {
  it('renders Farm2Market navbar links', () => {
    render(
      <MemoryRouter>
        <Navbar />
      </MemoryRouter>
    );
    expect(screen.getByText('Farm2Market')).toBeInTheDocument();
    expect(screen.getByText('Marketplace')).toBeInTheDocument();
    expect(screen.getByText('Auctions')).toBeInTheDocument();
    expect(screen.getByText('Register Free')).toBeInTheDocument();
  });

  it('renders footer with INR trust notice', () => {
    render(
      <MemoryRouter>
        <Footer />
      </MemoryRouter>
    );
    expect(screen.getAllByText(/INR/i).length).toBeGreaterThanOrEqual(1);
  });
});
