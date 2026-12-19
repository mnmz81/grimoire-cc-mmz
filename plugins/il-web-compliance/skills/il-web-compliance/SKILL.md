---
name: il-web-compliance
description: Compliance check for websites and web apps that serve users in Israel, against two laws - Privacy Protection Law Amendment 13 (in force 14.8.2025) and the web accessibility rules (Service Accessibility Regulations 2013, reg. 35, IS 5568 / WCAG AA). Scans the code, writes COMPLIANCE.md with findings by severity, then proposes and applies fixes. Use it whenever a website, landing page, web app, form, signup/contact page, cookie or analytics setup is being built, changed, reviewed, committed, opened as a PR or deployed - even if the user does not mention privacy, accessibility, נגישות, פרטיות, תיקון 13 or ת"י 5568. Also use it for /il-web-compliance, "בדיקת תאימות", "בדוק נגישות", "בדוק פרטיות".
---

# Israeli web compliance check (Amendment 13 + accessibility)

Sites that serve the public in Israel face two separate, real enforcement regimes:

- **Privacy (Amendment 13):** fines per person in the database. A single web form with no proper notice, on a database of 500,000 people with sensitive data, is a 2,000,000 ₪ fine.
- **Accessibility (reg. 35):** up to 50,000 ₪ compensation without proof of damage, and class actions are common.

Most of the failures are cheap to fix in code and easy to miss. This skill finds them before launch.

This is an engineering check, not legal advice. Say so once in the report.

## Workflow

### 1. Scope

- Find the site root and its stack (static HTML, Angular, React/Next, Vue, Svelte, Astro).
- Find out what the site does:
  - What personal data it collects (forms, signup, checkout, uploads).
  - Whether it has **sensitive data** (health, finance/salary, biometrics, location, religion, politics, criminal record, sexual orientation). Sensitive data doubles the fines.
  - Which third parties receive data (analytics, pixels, CRM, email tools).
- If it is unclear whether the site serves the public in Israel, ask. Both laws apply only to that.

### 2. Automated scan

Run the bundled scanner. Python 3 stdlib only:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/il-web-compliance/scripts/scan.py <site-root> --json > /tmp/ilwc-scan.json
python3 ${CLAUDE_PLUGIN_ROOT}/skills/il-web-compliance/scripts/scan.py <site-root>
```

- It reports `file:line` hits for both domains.
- It is heuristic: regex over source files. Treat each hit as a lead, and open the file to confirm before you report it.
- Drop false positives, and say how many you dropped.
- If the site runs locally, also check the rendered page in the browser where it helps, for example a form built at runtime.

### 3. Manual review

Static scanning cannot see everything. Read the checklists:

- `references/privacy-amendment13.md` - Section 11 notice, consent, sensitive data, third parties, rights requests, security regulations, marketing consent.
- `references/accessibility-is5568.md` - WCAG 2.1 AA items, the accessibility statement, PDFs and video, exemptions.

Walk each form and each user flow against them. Read only the parts that matter for this site. A static brochure site with no forms does not need the rights-request section.

### 4. Report: write `COMPLIANCE.md` in the project root

Write it in the language of the conversation. Use this structure:

```markdown
# בדיקת תאימות: <site name>  (or "Compliance check" in English)
Date · Scope (pages/flows checked) · Scanner version · "Not legal advice"

## Summary
Counts per severity, per domain. One line on the biggest exposure.

## Privacy - Amendment 13
| # | Severity | Finding | Where (file:line) | Law / source | Fix |

## Accessibility - IS 5568 / WCAG 2.1 AA
| # | Severity | Finding | Where | Criterion | Fix |

## Not checked
What a static check cannot settle (e.g. real contrast in the rendered UI, screen-reader pass, server-side retention, DB security level).

## Owner actions (not code)
Things only the site owner can do: appoint an accessibility coordinator, decide retention periods, notify the Privacy Authority, sign DPAs with vendors.
```

Severities:

- **Critical:** collects personal data with no Section 11 notice; sensitive data over plain HTTP; no accessibility statement on a covered site.
- **High:** a missing WCAG A/AA item that blocks a task (an unlabeled form field, keyboard trap, image link with no alt); a pre-checked marketing consent; a tracking pixel before any notice.
- **Medium:** partial notices; missing `lang`/`dir`; an overlay widget used as the only fix; zoom disabled.
- **Low:** hygiene items.

If a COMPLIANCE.md already exists, update it. Keep resolved items in a short "Resolved" list with the date. Do not delete them silently, because they are the audit trail.

### 5. Fixes

- List the fixes you can make in code, and ask once which to apply. Default to all Critical and High.
- Then make them in the project's own idiom: its components, i18n and CSS tokens.
- Templates live in `assets/`:
  - `privacy-notice-he.md` - the Section 11 notice next to forms, plus a privacy policy page skeleton.
  - `accessibility-statement-he.md` - the accessibility statement page.
- Fill the placeholders from what you learned in step 1. Leave `{{...}}` markers for facts only the owner knows (coordinator name, phone, retention period), and list them under "Owner actions".
- Do not fix by adding an accessibility overlay widget. Overlays do not repair the markup, and Israeli class actions regularly target sites that rely on them.
- After fixing, re-run the scanner and update the report with what is now resolved.

## Gating rule

When this skill runs because of a commit, PR or deploy of a site, finish with a clear verdict line: `Verdict: PASS`, `PASS with warnings`, or `FAIL (n Critical)`.

On FAIL, say plainly that the site should not ship until the Critical items are fixed or the owner accepts the risk in writing. Then let the user decide. Do not block silently, and do not skip the check silently either.

## Sources (checked 2026-10)

- Privacy Protection Authority, professional guide to Amendment 13: https://www.gov.il/he/pages/guide_tikon13_professional
- Kol Zchut, web accessibility duty and exemptions: https://www.kolzchut.org.il/he/הנגשת_אתרי_אינטרנט_ואפליקציות_לאנשים_עם_מוגבלות
- IS 5568 (SII): https://www.sii.org.il/lobby/standardization/standard-page?id=6751

If the user asks whether something is still current, re-check these sources. Amounts and thresholds change.
