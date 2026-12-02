# Network Career Agent — Public Network Job Discovery Project

A **local-only, approval-first** job discovery and application tracking tool. Built for Network Engineer, NOC Engineer, Network Support, and related support roles.

## What is published here

- [app.py](app.py): a **runnable self-contained Python 3** local web dashboard with SQLite tracker, 75% heuristic matching, human approval, and read-only discovery from seven configured public ATS boards.
- [career_sources.json](career_sources.json): **72 curated career URLs** organized into networking companies, technology employers, job portals, career resources, and ATS-monitored boards.
- [profile.example.json](profile.example.json): generic sample profile, **not** the maintainer's personal data.
- [SECURITY.md](SECURITY.md): privacy and use restrictions.

This is a **compact public edition**. The separate v0.4 downloadable source archive contains the larger dashboard and Firefox extension. The complete original v0.3/v0.4 private application and personal data are **not** published here.

## Quick start (Linux / Firefox)

Requires Python 3; no third-party Python dependencies.

```bash
# From this folder in a clone of the repository:
python3 app.py
```

Then open **http://127.0.0.1:8765** in Firefox. On the **Career sources** tab, search by employer. The **Find jobs now** action checks *only* the seven configured public ATS feeds; career-link entries are **not** automatically scraped.

Jobs with an estimated match score of at least **75/100** are stored in `data/jobs.sqlite3`, which is created locally. The application records approval but **never uploads a resume or submits any application**.

### Configured read-only ATS boards

NETGEAR, Vultr, Skylo Technologies, G2, Netspend, Cloudflare and GitLab. Individual boards may become unavailable or change their publishing format; live fetch success and job availability have not been independently verified.

### Career directory categories

Networking companies (including NTT DATA, Microland, Kyndryl, Tata Communications, Jio, Cisco, Arista, HPE/Juniper); large technology employers (IBM, TCS, Infosys, Wipro, Accenture, HCLTech); job portals (Naukri, LinkedIn, Foundit, Instahyre, Glassdoor, Hirist); and job-search references.

## Safety and scope

- **No passwords, login automation, CAPTCHA bypass, website scraping, or autonomous application submission**.
- The directory is a collection of user-provided links, **not** confirmation that every site has jobs today.
- Existing tracked application data stays on the local machine.
- Do not commit real resumes, full names/phone numbers, credentials, `data/jobs.sqlite3`, or profile exports.
- The suggested 60% Network/NOC, 25% Network/Infrastructure Support, 15% IT Support mix is a **career priority**, not an enforced job application quota.
- Fit scoring is heuristic and requires human verification.

Maintained as part of the [Network Engineering project portfolio](https://github.com/kamleshsande85/Network-Practical-Portfolio-Builder).
