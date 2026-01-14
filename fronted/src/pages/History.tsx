import React, { useEffect, useState } from 'react';
import { Clock, CheckCircle, XCircle, Trash2, ChevronDown, ChevronUp, Calendar, AlertCircle, LogIn } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Modal } from '../components/ui/Modal';
import api from '../lib/api';
import { useAuth } from '../contexts/AuthContext';
import { ScreeningHistoryResponse } from '../types/api';

interface HistoryProps {
  onNavigate: (page: string, data?: any) => void;
}

export const History: React.FC<HistoryProps> = ({ onNavigate }) => {
  const { user, loading: authLoading } = useAuth();
  const [screenings, setScreenings] = useState<ScreeningHistoryResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchHistory();
  }, [user]);

  const fetchHistory = async () => {
    if (!user) {
      setScreenings([]);
      setLoading(false);
      return;
    }

    try {
      setError('');
      const history = await api.getHistory();
      
      // Handle null (auth error or not logged in)
      if (!history) {
        setScreenings([]);
        setLoading(false);
        return;
      }
      
      setScreenings(history.screenings || []);
    } catch (err: any) {
      console.error('Error fetching history:', err);
      setError(err.message || 'Failed to load history');
      setScreenings([]);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteId) return;

    try {
      setError('');
      await api.deleteHistoryRecord(deleteId);
      setScreenings(screenings.filter((s) => s.id !== deleteId));
      setDeleteModalOpen(false);
      setDeleteId(null);
    } catch (err: any) {
      console.error('Error deleting screening:', err);
      setError(err.message || 'Failed to delete record');
    }
  };

  const groupByDate = (screenings: ScreeningHistoryResponse[]) => {
    const groups: { [key: string]: ScreeningHistoryResponse[] } = {};

    screenings.forEach((screening) => {
      const date = new Date(screening.created_at).toLocaleDateString();
      if (!groups[date]) {
        groups[date] = [];
      }
      groups[date].push(screening);
    });

    return groups;
  };

  const groupedScreenings = groupByDate(screenings);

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
      <div className="w-full animate-fadeIn">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Screening History</h1>
          <p className="text-gray-600">Sign in to view your screening history</p>
        </div>

        <Card className="p-12 text-center">
          <LogIn className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Sign in to access your history
          </h3>
          <p className="text-gray-600 mb-6">
            View and manage your past resume screenings
          </p>
          <Button
            variant="primary"
            size="lg"
            onClick={() => onNavigate('auth')}
          >
            Sign In
          </Button>
        </Card>
      </div>
    );
  }

  return (
    <div className="w-full animate-fadeIn">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Screening History</h1>
        <p className="text-gray-600">
          View and manage your past resume screenings ({screenings.length} total)
        </p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 flex items-center">
          <AlertCircle size={20} className="mr-2" />
          {error}
        </div>
      )}

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <Card key={i} className="p-6 animate-pulse">
              <div className="h-20 bg-gray-200 rounded"></div>
            </Card>
          ))}
        </div>
      ) : screenings.length === 0 ? (
        <Card className="p-12 text-center">
          <Clock className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No screening history yet
          </h3>
          <p className="text-gray-600 mb-6">
            Start screening resumes to build your history
          </p>
          <Button
            variant="primary"
            size="lg"
            onClick={() => onNavigate('screen')}
          >
            Screen Your First Resume
          </Button>
        </Card>
      ) : (
        <div className="space-y-6">
          {Object.entries(groupedScreenings).map(([date, records]) => (
            <div key={date} className="animate-slideUp">
              <div className="flex items-center space-x-3 mb-4">
                <Calendar className="w-5 h-5 text-gray-400" />
                <h2 className="text-lg font-semibold text-gray-900">{date}</h2>
              </div>

              <div className="space-y-3 ml-8 border-l-2 border-gray-200 pl-6">
                {records.map((screening) => (
                  <Card key={screening.id} className="relative">
                    <div
                      className="absolute left-0 top-8 w-3 h-3 bg-blue-600 rounded-full -ml-[33px] border-4 border-white"
                      style={{ boxShadow: '0 0 0 2px #e5e7eb' }}
                    />

                    <div className="p-6">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex-1">
                          <div className="flex items-center space-x-3 mb-2">
                            <h3 className="font-semibold text-gray-900">
                              Resume Screening
                            </h3>
                            <Badge
                              variant={
                                screening.decision?.toLowerCase() === 'accept' ? 'success' : 'error'
                              }
                              icon={
                                screening.decision?.toLowerCase() === 'accept' ? (
                                  <CheckCircle size={14} />
                                ) : (
                                  <XCircle size={14} />
                                )
                              }
                            >
                              {screening.decision?.toLowerCase() === 'accept'
                                ? 'Accepted'
                                : 'Rejected'}
                            </Badge>
                            <span className="text-xs text-gray-500">
                              {new Date(screening.created_at).toLocaleTimeString()}
                            </span>
                          </div>
                          <p className="text-sm text-gray-600 line-clamp-2">
                            {screening.job_description.substring(0, 150)}...
                          </p>
                        </div>

                        <div className="flex items-center space-x-4 ml-4">
                          <div className="text-center">
                            <div className="text-3xl font-bold text-gray-900">
                              {screening.final_score ? Math.round(screening.final_score * 100) : 0}%
                            </div>
                            <div className="text-xs text-gray-500">Score</div>
                          </div>
                          <button
                            onClick={() =>
                              setExpandedId(
                                expandedId === screening.id ? null : screening.id
                              )
                            }
                            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                          >
                            {expandedId === screening.id ? (
                              <ChevronUp className="w-5 h-5 text-gray-400" />
                            ) : (
                              <ChevronDown className="w-5 h-5 text-gray-400" />
                            )}
                          </button>
                        </div>
                      </div>

                      {expandedId === screening.id && (
                        <div className="mt-4 pt-4 border-t border-gray-200 animate-slideDown">
                          <div className="mb-4">
                            <h4 className="text-sm font-semibold text-gray-900 mb-2">
                              Matched Skills
                            </h4>
                            <div className="flex flex-wrap gap-2">
                              {(screening.matched_skills || []).map((skill, index) => (
                                <Badge key={index} variant="success">
                                  {skill}
                                </Badge>
                              ))}
                            </div>
                          </div>

                          <div className="flex space-x-3 mt-4">
                            <Button
                              variant="primary"
                              size="sm"
                              onClick={() => onNavigate('results', screening)}
                            >
                              View Full Report
                            </Button>
                            <Button
                              variant="danger"
                              size="sm"
                              icon={<Trash2 size={16} />}
                              onClick={() => {
                                setDeleteId(screening.id);
                                setDeleteModalOpen(true);
                              }}
                            >
                              Delete
                            </Button>
                          </div>
                        </div>
                      )}
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal
        isOpen={deleteModalOpen}
        onClose={() => setDeleteModalOpen(false)}
        title="Delete Screening Record"
      >
        <p className="text-gray-600 mb-6">
          Are you sure you want to delete this screening record? This action cannot be
          undone.
        </p>
        <div className="flex space-x-3">
          <Button
            variant="ghost"
            size="md"
            onClick={() => setDeleteModalOpen(false)}
            className="flex-1"
          >
            Cancel
          </Button>
          <Button
            variant="danger"
            size="md"
            onClick={handleDelete}
            className="flex-1"
          >
            Delete
          </Button>
        </div>
      </Modal>
    </div>
  );
};

