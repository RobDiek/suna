import * as Sentry from '@sentry/nextjs';

// Default DSN so first event is sent even when env is not set
const SENTRY_DSN_DEFAULT =
  'https://1413159d112c20186fb91d281afe7136@o4510849162412032.ingest.de.sentry.io/4510849256456272';
const dsn = process.env.SENTRY_DSN || process.env.NEXT_PUBLIC_SENTRY_DSN || SENTRY_DSN_DEFAULT;

if (dsn) {
  Sentry.init({
    dsn,
    tracesSampleRate: process.env.NODE_ENV === 'development' ? 1.0 : 0.1,
    debug: process.env.NODE_ENV === 'development',
  });
}
