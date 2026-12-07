import type { Occurrence } from '../types';

interface TaskCardProps {
  occurrence: Occurrence;
  onComplete?: () => void;
  onUndo?: () => void;
  compact?: boolean;
}

export default function TaskCard({ occurrence, onComplete, onUndo, compact }: TaskCardProps) {
  const isCompleted = occurrence.status === 'completed';
  const isShared = occurrence.assignment_type === 'shared';

  return (
    <div
      className={`bg-white rounded-lg shadow p-4 ${
        isCompleted ? 'opacity-60' : ''
      }`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <h3 className={`font-semibold ${isCompleted ? 'line-through text-gray-500' : 'text-gray-900'}`}>
              {occurrence.task_title}
            </h3>
            {isShared && (
              <span className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded">
                Shared
              </span>
            )}
          </div>
          <div className="text-sm text-gray-500">
            {occurrence.scheduled_date}
            {occurrence.due_time && ` • ${occurrence.due_time}`}
          </div>
          {occurrence.assigned_member_name && (
            <div className="text-sm text-gray-600 mt-1">
              Assigned to {occurrence.assigned_member_name}
            </div>
          )}
          {isCompleted && occurrence.completed_by_name && (
            <div className="text-sm text-green-600 mt-1">
              ✓ Completed by {occurrence.completed_by_name}
            </div>
          )}
        </div>
        {!compact && (
          <div className="ml-4">
            {isCompleted ? (
              onUndo && (
                <button
                  onClick={onUndo}
                  className="text-sm text-gray-500 hover:text-gray-700"
                >
                  Undo
                </button>
              )
            ) : (
              onComplete && (
                <button
                  onClick={onComplete}
                  className="px-3 py-1.5 bg-primary-600 text-white text-sm rounded-md hover:bg-primary-700"
                >
                  Complete
                </button>
              )
            )}
          </div>
        )}
      </div>
    </div>
  );
}
