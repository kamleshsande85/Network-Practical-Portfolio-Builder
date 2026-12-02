# Network Career Agent — Public Source Directory

A **local-first, approval-gated** job search and application tracking project focused on Network Engineering, NOC and Network Support roles.

## Company career source directory

This directory contains **72 employer, job-portal and career-resource links**, based on a user-supplied collection.

- **7 public ATS boards** are configured for automated read-only discovery in the local app (Ashby/Greenhouse).
- **65 other entries** are links for manual review. They are **not** automatically scraped.
- Matching threshold: **75%**; role priorities: Network/NOC 60%, network/infrastructure support 25%, general IT support 15%.
- Human approval is required before application preparation. **No auto-submission.**

## Getting started

1. Download the full privacy-sanitized source release and extract it to a private local directory.
2. Run `./start.sh`; open `http://127.0.0.1:8765` in Firefox.
3. In the dashboard, open **Career sources** to browse the companies in `config/career_sources.json`.
4. Select **Find jobs automatically** to scan only the supported public ATS boards.
5. Review shortlisted jobs, approve suitable roles, and use the optional Firefox extension to populate supported form fields.

## Repo contents and current publication scope

- `career_sources.json`: full public company/portal URL catalog.
- `SECURITY.md`: safe publication checklist.
- `profile.example.json`: generic example profile.
- The **full executable application source release is distributed separately as a ZIP**. This directory is the public catalog and documentation, not a claim that every source is automatically scanned.

## Privacy

Never commit any real `data/profile.json`, resumes, `data/jobs.sqlite3`, exported application JSON, cookies, authentication tokens or contact lists. Real personal data is not included in this public directory.

## Source reliability

User-supplied links are not individually verified as current job postings. Company URLs can change. Do not automate restricted job portals, login flows, CAPTCHA challenges, or job submissions.

Maintainer: [Network Engineering portfolio](https://github.com/kamleshsande85).
