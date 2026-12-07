import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { getTasks, getFamilyMembers, createTask, updateTask, deleteTask, updateTaskReminderConfig } from '../services/api';
import type { Task, FamilyMember } from '../types';
import TaskForm from '../components/TaskForm';

export default function TasksPage() {
  const { user, logout } = useAuth();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [members, setMembers] = useState<FamilyMember[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [error, setError] = useState('');

  const fetchData = async () => {
    try {
      const [tasksData, membersData] = await Promise.all([getTasks(), getFamilyMembers()]);
      setTasks(tasksData);
      setMembers(membersData);
      setError('');
    } catch {
      setError('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleCreate = async (data: any) => {
    try {
      const { reminders_enabled, reminder_timing, notify_all_members, ...taskData } = data;
      const newTask = await createTask(taskData);
      
      // Save reminder config if enabled (don't fail if this errors)
      if (reminders_enabled !== undefined) {
        try {
          await updateTaskReminderConfig(newTask.id, {
            reminders_enabled,
            timing: reminder_timing,
            notify_all_members,
          });
        } catch (reminderError) {
          console.warn('Failed to save reminder config:', reminderError);
          // Don't fail task creation if reminder config fails
        }
      }
      
      setShowForm(false);
      await fetchData();
    } catch (error) {
      console.error('Failed to create task:', error);
      setError('Failed to create task');
    }
  };

  const handleUpdate = async (data: any) => {
    if (!editingTask) return;
    try {
      const { reminders_enabled, reminder_timing, notify_all_members, ...taskData } = data;
      await updateTask(editingTask.id, taskData);
      
      // Save reminder config if provided (don't fail if this errors)
      if (reminders_enabled !== undefined) {
        try {
          await updateTaskReminderConfig(editingTask.id, {
            reminders_enabled,
            timing: reminder_timing,
            notify_all_members,
          });
        } catch (reminderError) {
          console.warn('Failed to save reminder config:', reminderError);
          // Don't fail task update if reminder config fails
        }
      }
      
      setEditingTask(null);
      setShowForm(false);
      await fetchData();
    } catch (error) {
      console.error('Failed to update task:', error);
      setError('Failed to update task');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to deactivate this task?')) return;
    try {
      await deleteTask(id);
      await fetchData();
    } catch {
      setError('Failed to delete task');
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
          <h1 className="text-2xl font-bold text-primary-600">Manage Tasks</h1>
          <nav className="flex gap-4">
            <Link to="/" className="text-sm text-primary-600 hover:text-primary-700">Dashboard</Link>
            <Link to="/history" className="text-sm text-primary-600 hover:text-primary-700">History</Link>
            <button onClick={logout} className="text-sm text-gray-600 hover:text-gray-700">Logout</button>
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6">
        {error && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-md">{error}</div>}

        <div className="mb-6">
          <button
            onClick={() => { setEditingTask(null); setShowForm(true); }}
            className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
          >
            + New Task
          </button>
        </div>

        {showForm && (
          <div className="mb-6 bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-4">
              {editingTask ? 'Edit Task' : 'Create Task'}
            </h2>
            <TaskForm
              task={editingTask}
              members={members}
              onSubmit={editingTask ? handleUpdate : handleCreate}
              onCancel={() => { setShowForm(false); setEditingTask(null); }}
            />
          </div>
        )}

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {tasks.map((task) => (
            <div key={task.id} className="bg-white rounded-lg shadow p-4">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-gray-900">{task.title}</h3>
                <span className={`text-xs px-2 py-1 rounded ${
                  task.assignment_type === 'shared' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-700'
                }`}>
                  {task.assignment_type}
                </span>
              </div>
              {task.description && (
                <p className="text-sm text-gray-600 mb-2">{task.description}</p>
              )}
              <div className="text-sm text-gray-500 space-y-1">
                <div>Recurrence: {task.recurrence_type}</div>
                {task.assigned_member_name && (
                  <div>Assigned to: {task.assigned_member_name}</div>
                )}
                {task.due_time && <div>Due time: {task.due_time}</div>}
              </div>
              <div className="mt-4 flex gap-2">
                <button
                  onClick={() => { setEditingTask(task); setShowForm(true); }}
                  className="text-sm text-primary-600 hover:text-primary-700"
                >
                  Edit
                </button>
                <button
                  onClick={() => handleDelete(task.id)}
                  className="text-sm text-red-600 hover:text-red-700"
                >
                  Deactivate
                </button>
              </div>
            </div>
          ))}
        </div>

        {tasks.length === 0 && !showForm && (
          <div className="text-center py-12 text-gray-500">
            <p className="text-lg mb-2">No tasks yet</p>
            <button
              onClick={() => setShowForm(true)}
              className="text-primary-600 hover:text-primary-700"
            >
              Create your first task →
            </button>
          </div>
        )}
      </main>
    </div>
  );
}
