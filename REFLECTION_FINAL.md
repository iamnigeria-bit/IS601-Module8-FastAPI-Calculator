# Final Project Reflection

**Student:** Nigeria Brown
**Course:** IS 601
**Semester:** Fall 2026
**Project:** Calculation Analytics and Reporting Dashboard

## Project Overview

For my final project, I expanded my FastAPI Calculator
application by developing a secure and interactive analytics
dashboard. My goal was to provide meaningful insights into
saved calculations while preserving the functionality
developed throughout the semester.

The dashboard displays total calculations, average results,
average operands, frequently used operations, operation
breakdowns, and recent calculations. I also implemented
operation filtering and automatic dashboard updates.

## Technical Implementation

I used FastAPI, SQLAlchemy, Pydantic, HTML, CSS, and
JavaScript to integrate the new feature.

I separated the analytics logic into its own service to
improve code organization and maintainability. I reused
the existing database model without requiring additional
database migrations.

## Challenges and Problem Solving

One of my biggest challenges was transitioning my development
environment to my Mac mini. I encountered issues with my
Python virtual environment, missing dependencies, and
authentication configuration.

Initially, Uvicorn was unavailable because the correct
virtual environment was not activated. After activating
the environment and installing the dependencies, I was
able to start the application successfully.

I also encountered an authentication error caused by a
missing JWT secret. I resolved this by generating a secure
secret without modifying the existing authentication logic.

Another challenge involved attempting to modify the
front-end template from the wrong project directory.
Verifying my working directory helped resolve this issue.

During integration testing, I encountered a difference
between the expected HTTP 422 response and the actual
HTTP 400 response. I learned to account for the existing
custom validation handler when writing automated tests.

## Testing and Security

The final project introduced 19 automated tests:

- 8 unit tests
- 6 integration and security tests
- 5 Playwright end-to-end tests

All 19 new tests passed locally. The analytics service
achieved 100 percent coverage during unit and integration
testing.

The tests verified calculation accuracy, authentication,
user isolation, operation filtering, empty-history
handling, and automatic dashboard updates.

## Continuous Integration and Deployment

I updated the GitHub Actions workflow to support the
final project branch and a dedicated Docker image tag.

The pipeline is configured to execute automated tests,
perform security scanning, build the Docker image,
and publish it to Docker Hub after successful verification.

## Lessons Learned

Throughout this course, I developed a stronger understanding
of application development, database integration, security,
automated testing, and continuous integration.

This final project helped me recognize the importance of
maintaining existing functionality when introducing new
features. It also strengthened my troubleshooting skills
and my confidence in developing full-stack applications.

Future improvements could include CSV exports, date-based
filtering, and additional graphical visualizations.

Overall, this project represents my technical growth
throughout IS 601 and demonstrates my ability to develop,
test, secure, and prepare a complete application for
deployment.
