# Privacy - Amendment 13 checklist for websites

Source: Privacy Protection Authority, professional guide to Amendment 13 (in force 14.8.2025).
Section numbers refer to the Privacy Protection Law, 1981, as amended.

## Contents
1. Key definitions that change what counts
2. Section 11 notice (the main website risk)
3. Sensitive data
4. Third parties, trackers, cookies
5. Rights: access, correction, deletion
6. Security regulations (2017) - what lands in code
7. Marketing consent (Communications Law 30A - related, not Amendment 13)
8. Database registration / notification / DPO - owner actions
9. Fine table (for severity and for explaining risk)

---

## 1. Key definitions

- **Personal information:** any data about an identified person, or a person identifiable with reasonable effort. This explicitly includes an **online identifier**, so cookie IDs, device IDs, IP addresses and analytics client IDs count.
- **Database:** any collection of personal information processed by digital means.
  - Exception: name, address and contact details only, for up to 100,000 people, and only if the owner holds no other data on them.
  - A site's user table, CRM or newsletter list is almost always a database.
- **Processing:** any operation on the data: collection, storage, copying, viewing, disclosure, transfer.
- **Controller (בעל שליטה):** the organization that sets the purpose.
- **Holder (מחזיק):** any external party that processes for the controller. Hosting, SaaS, email providers and CRMs are holders.

## 2. Section 11 notice - check every form

Every request for personal data that goes into a database must tell the person five things:

1. Whether there is a legal duty to give the data, or it is voluntary, and **what happens if they refuse**.
2. The **purpose** of collection.
3. **Who** the data will be given to, and for what purpose.
4. The **right to access** the data (section 13).
5. The **right to request correction** (section 14).

Items 1, 4 and 5 were added by Amendment 13. Old privacy notices usually lack them.

**Checks:**
- [ ] Each form that collects personal data (contact, signup, newsletter, checkout, job application, upload, chat widget) shows the notice, or a clearly labeled link to it, **at the point of collection**, before submit. A footer link alone is weak evidence.
- [ ] The notice covers all five items above.
- [ ] Required fields are marked, and optional fields are really optional. This supports item 1.
- [ ] The privacy policy page exists, is linked from every page, and matches what the site really does: the same third parties and the same purposes.
- [ ] Each purpose is concrete. "To improve our services" alone is not a purpose.
- [ ] Data minimization: no field is collected without a stated use. This is security reg. 2(c), excess data review. Example: no ID number on a contact form.

**Fine if missing:**
- Notice to a specific person: 50 ₪ per person, or 100 ₪ if sensitive. Minimum 30,000 ₪.
- Notice to an open group, e.g. a link on a website: 2 ₪ per person in the database, or 4 ₪ if sensitive. Minimum 20,000 / 40,000 ₪.
- Civil compensation: up to 10,000 ₪ without proof of damage.

## 3. Sensitive data ("מידע בעל רגישות מיוחדת")

Sensitive data includes:
- Intimate family life, sexual orientation.
- Health and medical data, genetic data.
- Biometric identifiers used for identification.
- Origin.
- Criminal record.
- Political, religious or world views.
- Personality assessments.
- **Salary and financial activity**.
- Location data that reveals any of the above.
- Data under a legal duty of secrecy.

**Checks:**
- [ ] Flag every field or flow that collects sensitive data. Examples: a health questionnaire, a salary field in a loan form, ID or face upload, precise geolocation.
- [ ] Sensitive data is sent only over HTTPS and is not put in URLs, query strings, analytics events or client-side logs.
- [ ] Sensitive data is not sent to marketing pixels. This includes form field values captured by session-replay tools such as Hotjar or Clarity, unless the fields are masked.
- [ ] A database with sensitive data on more than 100,000 people must notify the Authority within 30 days. This is an owner action.

## 4. Third parties, trackers, cookies

- Israeli law has **no explicit cookie-banner rule** like the EU's ePrivacy rules. But tracking IDs are personal information, so they must be disclosed: purpose, recipients and rights.
- If the site targets EU/EEA users, GDPR consent rules apply as well. In that case, require prior opt-in before non-essential cookies.
- Data that arrived from the EEA also falls under the Israeli EEA-transfer regulations of 2023. These add duties around deletion, accuracy and notice.

