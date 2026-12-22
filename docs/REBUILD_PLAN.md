# SURVEY Platform Rebuild — Stage Plan

> This document is the execution checklist for rebuilding the SURVEY application in this repository. It is deliberately separate from the `PUBLISH` repository. The target is a working Flask survey platform with a polished public survey, secure admin area, response management, filtering, pagination, exports, and automated regression tests—not a documentation-only project.

## Project outcome

Rebuild the previous Flask survey and administration system as a maintainable application. Preserve the practical architecture and requirements learned from the earlier project while correcting the incomplete foundation now in GitHub.

**Primary stack**
- Python 3.12
- Flask
- Flask-SQLAlchemy / SQLAlchemy
- SQLite for local development and initial deployment; keep configuration portable to another SQLAlchemy database URL
- Server-rendered HTML/Jinja templates
- CSS and vanilla JavaScript for survey navigation, validation, dashboard interactions, and responsive UI
- pytest and GitHub Actions for repeatable verification

## Stage status at the time this plan was added

The repository has a partial scaffold, not a completed platform.

| Stage | Scope | Status |
|---|---|---|
| 1. Foundation | Reliable app structure, configuration, database/models, CI and baseline tests | In progress — scaffold exists; CI is failing |
| 2. Survey engine | Complete multi-step public survey, branching, validation, persistence and success flow | Not complete — only a small section-flow stub and basic form exist |
| 3. Admin system | Secure admin login, dashboard, response detail, filters, search and pagination | Not started |
| 4. Professionalization and release readiness | Analytics, exports, responsive polish, notifications, security hardening, documentation and full regression tests | Not started |

Do not mark a stage complete because files exist. Mark it complete only when its acceptance checks pass in GitHub Actions and the resulting code has been reviewed.

---

# Stage 1 — Foundation and reliable application structure

## Objective

Replace the fragile starter scaffold with a predictable Flask application that imports correctly in local development and CI, initializes its database safely, and provides a testable foundation for the survey and admin features.

## Build tasks

### 1.1 Establish the application layout

Use one clear importable application package. Resolve the current collision between the top-level `app.py` module and the `app/` directory; tests, imports, and the startup entry point must all use one consistent structure.

Recommended target layout (adapt only when there is a concrete reason):

```text
SURVEY/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── response.py
│   │   └── admin.py
│   ├── routes/
│   │   ├── public.py
│   │   └── admin.py
│   ├── services/
│   │   ├── survey.py
│   │   ├── response_queries.py
│   │   └── exports.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── survey.html
│   │   ├── success.html
│   │   └── admin/
│   │       ├── login.html
│   │       ├── dashboard.html
│   │       └── response_detail.html
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
├── tests/
│   ├── conftest.py
│   ├── test_public_survey.py
│   ├── test_models.py
│   └── ...
├── instance/
├── requirements.txt
├── pytest.ini
├── run.py
├── .env.example
├── .gitignore
├── README.md
├── docs/
└── .github/workflows/tests.yml
```

Keep the implementation straightforward. Do not introduce unnecessary services, infrastructure, or dependencies.

### 1.2 Configuration and startup

- Create a Flask application factory or an equally consistent app-construction entry point.
- Configure `SECRET_KEY`, database URL, testing mode, and admin bootstrap settings through environment/configuration values.
- Never commit real secrets or production credentials.
- Use an instance-local SQLite database by default; tests must use a temporary/in-memory database.
- Initialize SQLAlchemy once through a shared extension object.
- Make database table creation/migrations explicit and deterministic. Tests must not depend on running the development server first.
- Provide a clear local command to start the app.

### 1.3 Database foundation and models

- Define the complete Response model described in [REBUILD_CONTEXT.md](REBUILD_CONTEXT.md), including personal, participation, new/existing learner, industrial-training and scholarship fields, plus submission timestamp.
- Define an Admin model with a unique username and a securely hashed password.
- Add appropriate nullability, lengths, defaults, and indexes for fields used by filters and sorting.
- Ensure database operations are committed and rolled back safely on errors.
- Keep schema changes manageable; document the chosen migration approach before production use.

### 1.4 CI and baseline tests

- Use GitHub Actions on pushes and pull requests.
- Install dependencies from `requirements.txt` (and a clearly defined development/test dependency set if split).
- Run the suite using a consistent invocation such as `python -m pytest`.
- Add tests for application import/startup, database creation, the survey page, a valid response submission, invalid input, and the success page.
- Fix the current failing import/test setup before declaring Stage 1 complete.

