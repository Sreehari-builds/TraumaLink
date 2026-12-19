# Prototype evaluation

**Date:** 19 December 2026  
**Environment:** Local Python server, SQLite, Chromium automated with Playwright, three browser tabs in one browser context, synthetic records. Every run starts by resetting the synthetic workspace. No real hospital or emergency service is contacted.

## Functional checks

| Check | Result |
|---|---:|
| Create an incident using the public report form | 3/3 |
| Register a fictional patient and save an injury region and description | 3/3 |
| Requests appear in hospital portals | 3/3 |
| Hospital decline and acceptance appear in ambulance portal | 3/3 |
| Confirm one hospital and cancel the unselected pending request | 3/3 |
| Declining hospital UI does not display patient name or offer handover | 3/3 |
| Progress through transport, arrival and handover | 3/3 |
| Completed state and injury information persist after reload | 3/3 |
| Add and remove a demo hospital | 3/3 |
| Stale API write returns HTTP 409 | 3/3 |
| Reset clears cases | 3/3 |
| No uncaught JavaScript page errors during tested workflow | 3/3 |

All three end-to-end runs passed. These tests demonstrate simulated software behavior, not clinical effectiveness or secure access control.

## Local UI latency

Elapsed wall-clock time from clicking Send hospital requests until Accept is visible on a separate hospital tab, and from clicking Accept until Confirm destination appears in the ambulance tab.

| Run | Request visible (ms) | Acceptance visible (ms) |
|---:|---:|---:|
| 1 | 1328 | 864 |
| 2 | 1336 | 849 |
| 3 | 1362 | 850 |
| Median | **1336** | **850** |

Raw results: [test-results.json](test-results.json).

These delays include local HTTP polling, browser action scheduling and Playwright visibility checks. They exclude human decision time, actual transport, network latency in field conditions, and hospital preparation. The sample is small and cannot establish performance under load. No claim of time saved compared with a real ambulance workflow is made.

## Reproduce

From the repository root, install the test-only dependency in an isolated Python environment:

```bash
python -m pip install playwright
python -m playwright install chromium
python test_demo.py --runs 3 --screenshots test-output
```

Stop any server listening on port 8765 first. The test harness starts a temporary server and will not modify the normal demo database. An alternate Chromium executable can be supplied via the CHROMIUM_PATH environment variable.

## Screenshots

- [Public report](screenshots/02-report.png)
- [Patient assessment](screenshots/03-assessment.png)
- [Incoming hospital request](screenshots/04-hospital-request.png)
- [Ambulance case with hospital coordination](screenshots/05-hospital-response.png)
- [Admin after completed handover](screenshots/06-completed.png)

## Next evaluation

With appropriate institutional approval and synthetic test cases, compare an existing coordination workflow with TraumaLink. Measure assessment-to-acknowledgement time, handover-field completeness and destination confirmation rates. Assess reliability, accessibility, data protection and workflow fit before real-world use.
