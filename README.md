
cat >> README.md <<'EOF'


## Module 13: JWT Authentication and Front-End Integration

### Overview

Module 13 extends the FastAPI calculator application with
JWT-based authentication, user registration, login pages,
client-side validation, and automated Playwright testing.

### Features

- Secure Argon2 password hashing
- JWT authentication using HS256
- 30-minute access token expiration
- HTTP-only cookie storage
- Pydantic server-side validation
- JavaScript client-side validation
- Duplicate username and email prevention
- Black, white, and gold user interface
- Automated GitHub Actions CI/CD pipeline
- Docker image security scanning with Trivy

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /register | Registration page |
| POST | /register | Create a user |
| GET | /login | Login page |
| POST | /login | Authenticate and issue JWT |
| GET | /me | Retrieve authenticated user |

### Running the Application Locally

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Generate a JWT secret:

```bash
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Start the application:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Application Pages

- Calculator: http://localhost:8000/
- Registration: http://localhost:8000/register
- Login: http://localhost:8000/login
- API Documentation: http://localhost:8000/docs

### Running Playwright Tests

Stop the manually running application before testing.
The existing pytest fixture starts and stops the server.

```bash
python -m playwright install chromium
```

```bash
(
export DATABASE_URL="sqlite:///$(mktemp -d)/users.db"
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python -m pytest tests/e2e/ -v -o addopts=""
)
```

### Local Testing Results

| Test Category | Passed |
|---------------|--------|
| Existing unit and integration tests | 64 |
| JWT security integration tests | 10 |
| Playwright E2E tests | 10 |
| Total locally verified tests | 84 |

Additional PostgreSQL integration tests are configured
in the GitHub Actions workflow.

### CI/CD Pipeline

GitHub Actions performs the following operations:

1. Starts a PostgreSQL database.
2. Installs Python dependencies and Chromium.
3. Generates a temporary JWT test secret.
4. Executes unit and integration tests.
5. Executes Playwright end-to-end tests.
6. Builds and scans the Docker image.
7. Publishes the image to Docker Hub after successful checks.

### Docker Hub

Repository:
https://hub.docker.com/r/brownie97/module10-fastapi

After successful Module 13 publication, download the image:

```bash
docker pull brownie97/module10-fastapi:module13
```

Run the container:

```bash
docker run --rm -p 127.0.0.1:8013:8000 \
  -e JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')" \
  brownie97/module10-fastapi:module13
```

Open http://localhost:8013/register to register an account.

### Security Considerations

JWT secrets are supplied through environment variables
and are not committed to source control. Passwords are
hashed before database storage. JWT signatures and
expiration times are verified before authenticated
requests are accepted.

HTTPS is required for production deployments.

EOF
