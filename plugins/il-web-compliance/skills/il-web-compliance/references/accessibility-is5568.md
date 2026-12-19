# Accessibility - IS 5568 / WCAG checklist for websites

**Legal basis:**
- Equal Rights for Persons with Disabilities Law, 1998.
- Service Accessibility Regulations, 2013, reg. 35 (amended 26.10.2017).
- Technical standard: IS 5568 part 1, which adopts WCAG at **level AA**.
  - The legal baseline is WCAG 2.0 AA.
  - The 2023 SII edition reportedly moves toward 2.1, but this is unconfirmed.
  - **Target WCAG 2.1 AA.** It covers both.

## Contents
1. Does the duty apply? (exemptions)
2. Accessibility statement (most-sued item)
3. WCAG 2.1 AA checks by area
4. Documents and video
5. Things not to do
6. Exposure

---

## 1. Does the duty apply?

The duty applies to a site or app that serves the public in Israel, or gives information about such a service. Any operator is covered: a business, a public body or a non-profit. The **operator** is responsible, not the developer.

**Exemptions:**

| Case | Exemption |
|---|---|
| עוסק פטור (exempt dealer) | Full exemption |
| Average annual turnover under 120,000 ₪ | 3 years, renewable while under the limit |
| Turnover 120,000-1,000,000 ₪ | 3 years, **only for sites live before 26.10.2017**. Contact details must be published accessibly. |
| Turnover over 1,000,000 ₪ | No automatic exemption. Must apply to the Commission. |
| Technically impossible | 3+3 years via the service's accessibility officer and an expert opinion. Must offer an alternative and disclose it in the statement. |
| Login-only site with at most 500 registered users | Automatic exemption |

- Public authorities never get the turnover exemptions.
- **A new site built after 26.10.2017 must be accessible, unless the owner is an exempt dealer or has turnover under 120,000 ₪.**
- If the owner claims an exemption, record it in the report as an owner claim. Do not verify turnover yourself.

## 2. Accessibility statement (הצהרת נגישות)

This is required on every covered site. A missing or empty statement is one of the most common grounds for class actions.

**Checks:**
- [ ] A statement page exists and is linked from every page. Usually it goes in the footer, and on many sites it is also the first focusable link.
- [ ] It names the standard and level: IS 5568 / WCAG 2.1 AA.
- [ ] It describes the accommodations made, and how to use the site with assistive technology.
- [ ] It lists **what is not accessible**, with alternative ways to get the service.
- [ ] It names an accessibility coordinator, with phone and email.
- [ ] It has a last-updated date.
- [ ] Any technical exemption is disclosed, with the alternative offered.

Use `assets/accessibility-statement-he.md`.

## 3. WCAG 2.1 AA checks

### Document and language
- [ ] `<html lang="he" dir="rtl">`, or the correct values for the site. Mixed-language blocks get their own `lang`. *(3.1.1, 3.1.2)*
- [ ] Each page has a unique, descriptive `<title>`. *(2.4.2)*
- [ ] Landmarks: `header`, `nav`, `main`, `footer`. There is a skip link to `main`. *(2.4.1, 1.3.1)*
- [ ] Heading levels are logical, with one `h1` per page. *(1.3.1, 2.4.6)*

### Images and non-text content
- [ ] Every `<img>` has `alt`. Decorative images use `alt=""`. Informative images get a real description. Icon-only links and buttons get an accessible name. *(1.1.1, 4.1.2)*
- [ ] SVG icons that carry meaning have `role="img"` and a `<title>` or `aria-label`. Decorative ones have `aria-hidden="true"`.
- [ ] No text inside images, except logos. *(1.4.5)*

### Forms
- [ ] Every input has a programmatic label: `<label for>`, a wrapping label, `aria-label` or `aria-labelledby`. A placeholder alone is not a label. *(1.3.1, 3.3.2, 4.1.2)*
- [ ] Required fields are indicated in text or with `aria-required`, not by color only. *(3.3.2, 1.4.1)*
- [ ] Errors are announced: identified in text, linked to the field with `aria-describedby`, and the focus or a live region moves to them. *(3.3.1, 3.3.3, 4.1.3)*
- [ ] `autocomplete` is set on personal fields: name, email, tel, address. *(1.3.5)*
- [ ] There is no CAPTCHA without an accessible alternative.

### Keyboard and focus
- [ ] Everything works with the keyboard alone, with no keyboard trap. *(2.1.1, 2.1.2)*
- [ ] There is a visible focus indicator. No `outline: none` without a `:focus-visible` replacement. *(2.4.7)*
- [ ] Focus order is logical. No positive `tabindex`. *(2.4.3)*
- [ ] No clickable `div`s or `span`s. Use `button` or `a`, or add a role, `tabindex="0"` and key handlers. *(2.1.1, 4.1.2)*
- [ ] Modals trap focus while open, close on Esc, and return focus to the element that opened them.

### Visual
- [ ] Text contrast is at least 4.5:1, and 3:1 for large text and for UI components and focus rings. *(1.4.3, 1.4.11)*
- [ ] Color is not the only way information is shown. *(1.4.1)*
- [ ] Text resizes to 200% and reflows at 320px width with no horizontal scroll. *(1.4.4, 1.4.10)*
- [ ] **Zoom is not disabled.** No `user-scalable=no` and no `maximum-scale=1` in the viewport meta. *(1.4.4)*
- [ ] Text spacing can be increased without loss of content. *(1.4.12)*

### Motion and time
- [ ] No autoplaying audio. Autoplay media longer than 5 seconds has pause, stop or hide controls. *(1.4.2, 2.2.2)*
- [ ] Carousels and animations can be paused. Respect `prefers-reduced-motion`. *(2.2.2, 2.3.3 as good practice)*
- [ ] Nothing flashes more than 3 times per second. *(2.3.1)*
- [ ] Time limits can be extended. *(2.2.1)*

### Links and navigation
- [ ] Link text makes sense: no bare "click here" or "לחץ כאן" without context. *(2.4.4)*
- [ ] Links that open a new window say so.
- [ ] Navigation is consistent across pages. *(3.2.3, 3.2.4)*

## 4. Documents and video

- **PDFs:** PDFs created after 25.10.2017 must be accessible (IS 5568 part 2). Online service forms, and the instructions for filling them, must be accessible whatever their date. Check for tagged PDFs; a PDF of scanned images fails.
- **Video:** the duty applies only to public authorities and to bodies with average turnover above 5M ₪, for content made after 25.10.2017.
  - Pre-recorded video needs captions.
  - Live streams and audio description are not required.
  - For lectures, a transcript is enough.
- **Third-party embeds** not produced for the owner, such as someone else's YouTube video, carry no duty.
- **Apps:** an app is exempt if there is an accessible mobile site with the same service, linked from the app.

## 5. Things not to do

- **An overlay or toolbar widget as the fix.** Examples: accessiBe, UserWay, EqualWeb, Enable, Nagich and similar. These widgets do not repair the markup. Many Israeli sites that rely on one alone are still sued.
  - A widget may stay as an extra.
  - It never counts toward the checklist. Report it as Medium if it is the only measure.
- `aria-*` sprinkled without semantics. Native elements beat ARIA.
- Hiding focus outlines for aesthetics.

## 6. Exposure

- After notice of a violation, the operator has **60 days** to fix it.
- **Civil:** up to **50,000 ₪** without proof of damage. Class actions are common.
- **Criminal:** about 150,000 ₪.
- **Administrative order:** breaking it costs 7,500 ₪ per day, doubled for a corporation.