**Checks:**
- [ ] List every third-party script, pixel and SDK: analytics, ad pixels, session replay, chat, maps, embedded video, fonts CDN, CRM forms. The scanner finds the common ones.
- [ ] Each one is named in the privacy policy, with its purpose.
- [ ] Session-replay or heatmap tools mask input fields.
- [ ] No personal data in GET parameters sent to third parties. Examples: `?email=` in a redirect, or form values in a gtag event.
- [ ] If a consent mechanism exists, trackers really wait for it. Check the network tab, not only the banner.
- [ ] Processing without the controller's authorization is a crime (3 years). Fines are 4 ₪ per person, or 8 ₪ if sensitive, with a minimum of 200,000 ₪. So a vendor script that harvests data beyond what was agreed is a real exposure. Note it.

## 5. Rights: access, correction, deletion

- **Access (section 13):** a person may ask to see their data.
- **Correction or deletion (section 14):** a person may ask to correct or delete their data. If the request is refused, they must be told.
- **Direct mailing (section 17ו):** a person may ask to be removed from a mailing database.

**Checks:**
- [ ] The privacy page gives a working channel for these requests: an email or a form, not only a phone line.
- [ ] Each marketing message has an unsubscribe, and unsubscribe really removes the person from the list.
- [ ] If the site has accounts: there is a way to export or show the user's data, and to delete the account, or at least a documented manual process.

**Fine:** 15,000 ₪ per breach (refused access, refused deletion from mailing).

## 6. Security regulations (Privacy Protection (Data Security) Regulations, 2017)

Most items are organizational. The ones that land in web code:

- [ ] HTTPS everywhere. No `http://` form actions, APIs or asset URLs. Use HSTS if possible. *(reg. 14, secure network connection)*
- [ ] Authentication and authorization: least privilege, admin areas protected, no shared admin accounts. *(regs. 8-9, access permissions)*
- [ ] Access logging for systems that hold personal data, kept as required by the security level. *(reg. 10)*
- [ ] Dependencies and frameworks are patched. *(reg. 13(c), system updates)*
- [ ] Separation: no production personal data in dev, test or staging. No personal data in git, fixtures or logs. *(reg. 13(b))*
- [ ] Secrets are not in client bundles, and no API keys with write access ship to the browser.
- [ ] Vendors (hosting, CRM, email) are covered by an agreement that includes security duties. *(reg. 15 - owner action)*
- [ ] A database definition document and a security procedure exist. *(regs. 2, 4 - owner action. The fines are 40,000 ₪ medium / 160,000 ₪ high.)*

## 7. Marketing consent - Communications Law section 30A (related law)

This is not Amendment 13. It is the Israeli "spam law", and it applies to every newsletter or SMS signup.

- [ ] Advertising by email, SMS, fax or automated call needs the recipient's **prior explicit consent**.
- [ ] Use a separate, **unchecked** opt-in checkbox for marketing. Do not bundle it with "I agree to the terms".
- [ ] Each message identifies itself as advertising and has an easy opt-out.
- [ ] Compensation is up to 1,000 ₪ per message without proof of damage, and class actions are common.

## 8. Owner actions (report them; you cannot do them in code)

- **Database registration:** now only required for public bodies, and for data brokers or direct-mailing databases with 10,000 people or more.
- **Notifying the Authority:** required for sensitive data on more than 100,000 people, within 30 days.
- **DPO:** required for public bodies, data brokers with more than 10,000 people, large-scale systematic monitoring, and large-scale processing of sensitive data. Banks, insurers, hospitals and HMOs are required explicitly. Not appointing one costs 2-4 ₪ per person. The temporary non-enforcement policy ended 31.10.2025.
- **Information security officer:** required for owners of 5 or more databases that must be registered or notified, for public bodies, and for banks, insurers and credit-rating companies.
- **Retention policy** and periodic excess-data review.

## 9. Fine table (Amendment 13)

| Breach | Administrative fine |
|---|---|
| No registration / notification of database | 150,000 ₪ (x2 above 1M people) |
| No s.11 notice, specific person | 50 ₪/person (100 ₪ sensitive), min 30,000 ₪ |
| No s.11 notice, open group (website) | 2 ₪/person in DB (4 ₪ sensitive), min 20,000 / 40,000 ₪ |
| Unlawful processing / no authorization | 4 ₪/person (8 ₪ sensitive), min 200,000 ₪ |
| Access / deletion rights refused | 15,000 ₪ |
| No DPO / no security officer | 2 ₪/person (4 ₪ sensitive) |
| Security regulations | 20,000-320,000 ₪ by tier (x2 above 1M); 1,000-4,000 ₪ basic level / individual |

- **Reductions:** up to 70% in total.
- **Caps:** micro and small businesses (annual turnover up to 10M ₪) have special caps. No fine may exceed 5% of annual turnover.
- **Civil:** compensation up to 10,000 ₪ without proof of damage. The limitation period is now 7 years.
- **Crimes** (3 years' prison): processing without authorization, and misleading a person when collecting data.
