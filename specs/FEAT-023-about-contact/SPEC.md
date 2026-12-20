# SPEC.md — FEAT-023: About & Contact Pages

## Status
Approved

## User Story
As a visitor, I want to read who runs the library and how to reach the team, so
that I can trust the service and get help before or after signing up.

## Acceptance Criteria
1. AC-1: `/about` renders one `h1` «درباره ما», an intro paragraph, the
   «ما کی هستیم؟» story, the «ارزش‌های ما» card grid and a
   «کتابخانه دیجیتال در یک نگاه» statistics strip.
2. AC-2: `/about` offers a link to `/contact` and to the catalog (`/search`).
3. AC-3: `/contact` renders one `h1` «ارتباط با ما», a form labelled
   «فرم ارتباط با ما» with name, email, subject and message fields, plus the
   support channels (email, phone, address, working hours).
4. AC-4: Submitting the empty form shows the Persian required-message for every
   empty field and does not show the success notice.
5. AC-5: A message shorter than ten characters is rejected with
   «متن پیام باید حداقل ۱۰ نویسه باشد.».
6. AC-6: A valid submission shows «پیام شما ثبت شد. به‌زودی پاسخ می‌دهیم.»
   with `role="status"`, clears the form and sends nothing over the network.
7. AC-7: Both pages keep the shared header/footer (and therefore the theme
   toggle) and are readable in light and dark themes.
8. AC-8: Both pages are responsive: cards collapse to a single column on
   narrow viewports.

## Out of Scope
- Sending real email or storing tickets (needs a backend service; not in v1).
- FAQ search, live chat, map embeds.
- CMS-driven copy; the copy lives in the view for now.

## Non-Functional Requirements
- Persian copy and digits, RTL layout.
- Every form control has a visible label and an accessible error message.
- No production dependency added.

## Open Questions
- None. The owner supplied the launch channels: zahraahmadifard30@gmail.com,
  ۳۲۴۹۰۰۰۰, قاین — دانشگاه بزرگمهر قاینات.
