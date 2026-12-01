# Module 13 Reflection
## JWT Login and Registration with Client-Side Validation and Playwright E2E

### Project Overview

In Module 13, I expanded my existing FastAPI calculator
application by implementing JWT-based authentication,
registration and login pages, client-side validation,
and automated end-to-end testing.

I continued using the application developed in previous
modules and created a separate Git branch to preserve
my completed Module 12 assignment.

### Implementation Experience

I reused the existing user model, database configuration,
Pydantic schemas, and password hashing functions.

I implemented JWT generation and verification using
PyJWT and the HS256 signing algorithm. Access tokens
expire after 30 minutes, reducing the amount of time
a compromised token can be used.

I also created an authenticated endpoint that verifies
the JWT before returning user information.

### Front-End Development

I created separate registration and login pages using
HTML, CSS, and JavaScript.

I selected a black background, white text, and gold
buttons to maintain a consistent visual appearance
across both authentication pages.

The registration page validates usernames, email
addresses, password length, and password confirmation.
The login page validates credentials and displays
appropriate success or error messages.

### Challenges and Solutions

One challenge occurred when adding PyJWT to the existing
requirements file. The new dependency was appended to
the previous dependency because the file did not contain
a final newline.

I corrected the formatting and verified the installed
dependencies using pip check.

Another important consideration was preserving the
functionality from previous modules. I retained the
existing user and calculation endpoints while adding
the new JWT authentication endpoints.

I also needed to ensure that the JWT secret was available
during local testing and automated GitHub Actions runs
without exposing it in the repository.

### Security Considerations

I used HTTP-only cookies for browser token storage
instead of localStorage to reduce direct JavaScript
access to authentication tokens.

Passwords continue to be hashed using Argon2 before
being stored in the database.

JWT secrets are supplied through environment variables
rather than hardcoded into the application.

Additional security tests verify the rejection of
expired tokens, tampered tokens, invalid credentials,
and unauthorized requests.

### Testing Results

Local testing produced the following results:

- Existing unit and integration tests: 64 passed
- JWT security integration tests: 10 passed
- Playwright end-to-end tests: 10 passed
- Total locally verified tests: 84 passed

The Playwright tests cover successful registration,
successful login, short password rejection, incorrect
credentials, duplicate registration, JWT authentication,
and unauthorized access.

The existing calculator browser tests also passed,
confirming that the new features did not interfere
with previously tested calculator functionality.

### Continuous Integration and Deployment

I updated the existing GitHub Actions workflow to
support the Module 13 branch, automatically generate
a JWT test secret, and execute the Playwright tests.

The workflow retains PostgreSQL integration testing,
Docker image building, Trivy security scanning, and
conditional Docker Hub publication.

### Conclusion

This assignment strengthened my understanding of how
front-end validation, server-side authentication,
database security, and automated testing work together
within a complete application.

I gained practical experience implementing JWT
authentication and securely handling user credentials
while preserving an existing application.

Module 13 provides the authentication foundation for
the calculation management interface that will be
implemented in Module 14.