## Stage 1 acceptance checks

- [ ] A clean checkout installs dependencies successfully.
- [ ] The documented startup command launches Flask.
- [ ] The application imports consistently in local Python and GitHub Actions.
- [ ] Test mode uses an isolated database and creates the required schema.
- [ ] Public home route renders successfully.
- [ ] A valid test submission is persisted and redirects to the success page.
- [ ] Invalid submissions do not create records.
- [ ] No hard-coded production secret is required.
- [ ] GitHub Actions is green for the Stage 1 commit/PR.

---

# Stage 2 — Complete public survey engine and UI

## Objective

Rebuild the real questionnaire as a responsive, multi-step survey. This is not a single-page form with a few inputs: it must guide respondents through sections, reveal only relevant questions, validate the active path, and save a complete, structured response.

## Build tasks

### 2.1 Survey sections and branching

Implement the known sections:
1. Personal information
2. Participation history
3. New learner questions
4. Existing learner questions
5. Industrial Training questions
6. Scholarship questions
7. Scholarship completion / incomplete follow-up questions
8. Review/submission and thank-you state

The main decision flow is:

```text
Personal information
        ↓
Participation question
        ↓
New learner OR Existing learner
        ↓
Relevant learner questions
        ↓
Industrial Training OR Scholarship path
        ↓
Scholarship completed OR incomplete follow-up (when applicable)
        ↓
Validation → Save response → Thank-you page
```

Use the respondent's answers to determine the next section. Do not show unrelated sections. The server must validate the same branch rules as the browser; hidden form fields must not be trusted as proof that a respondent completed a section.

### 2.2 Known question/data groups

**Personal information**
- Full name
- Gender
- Email
- Phone number

**Participation**
- Whether the respondent has participated before

**New learner**
- Interest / interested status
- Course of interest
- Registration intent/status

**Existing learner**
- Program

**Industrial Training**
- Industrial Training course
- Industrial Training experience
- Whether the learner wants another course

**Scholarship**
- Scholarship course
- Whether the scholarship/course was completed
- Scholarship experience
- Scholarship rating
- Scholarship reason

**Scholarship incomplete / resumption follow-up**
- `scholarship_resume`, displayed with the label **Interested in Resuming**
- Preferred start date/period (`preferred_start`)
- Learning mode (`learning_mode`)

Preserve these known field names where practical so the model, templates, tests, and response detail page remain consistent. Any newly discovered question wording or allowed-choice list must be confirmed from the original survey source before inventing options.

### 2.3 Respondent experience and frontend behavior

- Multi-step section display; only the active section is shown.
- Visible progress indicator that reflects the current step and total relevant steps.
- Back and Continue controls; Back preserves answers.
- Branch-aware progress/navigation so skipped sections do not block completion.
- Required-field and format validation with clear inline messages.
- Email validation and sensible phone validation without assuming one country's exact phone format.
- Prevent double submission and show a clear submitting state.
- Review/confirmation before final submission if useful to the flow.
- A distinct thank-you/success screen after a successful save.
- Responsive behavior on phones, tablets, and desktops.
- Keyboard-accessible controls, visible focus states, associated labels, and readable contrast.
- Do not depend on JavaScript alone for validation or data integrity.

### 2.4 Backend submission behavior

- Accept the survey through one documented POST endpoint.
- Normalize and validate values server-side.
- Enforce the same conditional requirements as the branching rules.
- Store only fields relevant to the selected path; unused branch fields should be null/empty.
- Save one complete Response record atomically.
- Handle validation/database errors without losing the respondent's entered values unnecessarily.
- Use POST/Redirect/GET for successful submissions.

## Stage 2 acceptance checks

- [ ] Every known section and question group is represented.
- [ ] New learner and existing learner paths render the correct questions.
- [ ] Industrial Training and Scholarship paths render the correct questions.
- [ ] Scholarship completed/incomplete follow-up behaves correctly.
- [ ] Progress indicator updates when branches are skipped or selected.
- [ ] Back/Continue navigation preserves entered data.
- [ ] Client-side and server-side validation agree.
- [ ] Invalid or tampered branch submissions are rejected.
- [ ] Successful submissions create exactly one database record.
- [ ] Success page is shown after save.
- [ ] Tests cover every valid branch and important invalid branch.
- [ ] GitHub Actions is green for the Stage 2 commit/PR.

