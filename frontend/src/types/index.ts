export interface FamilyMember {
  id: number;
  display_name: string;
  avatar_color: string;
  is_active: boolean;
  created_at: string;
}

export interface User {
  id: number;
  family_member_id: number;
  username: string;
  role: string;
  is_active: boolean;
  family_member_name?: string;
}

export interface Task {
  id: number;
  title: string;
  description?: string;
  assignment_type: 'individual' | 'shared';
  assigned_member_id?: number;
  assigned_member_name?: string;
  recurrence_type: 'daily' | 'weekly' | 'monthly' | 'annual';
  recurrence_config: string;
  due_time?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Occurrence {
  id: number;
  task_id: number;
  task_title?: string;
  scheduled_date: string;
  due_at?: string;
  due_time?: string;
  status: 'pending' | 'completed';
  completed_by_user_id?: number;
  completed_by_name?: string;
  completed_at?: string;
  assigned_member_id?: number;
  assigned_member_name?: string;
  assignment_type?: string;
  avatar_color?: string;
}

export interface CompletionHistory {
  id: number;
  task_occurrence_id: number;
  task_title?: string;
  action: 'completed' | 'undone';
  actor_user_id: number;
  actor_name?: string;
  timestamp: string;
}

export interface DashboardStats {
  today_total: number;
  today_completed: number;
  today_pending: number;
  week_total: number;
  week_completed: number;
  today_date: string;
}

export interface DashboardData {
  today: Occurrence[];
  weekly: Occurrence[];
  monthly: Occurrence[];
  annual: Occurrence[];
  upcoming: Occurrence[];
  stats: DashboardStats;
}
