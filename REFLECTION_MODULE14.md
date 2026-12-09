# Module 14 Reflection
## Nigeria Brown – IS 601

For this assignment, I expanded my existing FastAPI
calculator application to support complete BREAD
functionality.

I implemented user-specific calculation ownership
using JWT authentication. Users can browse, read,
edit, add, and delete their own saved calculations.

I also updated the frontend to include calculation
history, editing controls, deletion confirmation,
and client-side input validation.

One of my challenges was transferring my development
environment from my MacBook to my Mac mini. I
encountered file-access errors and Python dependency
compatibility issues. I resolved these by cloning
the repository into a local development folder and
installing Python 3.12.

My local testing resulted in 74 passing unit and
integration tests and 16 passing Playwright tests,
with 92% code coverage. Ten PostgreSQL tests were
skipped locally because the PostgreSQL test database
was not configured.

This assignment helped me better understand how
authentication, database relationships, API endpoints,
frontend functionality, and automated testing work
together in a full-stack application.

The GitHub Actions workflow was also updated to
support automated testing and Docker Hub publishing
for the Module 14 branch.
