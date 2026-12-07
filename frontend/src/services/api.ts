import axios from 'axios';
import type { FamilyMember, User, Task, Occurrence, CompletionHistory, DashboardData } from '../types';

// Notification types
export interface NotificationPreferences {
  push_enabled: boolean;
  task_reminders_enabled: boolean;
  overdue_reminders_enabled: boolean;
  daily_summary_enabled: boolean;
  summary_time: string;
  default_reminder_timing: string;
  overdue_interval_minutes: number;
}

export interface PushSubscription {
  id: number;
  device_name?: string;
  is_active: boolean;
  created_at: string;
}

export interface ReminderConfig {
  task_id: number;
  reminders_enabled: boolean;
  timing: string;
  notify_all_members: boolean;
}

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

// Auth
export const login = async (username: string, password: string) => {
  const { data } = await api.post('/auth/login', { username, password });
  return data as { access_token: string };
};

export const logout = async () => {
  await api.post('/auth/logout');
  localStorage.removeItem('token');
};

export const getMe = async () => {
  const { data } = await api.get('/auth/me');
  return data as User;
};

// Family Members
export const getFamilyMembers = async () => {
  const { data } = await api.get('/family-members');
  return data as FamilyMember[];
};

export const createFamilyMember = async (data: { display_name: string; avatar_color?: string }) => {
  const { data: result } = await api.post('/family-members', data);
  return result as FamilyMember;
};

export const updateFamilyMember = async (id: number, data: { display_name?: string; avatar_color?: string; is_active?: boolean }) => {
  const { data: result } = await api.put(`/family-members/${id}`, data);
  return result as FamilyMember;
};

// Tasks
export const getTasks = async () => {
  const { data } = await api.get('/tasks');
  return data as Task[];
};

export const getTask = async (id: number) => {
  const { data } = await api.get(`/tasks/${id}`);
  return data as Task;
};

export const createTask = async (data: {
  title: string;
  description?: string;
  assignment_type: string;
  assigned_member_id?: number;
  recurrence_type: string;
  recurrence_config: string;
  due_time?: string;
}) => {
  const { data: result } = await api.post('/tasks', data);
  return result as Task;
};

export const updateTask = async (id: number, data: Partial<{
  title: string;
  description: string;
  assignment_type: string;
  assigned_member_id: number;
  recurrence_type: string;
  recurrence_config: string;
  due_time: string;
  is_active: boolean;
}>) => {
  const { data: result } = await api.put(`/tasks/${id}`, data);
  return result as Task;
};

export const deleteTask = async (id: number) => {
  await api.delete(`/tasks/${id}`);
};

// Occurrences
export const getTodayOccurrences = async () => {
  const { data } = await api.get('/occurrences/today');
  return data as Occurrence[];
};

export const getOccurrences = async (params?: { status?: string; date_from?: string; date_to?: string }) => {
  const { data } = await api.get('/occurrences', { params });
  return data as Occurrence[];
};

export const completeOccurrence = async (id: number, userId: number) => {
  const { data } = await api.post(`/occurrences/${id}/complete`, { user_id: userId });
  return data as Occurrence;
};

export const undoOccurrence = async (id: number, userId: number) => {
  const { data } = await api.post(`/occurrences/${id}/undo`, { user_id: userId });
  return data as Occurrence;
};

export const getHistory = async () => {
  const { data } = await api.get('/occurrences/history');
  return data as CompletionHistory[];
};

// Dashboard
export const getDashboard = async () => {
  const { data } = await api.get('/dashboard');
  return data as DashboardData;
};

// Notifications
export const getVapidPublicKey = async () => {
  const { data } = await api.get('/notifications/vapid-public-key');
  return data as { public_key: string };
};

export const subscribeToPush = async (subscription: PushSubscriptionInit, deviceName?: string) => {
  const { data } = await api.post('/notifications/subscribe', {
    endpoint: subscription.endpoint,
    keys: subscription.toJSON().keys,
    device_name: deviceName,
  });
  return data as PushSubscription;
};

export const getSubscriptions = async () => {
  const { data } = await api.get('/notifications/subscriptions');
  return data as PushSubscription[];
};

export const unsubscribe = async (subscriptionId: number) => {
  await api.delete(`/notifications/subscriptions/${subscriptionId}`);
};

export const getNotificationPreferences = async () => {
  const { data } = await api.get('/notifications/preferences');
  return data as NotificationPreferences;
};

export const updateNotificationPreferences = async (prefs: Partial<NotificationPreferences>) => {
  const { data } = await api.put('/notifications/preferences', prefs);
  return data as NotificationPreferences;
};

export const getTaskReminderConfig = async (taskId: number) => {
  const { data } = await api.get(`/notifications/task-config/${taskId}`);
  return data as ReminderConfig;
};

export const updateTaskReminderConfig = async (taskId: number, config: {
  reminders_enabled?: boolean;
  timing?: string;
  notify_all_members?: boolean;
}) => {
  const { data } = await api.put(`/notifications/task-config/${taskId}`, config);
  return data as ReminderConfig;
};

export interface PushSubscriptionInit {
  endpoint: string;
  toJSON: () => { keys: { p256dh: string; auth: string } };
}

export default api;
