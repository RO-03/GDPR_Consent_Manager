# Simplified GDPR Consent Manager

**Project ID:** P46  
**Course:** UE23CS341A  
**Academic Year:** 2025  
**Semester:** 5th Sem  
**Campus:** RR  
**Branch:** CSE  
**Section:** L  
**Team:** Dev Dynamos

## Project Description

A robust, headless backend service designed to manage user consent in compliance with GDPR regulations. This system records granular user permissions, manages privacy policy versions, and maintains a tamper-evident audit trail using cryptographic chaining.

### Key Features

-   **Consent Lifecycle:** Record opt-in/opt-out decisions and handle consent withdrawal via an append-only log.
-   **Policy Management:** Version-controlled privacy policies with strict single-active-policy enforcement.
-   **Immutable Audit Trail:** SHA-256 cryptographic chaining ensures the integrity of all consent and policy actions.
-   **RBAC Security:** Role-Based Access Control distinguishing between Administrators and Compliance Officers.

This repository contains the source code, documentation, and CI/CD configuration for the project, developed as part of the UE23CS341A course at PES University.

## Development Team (Dev Dynamos)

-   [@Vishal031004](https://github.com/Vishal031004) - Scrum Master & QA Lead
-   [@vaishjp](https://github.com/vaishjp) - Developer & Test Engineer
-   [@RO-03](https://github.com/RO-03) - Developer (Backend & Security)
-   [@bharg0vabhi](https://github.com/bharg0vabhi) - Product Owner & Developer

## Faculty & Mentors

### Faculty Supervisor

-   [@rbanginwar](https://github.com/rbanginwar)

### Teaching Assistants

-   [@RakshithKakunje9](https://github.com/RakshithKakunje9)
-   [@Thaman-N](https://github.com/Thaman-N)
-   [@v-s-v-i-s-h-w-a-s](https://github.com/v-s-v-i-s-h-w-a-s)

## Getting Started

### Prerequisites

-   **Docker & Docker Compose:** Required to run the containerized application.
-   **Python 3.11+:** For local development (outside containers).

### Installation & Running (Docker)

The easiest way to run the full stack (App, DB, Nginx) is via Docker.

1.  **Clone the repository:**
    
    ```bash
    git clone https://github.com/pestechnology/PESU_RR_CSE_L_P46_Simplified_GDPR_Consent_Manager_Dev-Dynamos.gitcd PESU_RR_CSE_L_P46_Simplified_GDPR_Consent_Manager_Dev-Dynamos
    ```
    
2.  **Start the application:**
    
    ```bash
    docker compose up --build
    ```
    
3.  **Access the API:**
    
    -   **API Gateway:** `http://localhost:8080`
    -   **Interactive Docs (Swagger):** `http://localhost:8080/docs`
    -   **Health Check:** `http://localhost:8080/health`

## Project Structure

```
PESU_RR_CSE_L_P46_Simplified_GDPR_Consent_Manager_Dev-Dynamos/├── app/                 # Main Application Source Code│   ├── models/          # SQLAlchemy Database Models│   ├── routes/          # FastAPI Route Definitions│   ├── schemas/         # Pydantic Data Schemas│   ├── services/        # Business Logic (Consent, Policy, Audit)│   ├── tests/           # Pytest Test Suite (Unit & Integration)│   └── database.py      # Database Connection Configuration├── .github/workflows/   # CI/CD Pipelines (GitHub Actions)├── docker-compose.yml   # Container Orchestration├── Dockerfile           # Application Container Definition├── main.py              # Application Entry Point├── nginx.conf           # API Gateway Configuration├── requirements.txt     # Python Dependencies├── security.py          # Auth & Security Utilities└── README.md            # Project Documentation
```

## Development & Quality Assurance

### Automated CI/CD Pipeline

This project uses GitHub Actions for Continuous Integration and Delivery. Every push to `main` or `develop` triggers a pipeline that:

1.  **Quality Gate:** Runs `pylint` (Score ≥ 7.5) and `pytest` unit tests.
2.  **Coverage Check:** Calculates code coverage using `pytest-cov` (Threshold ≥ 75%) and generates an HTML report.
3.  **Security Scan:** Performs an automated OWASP ZAP baseline scan to detect vulnerabilities.
4.  **Deployment Bundle:** Packages the source code and all quality reports into a downloadable ZIP artifact.

### Local Testing

To run tests locally with coverage:

```bash
# Install testing dependenciespip install -r requirements.txt# Run testspytest# Run tests with coverage reportpytest --cov=app --cov-report=term-missing
```

### Development Guidelines

#### Branching Strategy

-   `main`: Production-ready code
-   `develop`: Development branch
-   `feature/*`: Feature branches
-   `bugfix/*`: Bug fix branches

#### Commit Messages

Follow conventional commit format:

-   `feat:` New features
-   `fix:` Bug fixes
-   `docs:` Documentation changes
-   `style:` Code style changes
-   `refactor:` Code refactoring
-   `test:` Test-related changes

#### Code Review Process

1.  Create feature branch from `develop`
2.  Make changes and commit
3.  Create Pull Request to `develop`
4.  Request review from team members
5.  Merge after approval

## Documentation

### Project Documentation (PDFs)

-   [Software Requirements Specification (SRS)](docs/Software%20Requirements%20Specification(SRS).pdf)
-   [Software Architecture and Design (SAD)](docs/Software%20Architecture%20and%20Design(SAD).pdf)
-   [Test Plan (STP)](docs/Test_plan.pdf)

## Testing

```bash
# Run all testspytest# Run tests with coveragepytest --cov=app --cov-report=html# Run specific test filepytest app/tests/test_consent.py# Run tests with verbose outputpytest -v
```

## Security

This project implements multiple security layers:

-   **Authentication:** JWT-based token authentication
-   **Authorization:** Role-Based Access Control (RBAC)
-   **Audit Trail:** Cryptographic chaining using SHA-256
-   **Data Integrity:** Immutable append-only logs

## License

This project is developed for educational purposes as part of the PES University UE23CS341A curriculum.

---

**Course:** UE23CS341A  
**Institution:** PES University  
**Academic Year:** 2025  
**Semester:** 5th Sem