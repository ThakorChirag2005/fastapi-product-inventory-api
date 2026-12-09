# Written Questions - Answers

 1. Why does `get_db` use `yield` instead of `return`?
Using `yield` turns `get_db` into a generator dependency. FastAPI runs the code before `yield` (creating the session) before the endpoint executes, pauses to let the endpoint use the session, and then runs the code after `yield` (closing the session) once the response is sent. If `return` were used, the session would either close before the endpoint could use it or never close at all.

 2. What happens if the session is never closed?
If database sessions are never closed, connections remain open in the connection pool. Eventually, PostgreSQL will run out of available connections (`FATAL: sorry, too many clients already`), causing new API requests to fail and leading to memory leaks.

 3. Why do we keep separate SQLAlchemy models and Pydantic schemas?
SQLAlchemy models define the database table structure, column types, and constraints inside PostgreSQL. Pydantic schemas define the API contract—validating incoming request payloads and controlling which fields are exposed in outgoing JSON responses. Keeping them separate prevents exposing sensitive/internal DB details and decouples API validation from database storage.

 4. How would you override `get_db` in tests?
In FastAPI tests (using `pytest` and `TestClient`), we create a separate test database session function (e.g., `override_get_db`) pointing to a test database, and assign it via:
`app.dependency_overrides[get_db] = override_get_db`

 5. Why soft delete instead of a real DELETE?
Soft delete (`is_active = False`) preserves historical data for auditing, reporting, and order history (in case past invoices still reference that product). It also allows accidental deletions to be easily recovered without losing data permanently.
