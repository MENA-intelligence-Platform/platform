/**
 * Sentry is an optional integration. Initialised only when NEXT_PUBLIC_SENTRY_DSN
 * is set at runtime. @sentry/nextjs does not need to be installed for the build
 * to succeed — the dynamic require is guarded.
 */
export function initSentry(): void {
  if (typeof process === "undefined") return;
  const dsn = process.env.NEXT_PUBLIC_SENTRY_DSN;
  if (!dsn) return;

  try {
    // eslint-disable-next-line @typescript-eslint/no-var-requires
    const Sentry = require("@sentry/nextjs") as {
      init: (opts: Record<string, unknown>) => void;
    };
    Sentry.init({
      dsn,
      environment: process.env.NODE_ENV ?? "production",
      release: process.env.NEXT_PUBLIC_RELEASE_VERSION,
      tracesSampleRate: 0.1,
      sendDefaultPii: false,
    });
  } catch {
    // @sentry/nextjs not installed — skip silently
  }
}
