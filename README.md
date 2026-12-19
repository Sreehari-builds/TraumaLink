<p align="center">
  <img src="docs/screenshots/01-home.png" alt="TraumaLink landing page with four portals" width="100%">
</p>

<h1 align="center">TraumaLink</h1>
<p align="center"><strong>Connecting responders. Preparing hospitals. Saving time.</strong></p>
<p align="center">Road Safety Hackathon · Functional software proof of concept · Local browser application</p>

> **Demo notice:** This project uses fictional data and is intended for demonstration only. It does not contact real emergency services, diagnose patients, or provide clinical triage. Do not enter real patient information.

## 1. Theme and problem

**Theme:** Emergency Care that Saves Crash Victims.

Road crash victims may need urgent treatment while responders and receiving hospitals are still exchanging essential information. Fragmented communication about injuries, first aid, and hospital readiness can contribute to avoidable delays, including secondary transfers.

A 2024 survey of 225 people associated with crashes on Indian national highways examined ambulance access and transport delays, including referrals from initial hospitals to more capable facilities ([research paper](https://pubmed.ncbi.nlm.nih.gov/38605810/)). TraumaLink targets the coordination part of this problem.

## 2. Solution overview

TraumaLink connects accident witnesses, ambulance personnel, and registered hospitals through a shared case record. Hospital personnel can review a request and communicate readiness before transport; the ambulance team retains the destination decision.

| Portal | Function |
| --- | --- |
| Public | Report an accident, enter a landmark or coordinates, and track the incident. |
| Ambulance | Register a patient, mark body regions, document observations and first aid, send requests, confirm destination, update transport status. |
| Hospital | Manage demo availability, accept or decline patient requests, see confirmed arrivals and complete handover. |
| Admin | Manage fictional hospital records, inspect cases and reset the demo. |

The contribution is a lightweight, reproducible integration of interactive injury documentation and two-way hospital coordination in a road-crash workflow. Similar systems already exist; no first-of-its-kind claim is made. The project demonstrates the approach locally without proprietary hardware or paid services.

## 3. How it works

```mermaid
flowchart TD
  A[Public reports an incident] --> B[Ambulance creates patient record]
  B --> C[Injury map and assessment]
  C --> D[Requests to registered hospitals]
  D --> E[Hospital accepts or declines]
  E --> F[Ambulance confirms destination]
  F --> G[En route and arrival]
  G --> H[Handover completed]
  I[(SQLite)] <--> J[Python HTTP server]
  J <--> K[Four browser portals]
```

The frontend is HTML, CSS and JavaScript, including an SVG injury map. Python's standard-library HTTP server binds to localhost. SQLite stores a versioned JSON workspace. The `GET /state` and `POST /state` endpoints exchange state; clients poll roughly every second, and the server rejects stale writes with HTTP 409. The application is also usable as a standalone HTML demo with browser-local storage.

| Component | Technology |
| --- | --- |
| UI | HTML5, CSS, JavaScript, SVG |
| Backend | Python standard library, ThreadingHTTPServer |
| Persistence | SQLite |
| Synchronisation | HTTP polling, optimistic version check |
| Optional map | OpenStreetMap embed |
| Browser tests | Playwright (development only) |

## 4. Setup and run

### Recommended: Windows
1. Extract the project into a writable folder.
2. Install Python 3.9 or later if needed.
3. Double-click `Start.bat`, leaving the terminal open. Visit **http://127.0.0.1:8765/** if the browser does not open.
4. Open the same address in a second tab, select Hospital, and follow the walkthrough below.

### macOS / Linux
From the repository folder:
```bash
python3 server.py
```
Use Ctrl+C in the terminal to stop the server. No dependency installation is needed for running the application. The database is created on startup.

### Demo walkthrough
1. Choose Public → Fill sample report → Submit incident.
2. Select Ambulance → Open incident → Register patient. Mark a body region, enter fictional findings, and save.
3. Choose Send hospital requests. In another browser tab, decline at Harbour, then select Cedar and accept.
4. Return to Ambulance and confirm Cedar. Start transport and mark arrival.
5. Complete handover in Hospital and inspect the completed case in Admin.
6. Reset via Admin → Reset demo when finished. This erases all existing demo records.

See [demo scenario](docs/demo-scenario.md) for reproducible sample inputs.

## 5. Data and components

Three fictional healthcare facilities are seeded at startup:

| Hospital | Illustrative travel time | Emergency beds | ICU beds |
| --- | ---: | ---: | ---: |
| Harbour Medical Centre | 8 min | 4 | 0 |
| Cedar Trauma Hospital | 12 min | 7 | 3 |
| Northstar General | 19 min | 5 | 2 |

These values and hospital names are synthetic. All registered hospitals are treated as candidate facilities. Travel times are fixed sample values; the optional map displays supplied incident coordinates, not a calculated route. Medical observations are entered manually. No trained model, external patient dataset, hardware, or live hospital API is required. A demo on an existing laptop requires no additional software purchases; a real deployment would need separate budgeting for hosting, security, integrations, training, and ongoing verification of capacity.

## 6. Results and limitations

See [test results](docs/test-results.md) for the repeatable end-to-end checks and measured local UI update delays.

### Intended impact and evaluation

The target outcome is faster exchange of incident information and readiness confirmation. A future supervised pilot should compare against the existing communication workflow and measure the time from assessment to hospital acknowledgement, completeness of the handover, and frequency of avoidable secondary referrals. Clinical outcomes and reductions in road deaths have not been measured.

### Limitations

- This is a local proof of concept. Portal switching is a demo convenience, not secure role-based authentication.
- Hospital availability, travel times, and patient records are simulated; no real dispatch or external notification occurs.
- One patient per incident record; multiple victims require separate records.
- All data is accessible to the local browser via the shared endpoint. The UI hides selected identity fields prior to destination confirmation, but this is not an access-control guarantee.
- Updates depend on polling, network/browser state, and whether an editing dialog is open. A concurrent write may require retrying.
- Optional online map needs internet access and sends the entered coordinates to OpenStreetMap. GPS needs permission.
- No clinical diagnosis or destination recommendation is generated; real EMS protocols and medical control take precedence.
- Real deployment would require secure authentication, data minimisation, verified hospital data, clinical and operational validation, and reliable fallback communication.

## 7. Demo and pitch links

- Demo video (Google Drive): **Pending recording and upload.**
- Pitch deck (Google Drive): **Pending final export and upload.**

Replace these entries with the evaluator-accessible links before submission.

## 8. Team

- **Sreehari P.** — B.Tech Electronics and Communication Engineering, Amrita Vishwa Vidyapeetham, Bengaluru.
- **Teammate:** Pending confirmation.

Actual roles and team name will be added after confirmation. The prototype was developed with ChatGPT-assisted coding; the team should review and understand the implementation before presenting.

---

**TraumaLink** · Educational proof of concept · Use fictional data only.