---

# Stage 3 — Secure admin system and response management

## Objective

Build the private administration area for reviewing, searching, filtering, paging through, and understanding survey responses.

## Build tasks

### 3.1 Authentication and access control

- Admin login and logout.
- Store password hashes only; never store plaintext passwords.
- Protect every admin route with an authenticated-session check.
- Use secure session settings in production and CSRF protection for state-changing forms.
- Provide a safe first-admin bootstrap procedure using environment/configuration or a one-time CLI command.
- Do not expose a public admin registration route.
- Return unauthenticated users to the login page and prevent unauthorized access to response data.

### 3.2 Dashboard layout and summary cards

Create a professional dashboard with:
- Collapsible sidebar with active-page highlighting.
- Main content area with title, summary cards, filter toolbar, response table, pagination, and analytics area.
- Responsive navigation for small screens.
- Clear empty, loading, and error states.
- Consistent spacing, typography, badges, buttons, and table treatment.

### 3.3 Required filters and search behavior

The dashboard toolbar must contain the following independent but combinable controls:

1. **Global Search** — search phone number and email only. Do not include Response ID, course name, or program in global search.
2. **Date Range** — filter by submission date; support a start date, end date, and clear/reset behavior.
3. **Learner Type** — exact options:
   - All Learners
   - Scholarship
   - Industrial Training
   - New Learner
4. **Gender**
5. **Completion Status**

Filter rules:
- Controls remain individually usable; active filters combine with AND semantics.
- Clearing one filter must not clear the others.
- Do not add separate phone/email search boxes beneath the toolbar.
- Do not add a Program filter, Course search, or Response ID search.
- Completion status applies only where the response model actually has a meaningful completion field. In the known requirements, scholarship has completion status; Industrial Training has no completion-status field, and New Learners do not require one. Do not invent an Industrial Training or New Learner completion status.
- The list and summary counts must reflect the active filters consistently.

### 3.4 Response table and pagination

- Show relevant respondent identity and contact details, learner/program category, submitted date, and available status badges.
- Provide a View action to open the response detail/profile page.
- Page-size selector: 10, 25, 50, or 100 records.
- Previous/Next and numbered page navigation.
- Display an accurate range, e.g. “Showing 1–10 of 42 records”.
- Apply filters/search before pagination, and keep the current filters while changing pages.
- Handle zero results and out-of-range pages without errors.

### 3.5 Response detail/profile page

Use a CRM-style profile layout rather than a raw dump:
- Profile header with respondent name, contact information, avatar/initials, response identifier, submission date and time.
- Separate cards/sections for Personal Information, Participation, Industrial Training, and Scholarship.
- Render only the sections relevant to the submitted path.
- Use clear badges for learner/category and scholarship completion where applicable.
- Include every known IT and Scholarship field, including the resume/start-period/learning-mode follow-up fields.
- Back-to-dashboard navigation.
- Print-friendly layout and responsive behavior.
- Do not display empty irrelevant fields as though they were answers.

## Stage 3 acceptance checks

- [ ] Admin can log in and log out.
- [ ] Unauthenticated users cannot access any admin page or response data.
- [ ] Passwords are hashed and session settings are safe.
- [ ] Dashboard summary cards show database-backed counts.
- [ ] Global search matches phone/email only.
- [ ] Each filter works alone and in combination with the others.
- [ ] Completion status is not fabricated for Industrial Training or New Learners.
- [ ] Pagination works at 10/25/50/100 and preserves filters.
- [ ] Response detail shows all applicable fields and no irrelevant blank sections.
- [ ] Print layout is readable.
- [ ] Tests cover authentication, authorization, filters, pagination, and response detail.
- [ ] GitHub Actions is green for the Stage 3 commit/PR.

---

# Stage 4 — Analytics, exports, UI polish, security and release readiness

## Objective

Turn the functional platform into a dependable, professional application that can be demonstrated, deployed, maintained, and potentially packaged as a product.

## Build tasks

### 4.1 Visual quality and interaction polish

