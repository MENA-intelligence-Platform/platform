/**
 * k6 load test — 100 concurrent VUs on the report download endpoint.
 * Must hold p(95) < 2000ms, error rate < 1%.
 *
 * Run:
 *   k6 run infra/load-tests/load.js \
 *     -e BASE_URL=https://api.maghrebinsights.co \
 *     -e AUTH_TOKEN=<valid_jwt>
 *
 * Requirements to pass:
 *   - p(95) response time < 2000ms on /api/v1/reports (catalog)
 *   - p(95) response time < 5000ms on /api/v1/reports/:id/preview (PDF proxy)
 *   - error rate < 1% across all endpoints
 */
import http from "k6/http";
import { check, group, sleep } from "k6";
import { Rate, Trend } from "k6/metrics";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";
const AUTH_TOKEN = __ENV.AUTH_TOKEN || "";

const errorRate = new Rate("errors");
const catalogDuration = new Trend("catalog_duration", true);
const previewDuration = new Trend("preview_duration", true);

export const options = {
  scenarios: {
    catalog_browse: {
      executor: "ramping-vus",
      startVUs: 0,
      stages: [
        { duration: "30s", target: 50 },
        { duration: "1m",  target: 100 },
        { duration: "30s", target: 0 },
      ],
    },
  },
  thresholds: {
    errors: ["rate<0.01"],
    catalog_duration: ["p(95)<2000"],
    preview_duration: ["p(95)<5000"],
    http_req_failed: ["rate<0.01"],
  },
};

const REPORT_SLUGS = [
  "tunisia-consumer-spending-2022",
  "tunisia-labor-market-2023",
  "tunisia-digital-financial-inclusion-2023",
  "morocco-consumer-spending-2022",
  "egypt-labor-market-2023",
  "jordan-financial-inclusion-2022",
];

export default function () {
  const headers = AUTH_TOKEN ? { Authorization: `Bearer ${AUTH_TOKEN}` } : {};

  group("catalog", () => {
    const res = http.get(`${BASE_URL}/api/v1/reports`, { headers });
    catalogDuration.add(res.timings.duration);
    const ok = check(res, {
      "catalog 200": (r) => r.status === 200,
      "catalog not empty": (r) => {
        try { return JSON.parse(r.body).length > 0; } catch { return false; }
      },
    });
    errorRate.add(!ok);
  });

  sleep(0.5);

  group("report_detail", () => {
    const slug = REPORT_SLUGS[Math.floor(Math.random() * REPORT_SLUGS.length)];
    const res = http.get(`${BASE_URL}/api/v1/reports/${slug}`, { headers });
    const ok = check(res, { "report detail 200": (r) => r.status === 200 });
    errorRate.add(!ok);
  });

  sleep(0.5);

  group("preview", () => {
    const slug = REPORT_SLUGS[0]; // Tunisia is always available
    const res = http.get(`${BASE_URL}/api/v1/reports/${slug}/preview`, { headers });
    previewDuration.add(res.timings.duration);
    const ok = check(res, {
      "preview 200 or 404": (r) => r.status === 200 || r.status === 404,
    });
    errorRate.add(!ok);
  });

  sleep(1);
}

export function handleSummary(data) {
  return {
    "infra/load-tests/results/summary.json": JSON.stringify(data, null, 2),
    stdout: textSummary(data, { indent: " ", enableColors: true }),
  };
}

function textSummary(data, opts = {}) {
  const indent = opts.indent || "";
  const lines = [`\n${indent}Load Test Summary`];
  for (const [key, metric] of Object.entries(data.metrics || {})) {
    if (metric.type === "trend") {
      lines.push(
        `${indent}  ${key}: p95=${metric.values["p(95)"]?.toFixed(0)}ms  avg=${metric.values.avg?.toFixed(0)}ms`
      );
    } else if (metric.type === "rate") {
      lines.push(`${indent}  ${key}: ${(metric.values.rate * 100).toFixed(2)}%`);
    }
  }
  return lines.join("\n") + "\n";
}
