# Test and coverage evidence, 23/12/2026

| Part | Test files | Tests | Passed | Failed | Skipped | Line coverage | Coverage report | Test log |
|---|---|---|---|---|---|---|---|---|
| pte-api | 813 | 6,496 | 6,390 | 0 | 106 | 78.0% | pte-api/index.html | test-logs/pte-api.log |
| tenant-web | 161 | 1,297 | 1,297 | 0 | 0 | 41.9% | tenant-web/index.html | test-logs/tenant-web.log |
| vendor-web | 186 | 1,350 | 1,350 | 0 | 0 | 45.9% | vendor-web/index.html | test-logs/vendor-web.log |
| packages/ui | 41 | 456 | 456 | 0 | 0 | 50.1% | ui/index.html | test-logs/packages-ui.log |
| packages/api-client | 58 | 1,040 | 1,040 | 0 | 0 | 74.0% | api-client/index.html | test-logs/packages-api-client.log |
| pte-practice | 132 | 945 | 945 | 0 | 0 | 51.8% | pte-practice/index.html | test-logs/pte-practice.log |
| pte-app | 136 | 913 | 913 | 0 | 0 | 80.1% | pte-app/index.html | test-logs/pte-app.log |
| Total | 1,527 | 12,497 | 12,391 | 0 | 106 | | | |

Logic files of the web apps (.ts; screens, configuration, constants, message and type files left out):
pte-practice 71.1% (3,700/5,203), tenant-web 82.4% (6,291/7,631), vendor-web 73.2% (7,657/10,462).

Notes
- Tools: JaCoCo 0.8.13 (pte-api), flutter test --coverage (pte-app), Vitest 3.2.7 with @vitest/coverage-v8 3.2.7 (web).
- The vendor-web coverage was measured before the small fix in RevenuePanel.tsx; its test log was taken after the fix, without coverage.
- The replay speed test of vendor-web (perf.test.ts) fails when coverage instrumentation is on, and passes without it.

The reports and logs named above are inside coverage-evidence.zip; extract it next to this file to open them.
