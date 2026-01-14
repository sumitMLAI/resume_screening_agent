import React, { useState, useEffect, useCallback } from 'react';
import { Outlet, useNavigate } from 'react-router-dom';
import { Header } from './Header';
import { Footer } from './Footer';

interface AppLayoutProps {
  children?: React.ReactNode;
  onNavigate?: (page: string, data?: any) => void;
}

/**
 * Unified Layout component with FIXED sticky Header and Footer
 * 
 * Layout Structure:
 * ┌─────────────────────────────────────┐
 * │  Header (fixed top, z-50)          │
 * ├─────────────────────────────────────┤
 * │                                     │
 * │   Main Content (scrollable)         │
 * │   mt-[80px] mb-[180px]              │
 * │   overflow-y-auto                   │
 * │                                     │
 * ├─────────────────────────────────────┤
 * │  Footer (fixed bottom, z-40)        │
 * └─────────────────────────────────────┘
 */
export const AppLayout: React.FC<AppLayoutProps> = ({ children, onNavigate: externalOnNavigate }) => {
  const navigate = useNavigate();
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  // Layout height constants (must match CSS heights)
  const HEADER_HEIGHT = 80;  // md:h-20 = 80px
  const FOOTER_HEIGHT = 128; // Double height footer (py-6 md:py-8)

  // Use external onNavigate if provided, otherwise use react-router navigate
  const handleNavigate = externalOnNavigate || ((page: string) => navigate(page));

  // Handle scroll for header shadow effect
  const handleScroll = useCallback(() => {
    setIsScrolled(window.scrollY > 10);
  }, []);

  useEffect(() => {
    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, [handleScroll]);

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      {/* Fixed Header */}
      <Header
        onNavigate={handleNavigate}
        isScrolled={isScrolled}
        isMobileMenuOpen={isMobileMenuOpen}
        setIsMobileMenuOpen={setIsMobileMenuOpen}
      />

      {/* Scrollable Content Area */}
      {/* mt-[80px] = header height, mb-[180px] = footer height */}
      <main
        className="flex-1 overflow-y-auto scroll-smooth scrollbar-thin"
        style={{
          marginTop: HEADER_HEIGHT,
          marginBottom: FOOTER_HEIGHT,
          minHeight: `calc(100vh - ${HEADER_HEIGHT}px - ${FOOTER_HEIGHT}px)`,
        }}
      >
        <div className="min-h-full animate-fadeIn">
          {children || <Outlet />}
        </div>
      </main>

      {/* Fixed Footer */}
      <Footer />
    </div>
  );
};

export default AppLayout;

