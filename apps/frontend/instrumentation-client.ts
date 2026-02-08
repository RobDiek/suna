import * as Sentry from "@sentry/nextjs";

export const onRouterTransitionStart = Sentry.captureRouterTransitionStart;

if (typeof window !== 'undefined') {
  Sentry.init({
    dsn: "https://1413159d112c20186fb91d281afe7136@o4510849162412032.ingest.de.sentry.io/4510849256456272",
    environment: process.env.NODE_ENV,
    integrations: [
      Sentry.replayIntegration({
        maskAllText: true,
        blockAllMedia: true,
      }),
    ],
    tracesSampleRate: 1.0,
    replaysSessionSampleRate: 0.1,
    replaysOnErrorSampleRate: 1.0,
  });
}

import posthog from 'posthog-js';

if (process.env.NEXT_PUBLIC_POSTHOG_KEY) {
  posthog.init(process.env.NEXT_PUBLIC_POSTHOG_KEY, {
    api_host: '/ingest',
    ui_host: 'https://eu.posthog.com',
    defaults: '2025-05-24',
    capture_exceptions: true, 
    debug: process.env.NODE_ENV === 'development',
    // Use localStorage only to avoid cookie header size issues (431 errors)
    // This prevents PostHog from storing data in cookies, which can cause headers to exceed size limits
    persistence: 'localStorage',
    // Disable session recording to reduce data storage
    disable_session_recording: true,
  });
}
