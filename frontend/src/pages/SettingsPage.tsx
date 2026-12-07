import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { getFamilyMembers, createFamilyMember, updateFamilyMember } from '../services/api';
import type { FamilyMember } from '../types';
import NotificationSettings from '../components/NotificationSettings';

export default function SettingsPage() {
  const { user, logout } = useAuth();
  const [members, setMembers] = useState<FamilyMember[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [displayName, setDisplayName] = useState('');
  const [avatarColor, setAvatarColor] = useState('#6366f1');
  const [error, setError] = useState('');

  const fetchMembers = async () => {
    try {
      const data = await getFamilyMembers();
      setMembers(data);
      setError('');
    } catch {
      setError('Failed to load family members');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMembers();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createFamilyMember({ display_name: displayName, avatar_color: avatarColor });
      setDisplayName('');
      setAvatarColor('#6366f1');
      setShowForm(false);
      await fetchMembers();
    } catch {
      setError('Failed to create family member');
    }
  };

  const handleToggleActive = async (member: FamilyMember) => {
    try {
      await updateFamilyMember(member.id, { is_active: !member.is_active });
      await fetchMembers();
    } catch {
      setError('Failed to update family member');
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
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-primary-600">Settings</h1>
          <nav className="flex gap-4">
            <Link to="/" className="text-sm text-primary-600 hover:text-primary-700">Dashboard</Link>
            <Link to="/tasks" className="text-sm text-primary-600 hover:text-primary-700">Tasks</Link>
            <button onClick={logout} className="text-sm text-gray-600 hover:text-gray-700">Logout</button>
          </nav>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-6">
        {error && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-md">{error}</div>}

        <section className="mb-8">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold">Family Members</h2>
            <button
              onClick={() => setShowForm(true)}
              className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
            >
              + Add Member
            </button>
          </div>

          {showForm && (
            <div className="mb-6 bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">Add Family Member</h3>
              <form onSubmit={handleCreate} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Display Name *</label>
                  <input
                    type="text"
                    required
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Avatar Color</label>
                  <input
                    type="color"
                    value={avatarColor}
                    onChange={(e) => setAvatarColor(e.target.value)}
                    className="w-20 h-10 border border-gray-300 rounded"
                  />
                </div>
                <div className="flex gap-3">
                  <button
                    type="submit"
                    className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
                  >
                    Create
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowForm(false)}
                    className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
                  >
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          )}

          <div className="grid gap-4 md:grid-cols-2">
            {members.map((member) => (
              <div key={member.id} className="bg-white rounded-lg shadow p-4">
                <div className="flex items-center gap-3 mb-2">
                  <div
                    className="w-10 h-10 rounded-full flex items-center justify-center text-white font-semibold"
                    style={{ backgroundColor: member.avatar_color }}
                  >
                    {member.display_name[0]}
                  </div>
                  <div>
                    <div className="font-semibold">{member.display_name}</div>
                    <div className="text-sm text-gray-500">
                      {member.is_active ? 'Active' : 'Inactive'}
                    </div>
                  </div>
                </div>
                <button
                  onClick={() => handleToggleActive(member)}
                  className={`text-sm ${
                    member.is_active ? 'text-red-600 hover:text-red-700' : 'text-green-600 hover:text-green-700'
                  }`}
                >
                  {member.is_active ? 'Deactivate' : 'Activate'}
                </button>
              </div>
            ))}
          </div>
        </section>

        <section className="mb-8">
          <h2 className="text-xl font-semibold mb-4">Notification Settings</h2>
          <NotificationSettings />
        </section>

        <section className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Application Info</h2>
          <div className="space-y-2 text-sm text-gray-600">
            <div><strong>Logged in as:</strong> {user?.family_member_name || user?.username}</div>
            <div><strong>Role:</strong> {user?.role}</div>
            <div><strong>Household Timezone:</strong> America/Chicago</div>
          </div>
        </section>
      </main>
    </div>
  );
}
