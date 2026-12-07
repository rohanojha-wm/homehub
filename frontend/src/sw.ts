/// <reference lib="webworker" />

// HomeHub Service Worker for Push Notifications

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

declare let self: ServiceWorkerGlobalScope;

// Handle push events
self.addEventListener('push', (event) => {
  const pushEvent = event as PushEvent;
  pushEvent.waitUntil(handlePush(pushEvent));
});

async function handlePush(event: PushEvent) {
  const data: NotificationData = event.data?.json() || {};

  const options: NotificationOptions & { actions?: Array<{ action: string; title: string }> } = {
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
  const notificationEvent = event as NotificationEvent;
  notificationEvent.notification.close();

  if (notificationEvent.action === 'dismiss') {
    return;
  }

  // Open or focus HomeHub
  notificationEvent.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clientList) => {
      // Check if HomeHub is already open
      for (const client of clientList) {
        if (client.url.includes(self.location.origin) && 'focus' in client) {
          return client.focus();
        }
      }

      // Open new window
      if (self.clients.openWindow) {
        const url = notificationEvent.notification.data?.occurrenceId
          ? `/?occurrence=${notificationEvent.notification.data.occurrenceId}`
          : '/';
        return self.clients.openWindow(url);
      }
    })
  );
});

// Handle notification close
self.addEventListener('notificationclose', (event) => {
  const notificationEvent = event as NotificationEvent;
  // Could track dismissal analytics here
  console.log('Notification closed:', notificationEvent.notification.tag);
});

// Install event
self.addEventListener('install', (_event) => {
  console.log('Service Worker installing...');
  self.skipWaiting();
});

// Activate event
self.addEventListener('activate', (event) => {
  console.log('Service Worker activating...');
  const extendableEvent = event as ExtendableEvent;
  extendableEvent.waitUntil(self.clients.claim());
});

// Type definitions for service worker
interface PushEvent extends ExtendableEvent {
  data?: {
    json(): any;
  };
}

interface NotificationEvent extends ExtendableEvent {
  notification: {
    close(): void;
    tag?: string;
    data?: {
      occurrenceId?: number;
      taskId?: number;
    };
  };
  action?: string;
}

interface ExtendableEvent extends Event {
  waitUntil(fn: Promise<any>): void;
}