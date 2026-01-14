import React, { useState, useEffect } from 'react';
import { Search, Bell, User, LogOut, History, LayoutDashboard, Menu, X, ChevronDown } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { Logo, LogoSmall } from '../ui/Logo';

interface HeaderProps {
  onNavigate: (page: string) => void;
  currentPage?: string;
  isScrolled?: boolean;
  isMobileMenuOpen?: boolean;
  setIsMobileMenuOpen?: (open: boolean) => void;
}

export const Header: React.FC<HeaderProps> = ({ 
  onNavigate, 
  currentPage = 'dashboard',
  isScrolled: externalIsScrolled,
  isMobileMenuOpen: externalIsMobileMenuOpen,
  setIsMobileMenuOpen: externalSetIsMobileMenuOpen
}) => {
  const { user, profile, signOut } = useAuth();
  const [showUserMenu, setShowUserMenu] = useState(false);
  const [localIsScrolled, setLocalIsScrolled] = useState(false);
  const [localIsMobileMenuOpen, setLocalIsMobileMenuOpen] = useState(false);

  // Use external state if provided, otherwise use local state
  const isScrolled = externalIsScrolled !== undefined ? externalIsScrolled : localIsScrolled;
  const isMobileMenuOpen = externalIsMobileMenuOpen !== undefined ? externalIsMobileMenuOpen : localIsMobileMenuOpen;
  const setIsMobileMenuOpen = externalSetIsMobileMenuOpen ?? setLocalIsMobileMenuOpen;

  useEffect(() => {
    if (externalIsScrolled !== undefined) return; // Skip if external state provided
    
    const handleScroll = () => {
      setLocalIsScrolled(window.scrollY > 10);
    };
    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, [externalIsScrolled]);

  const handleSignOut = async () => {
    try {
      await signOut();
    } catch (error) {
      console.error('Error signing out:', error);
    }
  };

  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'screen', label: 'Screen Resume', icon: null },
    { id: 'history', label: 'History', icon: History },
  ];

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-40 transition-all duration-300 ${
        isScrolled
          ? 'bg-white/95 backdrop-blur-sm border-b border-gray-200 shadow-md'
          : 'bg-gradient-to-r from-blue-600 via-blue-700 to-blue-800'
      }`}
    >
      {/* Animated background pattern */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-white/5 rounded-full blur-3xl animate-float" />
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-purple-500/10 rounded-full blur-3xl animate-float" style={{ animationDelay: '2s' }} />
      </div>

      <div className="relative w-full px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 md:h-20">
          {/* Logo & Mobile Menu Button */}
          <div className="flex items-center space-x-4">
            {/* Mobile menu button */}
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="md:hidden p-2 rounded-lg transition-colors hover:bg-white/10"
            >
              {isMobileMenuOpen ? (
                <X className="w-6 h-6 text-white" />
              ) : (
                <Menu className="w-6 h-6 text-white" />
              )}
            </button>

            {/* Logo */}
            <button
              onClick={() => onNavigate('dashboard')}
              className="flex items-center space-x-2 group"
            >
              <LogoSmall className={isScrolled ? '' : 'animate-scaleIn'} />
              {isScrolled ? (
                <Logo showText size="sm" className="hidden sm:block" />
              ) : (
                <div className="hidden sm:block animate-fadeIn">
                  <span className="text-lg font-bold text-white leading-none">Resume Screener</span>
                  <span className="text-xs text-blue-200 font-medium">AI-Powered Hiring</span>
                </div>
              )}
            </button>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-1">
            {navItems.map((item, index) => (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                className={`px-4 py-2 rounded-lg font-medium transition-all duration-200 animate-slideDown ${
                  isScrolled
                    ? currentPage === item.id
                      ? 'bg-blue-50 text-blue-600'
                      : 'text-gray-600 hover:bg-gray-100'
                    : currentPage === item.id
                      ? 'bg-white/20 text-white'
                      : 'text-blue-100 hover:bg-white/10'
                }`}
                style={{ animationDelay: `${index * 50}ms` }}
              >
                {item.icon && <item.icon className="w-4 h-4 inline mr-2" />}
                {item.label}
              </button>
            ))}
          </nav>

          {/* Right Section */}
          <div className="flex items-center space-x-2 md:space-x-4">
            {/* Search (desktop only) */}
            <div className="hidden md:block relative animate-fadeIn">
              <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2" style={{ 
                color: isScrolled ? '#9ca3af' : '#93c5fd' 
              }} />
              <input
                type="text"
                placeholder="Search..."
                className={`pl-10 pr-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400 w-48 lg:w-64 transition-all ${
                  isScrolled
                    ? 'bg-gray-100 border border-gray-200 text-gray-900 placeholder-gray-400'
                    : 'bg-white/10 border border-white/20 text-white placeholder-blue-200'
                }`}
              />
            </div>

            {/* Notifications */}
            <button className={`relative p-2 rounded-lg transition-all hover:scale-110 ${
              isScrolled ? 'text-gray-600 hover:bg-gray-100' : 'text-blue-100 hover:bg-white/10'
            }`}>
              <Bell className="w-5 h-5" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full animate-pulse" />
            </button>

            {/* User Menu */}
            <div className="relative">
              <button
                onClick={() => setShowUserMenu(!showUserMenu)}
                className={`flex items-center space-x-2 md:space-x-3 p-2 rounded-lg transition-all hover:scale-105 ${
                  isScrolled ? 'hover:bg-gray-100' : 'hover:bg-white/10'
                }`}
              >
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white font-semibold transition-all ${
                  isScrolled 
                    ? 'bg-gradient-to-br from-blue-500 to-blue-600' 
                    : 'bg-white/20 backdrop-blur-sm'
                }`}>
                  {profile?.full_name?.[0]?.toUpperCase() || user?.email?.[0]?.toUpperCase() || 'U'}
                </div>
                <div className="hidden md:block text-left">
                  <p className={`text-sm font-medium ${isScrolled ? 'text-gray-900' : 'text-white'}`}>
                    {profile?.full_name || 'User'}
                  </p>
                  <p className={`text-xs ${isScrolled ? 'text-gray-500' : 'text-blue-200'}`}>
                    {user?.email}
                  </p>
                </div>
                <ChevronDown className={`w-4 h-4 hidden md:block ${isScrolled ? 'text-gray-500' : 'text-blue-200'}`} />
              </button>

              {showUserMenu && (
                <div className="absolute right-0 mt-2 w-56 bg-white rounded-xl shadow-2xl border border-gray-100 py-2 animate-scaleIn">
                  <div className="px-4 py-3 border-b border-gray-100 bg-gradient-to-r from-blue-50 to-purple-50">
                    <p className="text-sm font-medium text-gray-900">{profile?.full_name}</p>
                    <p className="text-xs text-gray-500">{user?.email}</p>
                  </div>
                  <button
                    onClick={() => {
                      setShowUserMenu(false);
                      onNavigate('profile');
                    }}
                    className="w-full px-4 py-2.5 text-left text-sm text-gray-700 hover:bg-gradient-to-r hover:from-blue-50 hover:to-purple-50 flex items-center transition-all"
                  >
                    <User className="w-4 h-4 mr-2" />
                    Profile Settings
                  </button>
                  <button
                    onClick={handleSignOut}
                    className="w-full px-4 py-2.5 text-left text-sm text-red-600 hover:bg-red-50 flex items-center transition-all"
                  >
                    <LogOut className="w-4 h-4 mr-2" />
                    Sign Out
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Mobile Navigation */}
        {isMobileMenuOpen && (
          <div className="md:hidden py-4 border-t border-white/20 animate-slideDown">
            <div className="space-y-2">
              {navItems.map((item) => (
                <button
                  key={item.id}
                  onClick={() => {
                    onNavigate(item.id);
                    setIsMobileMenuOpen(false);
                  }}
                  className={`w-full px-4 py-3 rounded-lg font-medium text-left transition-all flex items-center ${
                    currentPage === item.id
                      ? 'bg-white/20 text-white'
                      : 'text-blue-100 hover:bg-white/10'
                  }`}
                >
                  {item.icon && <item.icon className="w-5 h-5 mr-3" />}
                  {item.label}
                </button>
              ))}
            </div>
            {/* Mobile Search */}
            <div className="mt-4 relative">
              <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-blue-200" />
              <input
                type="text"
                placeholder="Search screenings..."
                className="w-full pl-10 pr-4 py-3 bg-white/10 border border-white/20 rounded-lg text-white placeholder-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-400"
              />
            </div>
          </div>
        )}
      </div>
    </header>
  );
};

