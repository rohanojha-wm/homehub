/// <reference lib="webworker" />

// HomeHub Service Worker for Push Notifications

interface PushEvent extends ExtendableEvent {
  waitUntil: (promise: Promise<any>) => void;
}

interface NotificationData {
  type: string;
  title: string;
  body: string;
  occurrenceId?: number;
  taskId?: number;
  icon?: string;
  badge?: string;
  tag?: string;
  requireInteraction?: boolean;
}

// Handle push events
self.addEventListener('push', (event: PushEvent) => {
  event.waitUntil(handlePush(event));
});

async function handlePush(event: PushEvent) {
  const data: NotificationData = event.data?.json() || {};

  const options: NotificationOptions = {
    body: data.body,
    icon: data.icon || '/icon-192.png',
    badge: data.badge || '/badge-72.png',
    tag: data.tag,
    requireInteraction: data.requireInteraction || false,
    data: {
      type: data.type,
      occurrenceId: data.occurrenceId,
      taskId: data.taskId,
    },
    actions: [
      { action: 'open', title: 'Open HomeHub' },
      { action: 'dismiss', title: 'Dismiss' },
    ],
  };

  await self.registration.showNotification(data.title, options);
}

// Handle notification clicks
self.addEventListener('notificationclick', (event) => {
  event.notification.close();

  if (event.action === 'dismiss') {
    return;
  }

  // Open or focus HomeHub
  event.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clientList) => {
      // Check if HomeHub is already open
      for (const client of clientList) {
        if (client.url.includes(self.location.origin) && 'focus' in client) {
          return client.focus();
        }
      }

      // Open new window
      if (clients.openWindow) {
        const url = event.notification.data?.occurrenceId
          ? `/?occurrence=${event.notification.data.occurrenceId}`
          : '/';
        return clients.openWindow(url);
      }
    })
  );
});

// Handle notification close
self.addEventListener('notificationclose', (event) => {
  // Could track dismissal analytics here
  console.log('Notification closed:', event.notification.tag);
});

// Install event
self.addEventListener('install', (event) => {
  console.log('Service Worker installing...');
  self.skipWaiting();
});

// Activate event
self.addEventListener('activate', (event) => {
  console.log('Service Worker activating...');
  event.waitUntil(clients.claim());
});