- Establish a consistent visual system: professional palette, typography, spacing, cards, borders, shadows, and focus states.
- Apply a restrained glassmorphism-inspired treatment where it improves hierarchy; preserve readability and performance.
- Add subtle card/hover transitions and respect reduced-motion preferences.
- Make the sidebar collapsible and usable on mobile.
- Add dark-mode toggle with persisted preference where practical.
- Replace browser `alert()` calls with accessible toast notifications for saved, deleted, export-completed, and error states.
- Ensure forms, tables, controls, modals, and empty states are consistent and responsive.

### 4.2 Analytics and reporting

- Add Chart.js visualizations using real aggregate queries.
- Include useful counts and breakdowns such as total responses, learner categories, gender distribution, scholarship completion where meaningful, and submissions over time.
- Charts must respect the actual model fields; never manufacture values for paths without a field.
- Keep analytics queries efficient and test them against known datasets.

### 4.3 Export system

- Add an Export dropdown near the response-table heading with **PDF** and **Excel** options; CSV may be included as an additional format.
- Export the full response dataset in the database, not merely the currently filtered or visible page, as previously requested.
- Include clear headers and all relevant response columns; represent branch-specific blank values consistently.
- PDF must be a real, readable office-presentable report—not an empty file—with title, generation date, page numbers, table headings, and appropriate layout.
- Excel must be a valid workbook with usable column widths, header formatting, dates, and a sensible sheet name.
- Test file signatures, non-empty content, row counts, and representative values.

### 4.4 Reliability and security hardening

- Add centralized error handling and user-safe error messages.
- Validate and constrain all incoming form/filter/export values.
- Protect mutations against CSRF and use POST for state-changing operations.
- Avoid exposing secrets, password hashes, stack traces, or private response data to anonymous users.
- Configure secure cookies and HTTPS settings for production.
- Add logging that helps debug failures without logging passwords or unnecessary personal data.
- Document database backups and restore procedure.
- Check dependency versions and avoid unnecessary dependencies.

### 4.5 Documentation and deployment

- Update README with installation, configuration, database setup, admin creation, test, run, and deployment instructions.
- Maintain `.env.example` with variable names and safe placeholders only.
- Document a production WSGI startup command and environment requirements.
- Document database location, backup, and upgrade/migration procedure.
- Include a demo/testing procedure that does not require real respondent data.

## Stage 4 acceptance checks

- [ ] Public survey and admin UI work at mobile, tablet, and desktop widths.
- [ ] Sidebar, dark mode, and toast interactions work.
- [ ] Charts display correct database-derived values.
- [ ] PDF export opens and contains all expected records and report content.
- [ ] Excel export opens as a workbook and contains all expected records.
- [ ] Exports include all database records regardless of dashboard filters/page.
- [ ] Security checks for authentication, authorization, CSRF, input validation, and secret handling pass.
- [ ] Regression suite covers the full public-to-admin workflow.
- [ ] Documentation supports a clean installation and deployment.
- [ ] GitHub Actions is green on the final release candidate.
- [ ] A final manual smoke test is recorded before calling the platform ready.

---

## CI / development loop

Use this repeatable stage workflow:

1. Inspect the current branch, open PRs, recent commits, and latest Actions runs before editing.
2. Implement a coherent stage slice on a stage-specific branch or PR; keep changes reviewable.
3. Push the stage so GitHub Actions starts immediately.
4. While that run is executing, continue implementation work on the next stage (without declaring the earlier stage passed).
5. When the next stage is pushed, inspect the previous stage's actual run, job steps, and logs.
6. If a prior stage failed, fix the cause, push the correction, and rerun CI. Do not merge that stage until it passes.
7. If it passed, review the diff and merge the stage PR into `main`; rebase/update dependent work if necessary.
8. Repeat the same build/test/fix/merge loop through Stage 4.
9. Before final completion, verify the latest `main` commit has a successful Actions run and all four stages' acceptance checks are satisfied.

A workflow run being queued or present is not a pass. A stage is not complete until the relevant tests have passed and its implementation has been reviewed.

## Scope boundaries and source of truth

- This repository contains the actual SURVEY application and its rebuild documentation.
- `PUBLISH` remains a separate product-research/strategy repository. Do not place SURVEY application code or its implementation specification in `PUBLISH`.
- [REBUILD_CONTEXT.md](REBUILD_CONTEXT.md) records the recovered requirements and previous-project knowledge used to guide implementation.
- When old source code or an original form export becomes available, compare it against the reconstructed specification and resolve discrepancies rather than silently inventing missing question options.
