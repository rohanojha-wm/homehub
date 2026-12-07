import { useState } from 'react';
import type { Task, FamilyMember } from '../types';

interface TaskFormProps {
  task?: Task | null;
  members: FamilyMember[];
  onSubmit: (data: any) => void;
  onCancel: () => void;
}

export default function TaskForm({ task, members, onSubmit, onCancel }: TaskFormProps) {
  const [title, setTitle] = useState(task?.title || '');
  const [description, setDescription] = useState(task?.description || '');
  const [assignmentType, setAssignmentType] = useState<'individual' | 'shared'>(
    (task?.assignment_type as 'individual' | 'shared') || 'individual'
  );
  const [assignedMemberId, setAssignedMemberId] = useState<number | undefined>(
    task?.assigned_member_id
  );
  const [recurrenceType, setRecurrenceType] = useState<'daily' | 'weekly' | 'monthly' | 'annual'>(
    (task?.recurrence_type as 'daily' | 'weekly' | 'monthly' | 'annual') || 'daily'
  );
  const [dueTime, setDueTime] = useState(task?.due_time || '');

  // Reminder settings
  const [remindersEnabled, setRemindersEnabled] = useState(true);
  const [reminderTiming, setReminderTiming] = useState<'at_due_time' | 'one_hour_before' | 'one_day_before'>('at_due_time');
  const [notifyAllMembers, setNotifyAllMembers] = useState(false);

  // Recurrence config based on type
  const [weekdays, setWeekdays] = useState<number[]>([1, 2, 3, 4, 5]); // Mon-Fri
  const [monthlyDay, setMonthlyDay] = useState<number>(1);
  const [annualMonth, setAnnualMonth] = useState<number>(1);
  const [annualDay, setAnnualDay] = useState<number>(1);

  const getRecurrenceConfig = () => {
    switch (recurrenceType) {
      case 'daily':
        return JSON.stringify({});
      case 'weekly':
        return JSON.stringify({ weekdays });
      case 'monthly':
        return JSON.stringify({ day: monthlyDay });
      case 'annual':
        return JSON.stringify({ month: annualMonth, day: annualDay });
      default:
        return '{}';
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      title,
      description: description || undefined,
      assignment_type: assignmentType,
      assigned_member_id: assignmentType === 'individual' ? assignedMemberId : undefined,
      recurrence_type: recurrenceType,
      recurrence_config: getRecurrenceConfig(),
      due_time: dueTime || undefined,
      // Reminder settings
      reminders_enabled: remindersEnabled,
      reminder_timing: reminderTiming,
      notify_all_members: notifyAllMembers,
    });
  };

  const toggleWeekday = (day: number) => {
    setWeekdays(prev =>
      prev.includes(day) ? prev.filter(d => d !== day) : [...prev, day]
    );
  };

  const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Title *</label>
        <input
          type="text"
          required
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows={2}
          className="w-full px-3 py-2 border border-gray-300 rounded-md"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Assignment Type *</label>
        <div className="flex gap-4">
          <label className="flex items-center">
            <input
              type="radio"
              checked={assignmentType === 'individual'}
              onChange={() => setAssignmentType('individual')}
              className="mr-2"
            />
            Individual
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              checked={assignmentType === 'shared'}
              onChange={() => setAssignmentType('shared')}
              className="mr-2"
            />
            Shared
          </label>
        </div>
      </div>

      {assignmentType === 'individual' && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Assign To</label>
          <select
            value={assignedMemberId || ''}
            onChange={(e) => setAssignedMemberId(e.target.value ? Number(e.target.value) : undefined)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md"
          >
            <option value="">Select family member</option>
            {members.map((m) => (
              <option key={m.id} value={m.id}>{m.display_name}</option>
            ))}
          </select>
        </div>
      )}

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Recurrence *</label>
        <select
          value={recurrenceType}
          onChange={(e) => setRecurrenceType(e.target.value as any)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md"
        >
          <option value="daily">Daily</option>
          <option value="weekly">Weekly</option>
          <option value="monthly">Monthly</option>
          <option value="annual">Annual</option>
        </select>
      </div>

      {recurrenceType === 'weekly' && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Weekdays</label>
          <div className="flex flex-wrap gap-2">
            {dayNames.map((name, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => toggleWeekday(idx)}
                className={`px-3 py-1 rounded text-sm ${
                  weekdays.includes(idx)
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 text-gray-700'
                }`}
              >
                {name}
              </button>
            ))}
          </div>
        </div>
      )}

      {recurrenceType === 'monthly' && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Day of Month</label>
          <select
            value={monthlyDay}
            onChange={(e) => setMonthlyDay(Number(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 rounded-md"
          >
            {Array.from({ length: 31 }, (_, i) => i + 1).map((day) => (
              <option key={day} value={day}>{day}</option>
            ))}
            <option value={-1}>Last day of month</option>
          </select>
        </div>
      )}

      {recurrenceType === 'annual' && (
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Month</label>
            <select
              value={annualMonth}
              onChange={(e) => setAnnualMonth(Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            >
              {monthNames.map((name, idx) => (
                <option key={idx} value={idx + 1}>{name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Day</label>
            <select
              value={annualDay}
              onChange={(e) => setAnnualDay(Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            >
              {Array.from({ length: 31 }, (_, i) => i + 1).map((day) => (
                <option key={day} value={day}>{day}</option>
              ))}
            </select>
          </div>
        </div>
      )}

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Due Time (optional)</label>
        <input
          type="time"
          value={dueTime}
          onChange={(e) => setDueTime(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md"
        />
      </div>

      {/* Reminder Settings */}
      <div className="border-t pt-4">
        <div className="flex items-center justify-between mb-3">
          <label className="text-sm font-medium text-gray-700">Enable Reminders</label>
          <label className="relative inline-flex items-center cursor-pointer">
            <input
              type="checkbox"
              checked={remindersEnabled}
              onChange={(e) => setRemindersEnabled(e.target.checked)}
              className="sr-only peer"
            />
            <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
          </label>
        </div>

        {remindersEnabled && (
          <div className="space-y-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Reminder Timing</label>
              <select
                value={reminderTiming}
                onChange={(e) => setReminderTiming(e.target.value as any)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="at_due_time">At due time</option>
                <option value="one_hour_before">1 hour before</option>
                <option value="one_day_before">1 day before</option>
              </select>
            </div>

            {assignmentType === 'shared' && (
              <div className="flex items-center justify-between">
                <div>
                  <label className="text-sm font-medium text-gray-700">Notify all household members</label>
                  <p className="text-xs text-gray-500">Send reminders to everyone for shared tasks</p>
                </div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input
                    type="checkbox"
                    checked={notifyAllMembers}
                    onChange={(e) => setNotifyAllMembers(e.target.checked)}
                    className="sr-only peer"
                  />
                  <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
                </label>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="flex gap-3 pt-4">
        <button
          type="submit"
          className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
        >
          {task ? 'Update Task' : 'Create Task'}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
        >
          Cancel
        </button>
      </div>
    </form>
  );
}
