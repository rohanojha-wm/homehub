import { useState } from 'react';
import { useNotifications } from '../hooks/useNotifications';
import type { NotificationPreferences } from '../services/api';

export default function NotificationSettings() {
  const {
    permission,
    preferences,
    loading,
    error,
    requestPermission,
    subscribe,
    updatePreferences,
    isSubscribed,
  } = useNotifications();

  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const handleEnableNotifications = async () => {
    setMessage(null);
    
    // Request permission
    const granted = await requestPermission();
    if (!granted) {
      setMessage('Notification permission denied. Please enable notifications in your browser settings.');
      return;
    }

    // Subscribe to push
    const subscribed = await subscribe();
    if (subscribed) {
      setMessage('Notifications enabled successfully!');
    }
  };

  const handleToggle = async (field: keyof NotificationPreferences, value: boolean) => {
    if (!preferences) return;
    
    setSaving(true);
    setMessage(null);
    
    try {
      await updatePreferences({ [field]: value });
      setMessage('Settings saved');
    } catch {
      setMessage('Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  const handleSummaryTimeChange = async (time: string) => {
    if (!preferences) return;
    
    setSaving(true);
    setMessage(null);
    
    try {
      await updatePreferences({ summary_time: time });
      setMessage('Settings saved');
    } catch {
      setMessage('Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="text-gray-500">Loading notification settings...</div>;
  }

  return (
    <div className="space-y-6">
      {error && (
        <div className="p-3 bg-red-50 text-red-700 rounded-md">{error}</div>
      )}
      
      {message && (
        <div className="p-3 bg-blue-50 text-blue-700 rounded-md">{message}</div>
      )}

      {/* Permission Status */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold mb-4">Notification Permission</h3>
        
        {permission === 'granted' ? (
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-green-600">
              <span className="text-xl">✓</span>
              <span>Notifications are enabled</span>
            </div>
            {isSubscribed ? (
              <div className="flex items-center gap-2 text-green-600">
                <span className="text-xl">✓</span>
                <span>This device is subscribed to push notifications</span>
              </div>
            ) : (
              <button
                onClick={subscribe}
                className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
              >
                Subscribe to Push Notifications
              </button>
            )}
          </div>
        ) : permission === 'denied' ? (
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-red-600">
              <span className="text-xl">✗</span>
              <span>Notifications are blocked</span>
            </div>
            <p className="text-sm text-gray-600">
              Please enable notifications for this site in your browser settings, then refresh the page.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-gray-600">
              <span className="text-xl">?</span>
              <span>Notification permission not yet requested</span>
            </div>
            <button
              onClick={handleEnableNotifications}
              className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
            >
              Enable Notifications
            </button>
          </div>
        )}
      </div>

      {/* Notification Preferences */}
      {preferences && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Notification Preferences</h3>
          
          <div className="space-y-4">
            {/* Push Notifications */}
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium">Push Notifications</div>
                <div className="text-sm text-gray-500">
                  Receive notifications on this device
                </div>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={preferences.push_enabled}
                  onChange={(e) => handleToggle('push_enabled', e.target.checked)}
                  disabled={saving || !isSubscribed}
                  className="sr-only peer"
                />
                <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>

            {/* Task Reminders */}
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium">Task Reminders</div>
                <div className="text-sm text-gray-500">
                  Get notified about upcoming tasks
                </div>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={preferences.task_reminders_enabled}
                  onChange={(e) => handleToggle('task_reminders_enabled', e.target.checked)}
                  disabled={saving}
                  className="sr-only peer"
                />
                <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>

            {/* Overdue Reminders */}
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium">Overdue Reminders</div>
                <div className="text-sm text-gray-500">
                  Get notified about overdue tasks
                </div>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={preferences.overdue_reminders_enabled}
                  onChange={(e) => handleToggle('overdue_reminders_enabled', e.target.checked)}
                  disabled={saving}
                  className="sr-only peer"
                />
                <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>

            {/* Daily Summary */}
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium">Daily Summary</div>
                <div className="text-sm text-gray-500">
                  Receive a daily digest of your tasks
                </div>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={preferences.daily_summary_enabled}
                  onChange={(e) => handleToggle('daily_summary_enabled', e.target.checked)}
                  disabled={saving}
                  className="sr-only peer"
                />
                <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>

            {/* Summary Time */}
            {preferences.daily_summary_enabled && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Summary Time
                </label>
                <input
                  type="time"
                  value={preferences.summary_time}
                  onChange={(e) => handleSummaryTimeChange(e.target.value)}
                  disabled={saving}
                  className="px-3 py-2 border border-gray-300 rounded-md"
                />
              </div>
            )}
          </div>
        </div>
      )}

      {/* Information */}
      <div className="bg-blue-50 rounded-lg p-4">
        <h4 className="font-semibold text-blue-900 mb-2">About Notifications</h4>
        <ul className="text-sm text-blue-800 space-y-1">
          <li>• Notifications help you stay on top of household tasks</li>
          <li>• Reminders are sent based on task due times</li>
          <li>• You can customize settings per task in the task editor</li>
          <li>• All notification settings are specific to your account</li>
        </ul>
      </div>
    </div>
  );
}
