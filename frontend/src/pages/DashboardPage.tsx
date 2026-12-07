import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { getDashboard, completeOccurrence, undoOccurrence } from '../services/api';
import type { DashboardData, Occurrence } from '../types';
import TaskCard from '../components/TaskCard';
import ProgressBar from '../components/ProgressBar';

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchData = async () => {
    try {
      const result = await getDashboard();
      setData(result);
      setError('');
    } catch {
      setError('Failed to load dashboard');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000); // Poll every 30s
    return () => clearInterval(interval);
  }, []);

  const handleComplete = async (occurrence: Occurrence) => {
    if (!user) return;
    try {
      await completeOccurrence(occurrence.id, user.id);
      await fetchData();
    } catch {
      setError('Failed to complete task');
    }
  };

  const handleUndo = async (occurrence: Occurrence) => {
    if (!user) return;
    try {
      await undoOccurrence(occurrence.id, user.id);
      await fetchData();
    } catch {
      setError('Failed to undo task');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-lg text-gray-500">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-primary-600">HomeHub</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">
              {user?.family_member_name || user?.username}
            </span>
            <nav className="flex gap-4">
              <Link to="/tasks" className="text-sm text-primary-600 hover:text-primary-700">
                Tasks
              </Link>
              <Link to="/history" className="text-sm text-primary-600 hover:text-primary-700">
                History
              </Link>
              <Link to="/settings" className="text-sm text-primary-600 hover:text-primary-700">
                Settings
              </Link>
              <button
                onClick={logout}
                className="text-sm text-gray-600 hover:text-gray-700"
              >
                Logout
              </button>
            </nav>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6">
        {error && (
          <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-md">{error}</div>
        )}

        {/* Stats */}
        {data && (
          <div className="mb-6 grid grid-cols-2 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <div className="text-sm text-gray-600">Today</div>
              <div className="text-2xl font-bold text-primary-600">
                {data.stats.today_completed}/{data.stats.today_total}
              </div>
              <ProgressBar completed={data.stats.today_completed} total={data.stats.today_total} />
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <div className="text-sm text-gray-600">This Week</div>
              <div className="text-2xl font-bold text-primary-600">
                {data.stats.week_completed}/{data.stats.week_total}
              </div>
              <ProgressBar completed={data.stats.week_completed} total={data.stats.week_total} />
            </div>
          </div>
        )}

        {/* Today's Tasks */}
        {data && data.today.length > 0 && (
          <section className="mb-8">
            <h2 className="text-xl font-semibold mb-4">Today's Tasks</h2>
            <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
              {data.today.map((occ) => (
                <TaskCard
                  key={occ.id}
                  occurrence={occ}
                  onComplete={() => handleComplete(occ)}
                  onUndo={() => handleUndo(occ)}
                />
              ))}
            </div>
          </section>
        )}

        {/* Upcoming */}
        {data && data.upcoming.length > 0 && (
          <section className="mb-8">
            <h2 className="text-xl font-semibold mb-4">Upcoming</h2>
            <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
              {data.upcoming.slice(0, 6).map((occ) => (
                <TaskCard key={occ.id} occurrence={occ} compact />
              ))}
            </div>
          </section>
        )}

        {data && data.today.length === 0 && data.upcoming.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            <p className="text-lg">No tasks scheduled</p>
            <Link to="/tasks" className="text-primary-600 hover:text-primary-700">
              Create your first task →
            </Link>
          </div>
        )}
      </main>
    </div>
  );
}
