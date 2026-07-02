# Implementation Guide — Student Course Registration System
**Stack:** Python 3 + Flask + SQLite · **Workflow:** local-first, merge later

This guide picks up where the Kanban board leaves off. It turns Cards 5–9 (Login,
View Courses, Register, Drop, View Registered, Testing) into a working app, and
tells each team member exactly what to run.

---

## 0. What's already built for you

A working baseline is included in this folder so the team isn't starting from a
blank file — everyone builds **on top of** it rather than racing to write the
same login form five different ways.

```
course_registration_system/
├── app.py                  # All routes (Flask)
├── schema.sql               # Database schema — pair with your ERD diagram
├── seed_data.py              # Loads 5 sample courses
├── requirements.txt
└── templates/
    ├── base.html            # Shared layout/nav/flash messages
    ├── login.html
    ├── signup.html
    ├── courses.html          # View Available Courses (Card 8)
    └── my_courses.html        # View Registered Courses (Card 8)
```

It already implements, end to end and tested:
- **Card 5** — Login & Authentication (`/signup`, `/login`, `/logout`)
- **Card 8** — View Available Courses (`/courses`)
- **Card 6** — Register for Courses (`/courses/<id>/register`)
- **Card 7** — Drop Courses (`/courses/<id>/drop`)
- **Card 8** — View Registered Courses (`/my-courses`)

This covers the MVP. Your job as a team is to **extend and harden** it (Cards 6–10
in the task list), not rebuild it from scratch.

---

## 1. One-time setup (everyone, Day 1)

```bash
# 1. Clone the shared repo (Kanban Manager creates this on GitHub first)
git clone <your-repo-url>
cd course_registration_system

# 2. Create a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize + seed the database
python3 -c "import app; app.init_db()"
python3 seed_data.py

# 5. Run it
python3 app.py
# → open http://127.0.0.1:5000
```

If it loads a login page and you can sign up, register for CS101, and see it
under "My Courses," your environment is good. This is your **Day 1 checkpoint**
before anyone starts a feature branch.

---

## 2. "Local-first, merge later" workflow

Since the team is building modules locally first, use this pattern to avoid a
painful Day 9 merge:

1. **Branch per card, not per person.** Name branches after the Trello card, e.g.
   `feature/drop-course-module`, `feature/testing-module`. This mirrors the
   RACI matrix (one Responsible owner per card) and makes PRs easy to review.
2. **Work off `schema.sql`, don't fork it.** If your feature needs a new column
   or table, edit `schema.sql` directly and note the change in your PR
   description — two people silently changing the schema differently is the
   #1 cause of painful local-first merges.
3. **Merge order matters.** Merge in this order to avoid conflicts:
   Database/schema changes → Login/auth → Course listing → Register → Drop →
   Testing/docs. This matches the dependency chain in the RACI matrix (DB
   Designer is Consulted on nearly everything).
4. **Sync before you branch, not after.** `git pull origin main` right before
   starting each new card, not at the end of the week.
5. When a blocker hits ("merge conflict"), per your Team Working Agreement:
   resolve immediately, don't let it sit past the next daily standup.

```bash
git checkout main
git pull origin main
git checkout -b feature/<card-name>
# ... build & test locally ...
git add .
git commit -m "Card 7: Drop Course module"
git push origin feature/<card-name>
# open a Pull Request → Kanban Manager or Lead Dev reviews → merge to main
```

---

## 3. Step-by-step by role

### Business Analyst (Student B) — Cards 1–2
- Turn the 5 features in the task doc into short user stories
  (e.g. *"As a student, I want to drop a course so I don't fall behind."*).
- Your Use Case Diagram should mirror the routes already in `app.py`
  (`/signup`, `/login`, `/courses`, `/courses/<id>/register`,
  `/courses/<id>/drop`, `/my-courses`) — that keeps design and code in sync.

### Database Designer (Student C) — Card 3
- `schema.sql` is your starting point. Draw the ERD from it:
  `students (1) —— (M) registrations (M) —— (1) courses`.
- If you need extra fields (e.g. `department`, `semester`), add them to
  `schema.sql` and open a PR early — this table is a dependency for almost
  every other card.

### UI/UX Designer (Student D) — Card 4
- Wireframe 4 screens: Login, Course List, My Courses, Sign Up.
- The current templates (`courses.html`, `my_courses.html`) are intentionally
  plain — treat them as **structural placeholders** you're designing over, not
  the final look.

### Lead Developer (Student E) — Card 5, Card 6
- Login/auth (Card 5) is done in `app.py` using `werkzeug.security` for
  password hashing — don't store plaintext passwords if you extend this.
- For the Registration Module (Card 6), the seat-capacity check and
  duplicate-registration guard are already in `register_course()` — build on
  it rather than rewriting it (e.g. add waitlisting, prerequisite checks).

### Developer 2 / QA crossover (Student F) — Card 7, Card 8
- Drop Course (Card 7): see `drop_course()` — it flips status to `DROPPED` and
  frees a seat rather than deleting the row, so history is preserved for
  reporting/testing.
- View Courses (Card 8): `courses()` route — extend with search/filter by
  course code if time allows.

### QA Tester (Student B, Card 9)
- Minimum test cases to cover (map these to your Test Report):
  1. Sign up with duplicate email → should be rejected
  2. Login with wrong password → should be rejected
  3. Register for a full course → should be blocked
  4. Register twice for the same course → should be blocked
  5. Drop a course, then re-register → should succeed and re-occupy a seat
  6. View courses/my-courses while logged out → should redirect to login
- A working smoke test for cases 3–5 already exists as a pattern in this
  guide's Section 4 below — adapt it into your bug log process.

### Kanban Manager (Student A) — Card 10 + daily
- Move each card to **Testing** only once its PR is merged to `main`, not
  when the branch is pushed — per your Working Agreement, cards can't move
  backwards, so don't move to Done prematurely.

---

## 4. Quick self-test before opening a PR

Run this locally to sanity-check the five core features still work after your
change (adjust the assertions to match new behavior you've added):

```bash
python3 -c "
import app as a
a.init_db()
c = a.app.test_client()
c.post('/signup', data={'full_name':'T','email':'t@uni.edu','password':'p'})
c.post('/login', data={'email':'t@uni.edu','password':'p'})
r = c.get('/courses')
assert r.status_code == 200
print('OK')
"
```

---

## 5. Mapping to your deliverables table

| Deliverable                        | Where it comes from                              |
|-------------------------------------|---------------------------------------------------|
| ERD + SQL Schema                    | `schema.sql` (draw ERD from it)                   |
| Source Code (GitHub Repo)           | This folder, pushed to your team's repo           |
| Test Cases + Bug Report             | QA checklist in Section 3, run against each merge |
| Kanban Reflection Report            | Note where local-first merges caused friction —   |
|                                      | that's a legitimate reflection point              |

---

## 6. Next steps

1. Kanban Manager: push this folder to a new GitHub repo, add all teammates.
2. Everyone: complete Section 1 setup individually today.
3. Move Cards 5–8 to **In Progress** (respecting the WIP limit of 3) and start
   branching per Section 2.
