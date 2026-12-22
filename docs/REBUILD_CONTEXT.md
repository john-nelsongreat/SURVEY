# SURVEY Rebuild Context and Functional Specification

> This is the project's reconstruction memory: a hand-off document containing the requirements, architecture decisions, UI behavior, data fields, dashboard rules, and lessons recovered from earlier SURVEY development conversations. It is intended to let another developer or coding agent continue the rebuild without needing the original chat history.

## 1. Purpose and boundary

Rebuild the previous Flask survey and administration application as a working system in **this repository only**: [john-nelsongreat/SURVEY](https://github.com/john-nelsongreat/SURVEY).

The project is not merely a sample form. It includes:
- A public, multi-step questionnaire.
- Conditional survey paths based on respondent answers.
- Persistent response records.
- Secure admin authentication.
- An admin dashboard for response management.
- Search, filters, pagination, analytics, and exports.
- A professional response/profile view.
- Automated tests and a repeatable GitHub Actions workflow.

The separate `PUBLISH` repository is for product research and business decisions. It is not the home for this system's source code or its rebuild specification.

## 2. Recovered architecture and implementation preferences

### Known previous stack

- **Backend:** Python + Flask.
- **ORM/database:** Flask-SQLAlchemy / SQLAlchemy with SQLite.
- **Frontend:** HTML, CSS, and JavaScript, using Jinja templates.
- **Testing:** pytest.
- **Automation:** GitHub Actions.

SQLite was used for local development. Keep the database URL configurable so deployment can use another SQLAlchemy-compatible database without rewriting application logic.

### Architecture preference

The earlier implementation favored a simple, straightforward Flask architecture. Keep modules understandable and avoid unnecessary abstraction or infrastructure. A small application package with separate models, routes, services, templates, static assets, and tests is enough.

The current repository has both a top-level `app.py` and an `app/` directory. This naming overlap must be resolved deliberately. Use one consistent import path throughout the application, test suite, and startup instructions.

### Configuration and security lessons

The previous code used a placeholder secret key directly in Python. The rebuilt application must read the secret from configuration/environment and must not rely on a committed production secret.

The previous system included admin authentication. Rebuild it using secure password hashing and protected routes. Do not introduce public admin signup.

## 3. Public survey experience

### Overall flow

The public survey is a guided multi-step experience, not a long form dumped onto one page.

Known navigation requirements:
- Display one logical section at a time.
- Show a progress indicator.
- Provide Back and Continue buttons.
- Validate required fields before allowing a respondent to continue.
- Preserve answers when moving backward and forward.
- Show/hide sections based on the respondent's answers.
- End with a confirmation/success screen after a successful database save.

### Sections recovered from the previous project

The previous JavaScript section identifiers included:
- `personal`
- `participation`
- `newLearner`
- `existing`
- `industrial`
- `scholarship`
- `scholarshipCompleted`
- `scholarshipIncomplete`

These names are useful references for mapping the prior flow. The visible wording and exact option lists were not fully captured in conversation memory; do not invent exact course lists, radio choices, or question wording when the original source is unavailable.

### Branching behavior

The known broad decision sequence is:

```text
Personal information
       ↓
Participation history
       ↓
New learner ───── Existing learner
       │                  │
       └──── relevant learner details ────┘
                         ↓
              Industrial Training / Scholarship
                         ↓
              Scholarship completion question
                         ↓
              If incomplete: resumption questions
                         ↓
                    Submission
```

The implementation should make the path decisions explicit in a central survey-flow definition or service. The server must independently validate the selected branch and required answers. Do not accept hidden inputs as proof that a branch was completed.

The exact relationship between learner category and Industrial Training/Scholarship may need comparison with the original form if it is recovered. The implementation should make the branch rules easy to adjust rather than burying them in scattered JavaScript conditions.

## 4. Recovered response fields

The following field names and purposes were present in previous model/template discussions. Preserve them where practical.

| Group | Field | Meaning / display guidance |
|---|---|---|
| System | `id` | Response primary key / internal response identifier |
| System | `submitted_at` | Submission date and time |
| Personal | `fullname` | Respondent's full name |
| Personal | `gender` | Gender response |
| Personal | `email` | Email address |
| Personal | `phone` | Phone number |
| Participation | `participated_before` | Whether respondent participated before |
| New learner | `interested` | Interest response |
| New learner | `interest_course` | Course of interest |
| New learner | `register` | Registration intent/status response |
| Existing learner | `program` | Existing learner's program |
| Industrial Training | `it_course` | Industrial Training course |
| Industrial Training | `it_experience` | Industrial Training experience |
| Industrial Training | `it_another_course` | Whether the learner wants another course |
| Scholarship | `scholarship_course` | Scholarship course |
| Scholarship | `scholarship_completed` | Whether the scholarship/course was completed |
| Scholarship | `scholarship_experience` | Scholarship experience |
| Scholarship | `scholarship_rating` | Scholarship rating |
| Scholarship | `scholarship_reason` | Reason/comment captured by the scholarship form |
| Scholarship incomplete | `scholarship_resume` | Display label must be **Interested in Resuming** |
| Scholarship incomplete | `preferred_start` | Preferred start date or period |
| Scholarship incomplete | `learning_mode` | Preferred learning mode |

Important known constraints:
- Industrial Training does **not** have a completion-status field.
- New Learners do **not** need a completion-status field.
- Scholarship has a completion field.
- Only show scholarship incomplete/resumption fields when the applicable scholarship path says the course was not completed.
- Store non-applicable branch fields as null/empty; do not fill them with fabricated values.
- Add `submitted_at` consistently and display both date and time on the response detail page.

The historical model was not fully available in this chat, so this table is the recovered field set, not a claim that every possible field has been captured.

## 5. Admin authentication and dashboard

### Authentication

Known requirements:
- Admin login page.
- Authenticated session.
- All dashboard and response pages protected.
- Logout.
- Secure password hashing.
- Safe admin account creation/bootstrap; no public registration.
- No passwords, secret keys, or hashes in rendered pages or logs.

### Dashboard structure and visual direction

Previous UI direction:
- Professional CRM-like admin interface.
- Collapsible sidebar and active navigation highlight.
- Main dashboard area containing summary cards, toolbar filters, response table, pagination, and analytics.
- Responsive layout.
- Glassmorphism-inspired treatment, professional palette, soft shadows, hover states, subtle card motion, and clear action buttons.
- Keep motion restrained and respect reduced-motion preferences.
- A dark-mode toggle was on the requested roadmap.

The design must prioritize readability and speed over decorative effects.

### Exact toolbar controls and search restrictions

The user made specific decisions about dashboard filtering. Treat these as product requirements, not suggestions:

**Global Search**
- Searches **phone and email only**.
- Do not search Response ID, course names, or program names from the global search.
- Do not add separate email/phone search boxes below the main toolbar.

**Date Range**
- Start/end date selection and reset.
- Date comparisons use the recorded submission timestamp.

**Learner Type dropdown — exact options**
1. `All Learners`
2. `Scholarship`
3. `Industrial Training`
4. `New Learner`

Do not silently substitute `Existing Learner` for one of these options. Existing learner is a survey/participation path in the recovered form context, but it is not one of the agreed dashboard dropdown options.

**Gender**
- Filter by the stored gender value.

**Completion Status**
- Must not assume every category has a completion status.
- Scholarship completion is meaningful and may be filtered.
- Industrial Training has no completion-status field.
- New Learners do not require completion status.
- Do not move Industrial Training or Scholarship categories into the Completion Status dropdown; they belong to Learner Type.

**Filter interaction**
- Filters are connected but individually usable.
- Apply multiple active filters together.
- Clearing one control leaves other filter values intact.
- Do not add a Program filter, Course search, or Response ID search.

### Response table and pagination

Known pagination choices:
- 10
- 25
- 50
- 100

The page-size selector controls the visible entry limit. Include:
- Previous and Next.
- Numbered pages where appropriate.
- A truthful range/count label such as `Showing 1–10 of 42 records`.
- Filtering/search before pagination.
- Stable behavior when the filter changes or the current page becomes invalid.

A previous UI check counted table rows in the DOM and showed differing visible row totals as filters/pages changed. The rebuilt implementation must make the page-size selector the actual source of the per-page limit, not merely hide rows with JavaScript.

## 6. Response detail/profile page

The response page should look like a professional CRM profile, not a raw database dump.

Required presentation:
- Profile header with respondent name and avatar/initials.
- Email and phone.
- Response identifier.
- Submission date and time.
- Clear learner/category badges.
- Separate cards for Personal Information, Participation, Industrial Training, and Scholarship.
- Display only sections applicable to the submitted survey path.
- Include every recovered Industrial Training and Scholarship field.
- For scholarship incomplete responses, show:
  - Interested in Resuming (field `scholarship_resume`)
  - Preferred Start (`preferred_start`)
  - Learning Mode (`learning_mode`)
- Back-to-dashboard action.
- Print-friendly and mobile-friendly layout.

A prior template used `response.submitted_at.strftime(...)`, so ensure a missing timestamp cannot crash the page; new records should always have a timestamp.

## 7. Search, filters, and query correctness

Implement query composition server-side (SQLAlchemy query filters), not just client-side row hiding. Important cases:
- Global search matches phone OR email.
- Date range works at day boundaries and includes the selected end date appropriately.
- Learner Type maps to the right stored survey path/category.
- Gender matches the stored value safely.
- Scholarship completion filter only applies when selected and must not invent a completion state for other paths.
- Multiple filters combine consistently.
- Pagination count and page rows use the same filtered query.
- Invalid page sizes fall back to a safe allowed value (10, 25, 50, or 100).
- Empty results render a useful empty state.

## 8. Exports and analytics

### Exports

Previous user decisions:
- Put an `Export ▼` dropdown near the Survey Responses table heading.
- Include PDF and Excel.
- Export **all responses in the database**, not merely the current filtered result or visible page.
- PDF must be professional and office-presentable, not blank.
- Excel must open as a valid workbook and include useful headers and data.

Implementation notes:
- Keep export generation separate from the dashboard HTML route.
- Use a real PDF-generation approach and a real XLSX workbook library.
- Ensure date/time formatting, column headings, and branch-specific blanks are clear.
- Test content and row counts; HTTP 200 alone is not a sufficient export test.
- CSV can be offered as an additional format if it adds little complexity.

### Analytics

The previous roadmap included Chart.js analytics. Use real aggregates from the database, such as:
- Response counts over time.
- Learner category distribution.
- Gender distribution.
- Scholarship completion totals where meaningful.

Do not report Industrial Training or New Learner completion counts when those paths have no completion field.

## 9. Interaction and quality details

- Replace browser `alert()` notifications with toast messages for saved, deleted, exported, and error states.
- Use a confirmation modal for destructive actions if delete is implemented.
- Preserve the requested print/download behavior for response details.
- Keep destructive CRM features (notes, flags/pins, audit timeline) outside the required first release unless explicitly selected for the rebuild.
- Use semantic HTML, accessible labels, keyboard navigation, visible focus, and clear validation messages.
- Use secure POST requests for state-changing actions.
- Avoid embedding personal respondent data in frontend analytics or logs unnecessarily.

## 10. Test strategy and definition of done

Tests should verify the real behavior, not merely assert that a route returns 200.

### Foundation and model tests
- App imports and starts from a clean checkout.
- Test configuration uses an isolated database.
- Tables are created in tests.
- Response and Admin models can be persisted and retrieved.

### Public survey tests
- Form GET.
- All branch combinations.
- Missing required values.
- Invalid email/phone handling.
- Tampered hidden/branch fields.
- Correct persistence of fields for each path.
- Non-applicable fields remain empty.
- Successful redirect and success page.
- Exactly one record per successful submission.

### Admin tests
- Login success/failure.
- Password hashing.
- Protected route denial without login.
- Logout invalidates access.
- Dashboard count summaries.
- Global search only matches phone/email.
- Each filter independently and in combination.
- Completion filter behavior for scholarship only.
- Pagination at 10/25/50/100.
- Response detail includes applicable fields and safely handles absent values.

### Export/analytics/UI tests
- PDF response has PDF content type and valid non-empty content.
- Excel response is a valid workbook and includes all database records even when filters are active.
- Chart aggregate calculations match fixture data.
- Toast and dark-mode behaviors have frontend checks where feasible.
- Responsive/print styles receive manual or browser-based smoke testing.

### CI loop

GitHub Actions must run on pushes and pull requests. Use a stage-by-stage loop:
1. Push a coherent stage and let CI start.
2. Continue coding on the next stage while that run executes.
3. On the next push, inspect the preceding run's conclusion, job steps, and logs.
4. Fix failed stages and rerun them.
5. Merge a stage only after its checks pass and the diff is reviewed.
6. Ensure dependent changes are based on the accepted stage.
7. Before release, confirm the latest `main` commit has a green Actions run.

## 11. Current GitHub baseline audit (2026-12-22)

This section records what was actually present in `main` when this reconstruction document was written. It prevents a future developer from mistaking a starter scaffold for a completed stage.

### Repository state

- Repository: `john-nelsongreat/SURVEY`
- Default branch: `main`
- Only branch visible in the audit: `main`
- No pull requests were returned by the repository PR listing at audit time.
- The repository is separate from `PUBLISH`.

### Files present in the audited tree

```text
.github/workflows/test.yml
README.md
app.py
app/survey_engine.py
requirements.txt
templates/survey.html
tests/test_app.py
```

### What the current code actually does

- `app.py` creates a small Flask app, configures SQLite through Flask-SQLAlchemy, defines a minimal Response model with fullname/email/phone/submitted_at, renders `survey.html`, and has a basic submit/success route.
- `templates/survey.html` is a basic one-page form with name, email, phone and submit.
- `app/survey_engine.py` only defines a dataclass section list (personal, participation, learner_type, program_details, submission). It is not yet the conditional survey engine.
- `tests/test_app.py` contains one home-route test.
- `.github/workflows/test.yml` installs Flask, Flask-SQLAlchemy and pytest, then runs pytest.
- The audited tree did not contain the full response schema, admin model/routes, admin templates, dashboard, static CSS/JavaScript, exports, analytics, or a success template.

### CI failures observed

Four workflow runs were present in the Actions history at audit time; all four had conclusion `failure`:

| Run | Commit message | Result |
|---|---|---|
| 1 | Add GitHub Actions test workflow | Failed |
| 2 | Stage 1: add Flask survey foundation dependencies | Failed |
| 3 | Stage 1: add Flask foundation tests | Failed |
| 4 | Stage 2: begin survey engine foundation | Failed |

The latest inspected run was **Run 4**, for commit `66858a8e0da7b387ea30f6c830d42a3e055d9513`. Its dependency-install step passed; the test step failed during test collection with:

```text
ModuleNotFoundError: No module named 'app'
```

The inspected test imports `create_app` from `app` and calls `create_app(testing=True)`, while the current top-level `app.py` defines `create_app()` without a `testing` argument. The current home template also does not contain the text asserted by the test (`Survey platform foundation running`). These are additional mismatches visible from source inspection that must be reconciled once the import/packaging failure is fixed.

Do not describe Stage 1 as passed until the import structure, app factory/test configuration, route assertion, database setup, and relevant tests are corrected and GitHub Actions is green.

## 12. Unknowns to verify against the original form

The previous conversations recover field names and broad branching, but not every exact question label, radio option, course list, or validation rule. When available, compare against:
- The former local project source/backup.
- An exported copy of the original survey form.
- Screenshots or a complete transcription of the survey questions.

Until then:
- Keep the known fields and labels above.
- Avoid inventing course names or option values.
- Make branch rules and choice lists easy to adjust.
- Record any new product decisions in this repository's docs before changing behavior.

## 13. Handoff rule

A developer continuing this project should first read:
1. `README.md`
2. `docs/REBUILD_PLAN.md`
3. This file, `docs/REBUILD_CONTEXT.md`

Then inspect current GitHub branches, commits, open PRs, and Actions runs. The GitHub repository code and latest CI evidence are the source of truth for implementation status; this document is the source of truth for recovered requirements until superseded by verified original project materials.
