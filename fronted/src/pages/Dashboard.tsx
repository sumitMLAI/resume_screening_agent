import React, { useEffect, useState } from 'react';
import { 
  TrendingUp, 
  Users, 
  CheckCircle, 
  XCircle, 
  Clock, 
  FileText, 
  LogIn,
  Sparkles,
  ArrowRight,
  Zap,
  Target,
  BarChart3
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import api from '../lib/api';
import { useAuth } from '../contexts/AuthContext';
import { ScreeningHistoryResponse } from '../types/api';
import { Logo } from '../components/ui/Logo';

interface DashboardStats {
  total: number;
  accepted: number;
  rejected: number;
  avgScore: number;
}

export const Dashboard: React.FC<{ onNavigate: (page: string, data?: any) => void }> = ({ onNavigate }) => {
  const { user, loading: authLoading } = useAuth();
  const [recentScreenings, setRecentScreenings] = useState<ScreeningHistoryResponse[]>([]);
  const [stats, setStats] = useState<DashboardStats>({
    total: 0,
    accepted: 0,
    rejected: 0,
    avgScore: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDashboardData();
  }, [user]);

  const fetchDashboardData = async () => {
    if (!user) {
      setLoading(false);
      return;
    }

    try {
      setError('');
      const history = await api.getHistory();
      
      if (!history) {
        setRecentScreenings([]);
        setStats({
          total: 0,
          accepted: 0,
          rejected: 0,
          avgScore: 0,
        });
        setLoading(false);
        return;
      }
      
      setRecentScreenings(history.screenings || []);

      const total = history.total_screenings;
      const screenings = history.screenings || [];
      
      const accepted = screenings.filter((s) => s.decision?.toLowerCase() === 'accept').length;
      const rejected = screenings.filter((s) => s.decision?.toLowerCase() === 'reject').length;
      const avgScore =
        total > 0
          ? Math.round(
              screenings.reduce((acc, s) => acc + (s.final_score || 0) * 100, 0) / total
            )
          : 0;

      setStats({ total, accepted, rejected, avgScore });
    } catch (err: any) {
      console.error('Error fetching dashboard data:', err);
      setError(err.message || 'Failed to load dashboard data');
      setStats({
        total: 0,
        accepted: 0,
        rejected: 0,
        avgScore: 0,
      });
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: 'Total Screenings',
      value: stats.total,
      icon: FileText,
      color: 'blue',
      bgColor: 'bg-blue-50',
      iconColor: 'text-blue-600',
      description: 'Resumes analyzed',
    },
    {
      title: 'Accepted',
      value: stats.accepted,
      icon: CheckCircle,
      color: 'green',
      bgColor: 'bg-green-50',
      iconColor: 'text-green-600',
      description: 'Passed screening',
    },
    {
      title: 'Rejected',
      value: stats.rejected,
      icon: XCircle,
      color: 'red',
      bgColor: 'bg-red-50',
      iconColor: 'text-red-600',
      description: 'Did not match',
    },
    {
      title: 'Avg Score',
      value: `${stats.avgScore}%`,
      icon: TrendingUp,
      color: 'purple',
      bgColor: 'bg-purple-50',
      iconColor: 'text-purple-600',
      description: 'Match quality',
    },
  ];

  if (authLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  // Show login prompt for unauthenticated users
  if (!user) {
    return (
      <div className="space-y-8 animate-fadeIn">
        {/* Hero Section for Non-authenticated Users */}
        <div className="relative overflow-hidden bg-gradient-to-br from-blue-600 via-blue-700 to-purple-800 rounded-3xl p-8 md:p-12 text-white">
          {/* Animated background elements */}
          <div className="absolute inset-0 overflow-hidden pointer-events-none">
            <div className="absolute top-10 right-10 w-64 h-64 bg-white/5 rounded-full blur-3xl animate-float" />
            <div className="absolute bottom-10 left-10 w-48 h-48 bg-purple-500/20 rounded-full blur-3xl animate-float-delayed" />
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-full bg-gradient-radial from-white/5 to-transparent" />
          </div>
          
          <div className="relative z-10">
            <div className="flex items-center space-x-3 mb-6 animate-slideDown">
              <div className="bg-white/20 backdrop-blur-sm p-3 rounded-xl">
                <Target className="w-8 h-8" />
              </div>
              <div>
                <h1 className="text-3xl md:text-4xl font-bold">AI Resume Screener</h1>
                <p className="text-blue-200">Powered by Advanced Machine Learning</p>
              </div>
            </div>
            
            <p className="text-xl text-blue-100 mb-8 max-w-2xl animate-slideUp">
              Streamline your hiring process with AI-powered resume screening. 
              Automatically match candidates to job descriptions with high accuracy.
            </p>
            
            <div className="flex flex-wrap gap-4 animate-slideUp" style={{ animationDelay: '200ms' }}>
              <Button
                variant="secondary"
                size="lg"
                onClick={() => onNavigate('auth')}
                className="bg-white text-blue-600 hover:bg-blue-50 shadow-lg hover:shadow-xl transition-all hover:-translate-y-0.5"
              >
                Get Started Free
                <ArrowRight className="w-5 h-5 ml-2" />
              </Button>
              <Button
                variant="ghost"
                size="lg"
                className="border border-white/30 text-white hover:bg-white/10 backdrop-blur-sm"
              >
                Watch Demo
              </Button>
            </div>

            {/* Feature highlights */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-10 animate-fadeIn" style={{ animationDelay: '400ms' }}>
              {[
                { icon: Zap, title: 'Lightning Fast', desc: 'Screen resumes in seconds' },
                { icon: Target, title: 'High Accuracy', desc: '95%+ matching precision' },
                { icon: BarChart3, title: 'Smart Analytics', desc: 'Detailed insights & reports' },
              ].map((feature, index) => (
                <div key={feature.title} className="flex items-start space-x-3 p-4 bg-white/10 backdrop-blur-sm rounded-xl">
                  <feature.icon className="w-6 h-6 flex-shrink-0 mt-0.5" />
                  <div>
                    <h3 className="font-semibold">{feature.title}</h3>
                    <p className="text-sm text-blue-200">{feature.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <Card className="p-12 text-center animate-fadeIn" style={{ animationDelay: '200ms' }}>
          <div className="bg-gradient-to-br from-blue-50 to-purple-50 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 animate-bounce-slow">
            <LogIn className="w-10 h-10 text-blue-600" />
          </div>
          <h3 className="text-2xl font-bold text-gray-900 mb-3">
            Sign in to access your dashboard
          </h3>
          <p className="text-gray-600 mb-8 max-w-md mx-auto">
            View your screening history, analytics, and manage your hiring workflow all in one place.
          </p>
          <Button
            variant="primary"
            size="lg"
            onClick={() => onNavigate('auth')}
            className="shadow-lg hover:shadow-xl transition-all hover:-translate-y-0.5"
          >
            Sign In Now
            <ArrowRight className="w-5 h-5 ml-2" />
          </Button>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Welcome Hero Section */}
      <div className="relative overflow-hidden bg-gradient-to-r from-blue-600 via-blue-700 to-purple-700 rounded-3xl p-6 md:p-8 text-white">
        {/* Animated background */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          <div className="absolute top-0 right-0 w-96 h-96 bg-white/5 rounded-full blur-3xl animate-float" />
          <div className="absolute bottom-0 left-0 w-64 h-64 bg-purple-500/20 rounded-full blur-3xl animate-float-delayed" />
          <Sparkles className="absolute top-4 right-20 w-5 h-5 text-yellow-300 animate-pulse" />
          <Sparkles className="absolute bottom-4 left-20 w-4 h-4 text-white/50 animate-pulse" style={{ animationDelay: '1s' }} />
        </div>

        <div className="relative z-10 flex flex-col md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center space-x-2 mb-2">
              <span className="px-3 py-1 bg-white/20 rounded-full text-sm font-medium animate-fadeIn">
                Welcome back! 👋
              </span>
            </div>
            <h1 className="text-2xl md:text-3xl font-bold mb-2 animate-slideUp">
              {user?.email?.split('@')[0] || 'User'}
            </h1>
            <p className="text-blue-100 animate-slideUp" style={{ animationDelay: '100ms' }}>
              Here's what's happening with your resume screenings today.
            </p>
          </div>
          
          <div className="mt-4 md:mt-0 animate-fadeIn" style={{ animationDelay: '200ms' }}>
            <button
              onClick={() => onNavigate('screen')}
              className="group bg-white text-blue-600 px-6 py-3 rounded-xl font-semibold shadow-lg hover:shadow-xl transition-all duration-300 hover:-translate-y-0.5 flex items-center"
            >
              <span className="mr-2">Screen New Resume</span>
              <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg animate-shake">
          {error}
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat, index) => (
          <Card
            key={stat.title}
            hover
            className="p-6 animate-slideUp group"
            style={{ animationDelay: `${index * 100}ms` }}
          >
            <div className="flex items-center justify-between mb-4">
              <div className={`${stat.bgColor} p-3 rounded-xl group-hover:scale-110 transition-transform duration-300`}>
                <stat.icon className={`w-6 h-6 ${stat.iconColor}`} />
              </div>
              <div className="w-12 h-12 rounded-full bg-gradient-to-br from-blue-500/10 to-purple-500/10 animate-pulse-glow" />
            </div>
            <p className="text-sm font-medium text-gray-600 mb-1">{stat.title}</p>
            <p className="text-3xl font-bold text-gray-900 mb-1">{stat.value}</p>
            <p className="text-xs text-gray-500">{stat.description}</p>
          </Card>
        ))}
      </div>

      {/* Recent Screenings Section */}
      <Card className="p-6 animate-fadeIn" style={{ animationDelay: '300ms' }}>
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-blue-500 to-purple-600 p-2 rounded-lg">
              <BarChart3 className="w-5 h-5 text-white" />
            </div>
            <h2 className="text-xl font-bold text-gray-900">Recent Screenings</h2>
          </div>
          <button
            onClick={() => onNavigate('history')}
            className="text-blue-600 hover:text-blue-700 font-medium text-sm flex items-center group"
          >
            View All
            <ArrowRight className="w-4 h-4 ml-1 group-hover:translate-x-1 transition-transform" />
          </button>
        </div>

        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="animate-pulse">
                <div className="h-20 bg-gray-200 rounded-lg"></div>
              </div>
            ))}
          </div>
        ) : recentScreenings.length === 0 ? (
          <div className="text-center py-16">
            <div className="bg-gradient-to-br from-blue-50 to-purple-50 w-24 h-24 rounded-full flex items-center justify-center mx-auto mb-6 animate-float">
              <FileText className="w-12 h-12 text-blue-300" />
            </div>
            <h3 className="text-xl font-medium text-gray-900 mb-3 animate-fadeIn">
              No screenings yet
            </h3>
            <p className="text-gray-600 mb-8 max-w-md mx-auto animate-fadeIn" style={{ animationDelay: '100ms' }}>
              Start screening resumes to see them appear here. 
              Our AI will analyze and score each candidate for you.
            </p>
            <button
              onClick={() => onNavigate('screen')}
              className="px-8 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-semibold shadow-lg hover:shadow-xl transition-all duration-300 hover:-translate-y-0.5 animate-fadeIn"
              style={{ animationDelay: '200ms' }}
            >
              Screen Your First Resume
              <ArrowRight className="w-5 h-5 ml-2 inline" />
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {recentScreenings.map((screening, index) => (
              <div
                key={screening.id}
                onClick={() => onNavigate('results', screening)}
                className="border border-gray-200 rounded-xl p-4 hover:border-blue-300 hover:shadow-lg hover:-translate-y-0.5 transition-all duration-300 cursor-pointer animate-slideUp bg-white group"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 pr-4">
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
                        Resume Screening
                      </h3>
                      <Badge
                        variant={screening.decision?.toLowerCase() === 'accept' ? 'success' : 'error'}
                        icon={
                          screening.decision?.toLowerCase() === 'accept' ? (
                            <CheckCircle size={14} />
                          ) : (
                            <XCircle size={14} />
                          )
                        }
                      >
                        {screening.decision?.toLowerCase() === 'accept' ? 'Accepted' : 'Rejected'}
                      </Badge>
                    </div>
                    <p className="text-sm text-gray-600 line-clamp-2 group-hover:text-gray-700 transition-colors">
                      {screening.job_description.substring(0, 100)}...
                    </p>
                  </div>
                  
                  <div className="text-right flex-shrink-0">
                    <div className="relative">
                      <div className={`text-3xl font-bold bg-gradient-to-r ${
                        screening.final_score && screening.final_score * 100 >= 70 
                          ? 'from-green-500 to-emerald-600' 
                          : screening.final_score && screening.final_score * 100 >= 40 
                            ? 'from-yellow-500 to-orange-500'
                            : 'from-red-500 to-pink-600'
                      } bg-clip-text text-transparent group-hover:scale-110 transition-transform duration-300`}>
                        {screening.final_score ? Math.round(screening.final_score * 100) : 0}%
                      </div>
                      <div className="flex items-center justify-end text-xs text-gray-500 mt-1">
                        <Clock size={12} className="mr-1" />
                        {new Date(screening.created_at).toLocaleDateString()}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 animate-fadeIn" style={{ animationDelay: '400ms' }}>
        {[
          {
            icon: FileText,
            title: 'Screen Resume',
            description: 'Upload and analyze resumes',
            action: () => onNavigate('screen'),
            color: 'from-blue-500 to-cyan-500',
          },
          {
            icon: BarChart3,
            title: 'View History',
            description: 'See all past screenings',
            action: () => onNavigate('history'),
            color: 'from-purple-500 to-pink-500',
          },
          {
            icon: Users,
            title: 'Team Management',
            description: 'Manage your team members',
            action: () => {},
            color: 'from-orange-500 to-red-500',
          },
        ].map((action, index) => (
          <Card
            key={action.title}
            hover
            onClick={action.action}
            className="p-6 cursor-pointer group"
            style={{ animationDelay: `${(index + 5) * 50}ms` }}
          >
            <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${action.color} flex items-center justify-center mb-4 group-hover:scale-110 group-hover:rotate-3 transition-all duration-300`}>
              <action.icon className="w-6 h-6 text-white" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-1 group-hover:text-blue-600 transition-colors">
              {action.title}
            </h3>
            <p className="text-sm text-gray-600">{action.description}</p>
          </Card>
        ))}
      </div>
    </div>
  );
};

