import React, { useState } from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Auth } from './pages/Auth';
import { Dashboard } from './pages/Dashboard';
import { ScreenResume } from './pages/ScreenResume';
import { Results } from './pages/Results';
import { History } from './pages/History';
import { AppLayout } from './components/layout/AppLayout';

type Page = 'dashboard' | 'screen' | 'results' | 'history' | 'profile';

const AppContent: React.FC = () => {
  const { user, loading } = useAuth();
  const [currentPage, setCurrentPage] = useState<Page>('dashboard');
  const [resultsData, setResultsData] = useState<any>(null);
  const [dashboardRefreshKey, setDashboardRefreshKey] = useState(0);

  const handleNavigate = (page: string, data?: any) => {
    setCurrentPage(page as Page);
    if (page === 'results' && data) {
      setResultsData(data);
    }
    // Force refresh dashboard when navigating to it
    if (page === 'dashboard') {
      setDashboardRefreshKey(prev => prev + 1);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Auth />;
  }

  return (
    <AppLayout onNavigate={handleNavigate}>
      <div className="px-4 sm:px-6 lg:px-8 py-6">
      {currentPage === 'dashboard' && (
        <Dashboard 
          key={dashboardRefreshKey}
          onNavigate={handleNavigate} 
        />
      )}
        {currentPage === 'screen' && <ScreenResume onNavigate={handleNavigate} />}
        {currentPage === 'results' && resultsData && (
          <Results data={resultsData} onNavigate={handleNavigate} />
        )}
        {currentPage === 'history' && <History onNavigate={handleNavigate} />}
      </div>
    </AppLayout>
  );
};

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;

