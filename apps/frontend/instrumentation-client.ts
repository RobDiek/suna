import * as Sentry from '@sentry/nextjs';
import posthog from 'posthog-js';

// Default DSN so first event is sent even when env is not set (override via NEXT_PUBLIC_SENTRY_DSN)
const SENTRY_DSN_DEFAULT =
  'https://1413159d112c20186fb91d281afe7136@o4510849162412032.ingest.de.sentry.io/4510849256456272';
const sentryDsn = process.env.NEXT_PUBLIC_SENTRY_DSN || SENTRY_DSN_DEFAULT;
if (sentryDsn) {
  Sentry.init({
    dsn: sentryDsn,
    sendDefaultPii: false,
    tracesSampleRate: process.env.NODE_ENV === 'development' ? 1.0 : 0.1,
    debug: process.env.NODE_ENV === 'development',
  });
}
export const onRouterTransitionStart = Sentry.captureRouterTransitionStart;

if (process.env.NEXT_PUBLIC_POSTHOG_KEY) {
  posthog.init(process.env.NEXT_PUBLIC_POSTHOG_KEY, {
    api_host: '/ingest',
    ui_host: 'https://eu.posthog.com',
    defaults: '2025-05-24',
    capture_exceptions: true,
    debug: process.env.NODE_ENV === 'development',
    persistence: 'localStorage',
    disable_session_recording: true,
  });
}
