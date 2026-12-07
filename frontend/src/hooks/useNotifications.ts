import { useState, useEffect, useCallback } from 'react';
import {
  getVapidPublicKey,
  subscribeToPush,
  getNotificationPreferences,
  updateNotificationPreferences,
  type NotificationPreferences,
  type PushSubscriptionJSON,
} from '../services/api';

interface UseNotificationsReturn {
  permission: NotificationPermission;
  preferences: NotificationPreferences | null;
  loading: boolean;
  error: string | null;
  requestPermission: () => Promise<boolean>;
  subscribe: () => Promise<boolean>;
  updatePreferences: (prefs: Partial<NotificationPreferences>) => Promise<void>;
  isSubscribed: boolean;
}

export function useNotifications(): UseNotificationsReturn {
  const [permission, setPermission] = useState<NotificationPermission>(
    'default' in Notification ? Notification.permission : 'denied'
  );
  const [preferences, setPreferences] = useState<NotificationPreferences | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isSubscribed, setIsSubscribed] = useState(false);

  // Check if service worker is registered and user is subscribed
  useEffect(() => {
    if ('serviceWorker' in navigator && 'PushManager' in window) {
      navigator.serviceWorker.ready.then((registration) => {
        registration.pushManager.getSubscription().then((subscription) => {
          setIsSubscribed(!!subscription);
        });
      });
    }
  }, []);

  // Load preferences
  const loadPreferences = useCallback(async () => {
    try {
      const prefs = await getNotificationPreferences();
      setPreferences(prefs);
      setError(null);
    } catch (err) {
      console.error('Failed to load notification preferences:', err);
      setError('Failed to load preferences');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadPreferences();
  }, [loadPreferences]);

  // Request notification permission
  const requestPermission = useCallback(async (): Promise<boolean> => {
    if (!('Notification' in window)) {
      setError('Notifications are not supported in this browser');
      return false;
    }

    try {
      const result = await Notification.requestPermission();
      setPermission(result);
      setError(null);
      return result === 'granted';
    } catch (err) {
      console.error('Failed to request permission:', err);
      setError('Failed to request notification permission');
      return false;
    }
  }, []);

  // Subscribe to push notifications
  const subscribe = useCallback(async (): Promise<boolean> => {
    if (!('serviceWorker' in navigator) || !('PushManager' in window)) {
      setError('Push notifications are not supported in this browser');
      return false;
    }

    if (permission !== 'granted') {
      setError('Notification permission not granted');
      return false;
    }

    try {
      // Register service worker
      const registration = await navigator.serviceWorker.register('/sw.js', {
        scope: '/',
      });

      // Get VAPID public key from server
      const { public_key: vapidPublicKey } = await getVapidPublicKey();

      if (!vapidPublicKey) {
        setError('Push notifications not configured on server');
        return false;
      }

      // Subscribe to push
      const subscription = await registration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(vapidPublicKey),
      });

      // Register subscription with backend
      const subscriptionData = subscription.toJSON();
      await subscribeToPush(subscriptionData as PushSubscriptionJSON, 'HomeHub PWA');

      setIsSubscribed(true);
      setError(null);
      return true;
    } catch (err) {
      console.error('Failed to subscribe to push:', err);
      setError('Failed to subscribe to notifications');
      return false;
    }
  }, [permission]);

  // Update preferences
  const updatePreferences = useCallback(
    async (prefs: Partial<NotificationPreferences>) => {
      try {
        const updated = await updateNotificationPreferences(prefs);
        setPreferences(updated);
        setError(null);
      } catch (err) {
        console.error('Failed to update preferences:', err);
        setError('Failed to update preferences');
        throw err;
      }
    },
    []
  );

  return {
    permission,
    preferences,
    loading,
    error,
    requestPermission,
    subscribe,
    updatePreferences,
    isSubscribed,
  };
}

// Helper function to convert VAPID key
function urlBase64ToUint8Array(base64String: string): Uint8Array {
  const padding = '='.repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, '+').replace(/_/g, '/');

  const rawData = window.atob(base64);
  const outputArray = new Uint8Array(rawData.length);

  for (let i = 0; i < rawData.length; ++i) {
    outputArray[i] = rawData.charCodeAt(i);
  }
  return outputArray;
}
