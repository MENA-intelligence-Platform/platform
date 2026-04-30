/**
 * k6 smoke test — basic sanity check before full load test.
 * Run: k6 run infra/load-tests/smoke.js -e BASE_URL=https://api.maghrebinsights.co
 */
import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";

export const options = {
  vus: 3,
  duration: "30s",
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<500"],
  },
};

export default function () {
  // Health check
  const health = http.get(`${BASE_URL}/healthz`);
  check(health, { "healthz 200": (r) => r.status === 200 });

  // Public catalog
  const catalog = http.get(`${BASE_URL}/api/v1/reports`);
  check(catalog, {
    "catalog 200": (r) => r.status === 200,
    "catalog has reports": (r) => {
      try { return JSON.parse(r.body).length > 0; } catch { return false; }
    },
  });

  sleep(1);
}
