# Developer Portfolio — Complete API Architecture & Endpoint Reference

This document provides a comprehensive technical breakdown of every API endpoint in the developer portfolio codebase. It details where each API's code is located (file paths and exact line numbers), how it is written, how it works internally (request lifecycle, security checks, database transactions, locking, snapshot compilation, and deployment triggers), and how the frontend consumes it.

---

## Table of Contents

1. [Architecture & System Flow Overview](#1-architecture--system-flow-overview)
2. [Core Security & Publishing Subsystems](#2-core-security--publishing-subsystems)
3. [Public API Endpoints](#3-public-api-endpoints)
4. [Admin Authentication & Session APIs (`/api/admin/auth`)](#4-admin-authentication--session-apis-apiadminauth)
5. [Admin Telemetry & Account APIs (`/api/admin`)](#5-admin-telemetry--account-apis-apiadmin)
6. [CMS Content Management APIs (`/api/admin/cms`)](#6-cms-content-management-apis-apiadmincms)
   - [6.1 CMS Overview & Metrics](#61-cms-overview--metrics)
   - [6.2 Projects Management](#62-projects-management)
   - [6.3 Author Profile](#63-author-profile)
   - [6.4 Skills & Categories](#64-skills--categories)
   - [6.5 Work Experience](#65-work-experience)
   - [6.6 Academic Education](#66-academic-education)
   - [6.7 Certifications & Awards](#67-certifications--awards)
   - [6.8 Social Links](#68-social-links)
   - [6.9 Site Settings & Hero](#69-site-settings--hero)
   - [6.10 Deployment & Audit Logs](#610-deployment--audit-logs)
   - [6.11 Media Asset Upload](#611-media-asset-upload)
7. [Frontend Client Communication Architecture](#7-frontend-client-communication-architecture)
8. [Comprehensive API Index Table](#8-comprehensive-api-index-table)

---

## 1. Architecture & System Flow Overview

The portfolio uses a **hybrid headless CMS architecture**:
- **Source of Truth**: PostgreSQL database managed via SQLAlchemy ORM.
- **Backend Framework**: FastAPI (Python 3.12) running under Uvicorn.
- **Frontend Framework**: React 19 + TypeScript + Vite.
- **Delivery Strategy**: Public pages render statically from a bundled snapshot (`frontend/src/data/portfolio-content.json`). Whenever an admin makes changes via the CMS, a **two-phase reliable publishing pipeline** commits the data to PostgreSQL, compiles a new static JSON snapshot, updates the version ledger, and triggers a Cloudflare Pages deployment webhook.

```mermaid
flowchart TD
    subgraph Client["Client Tier"]
        PublicBrowser["Public Visitor Browser"]
        AdminDashboard["React Admin CMS (/admin)"]
    end

    subgraph Security["Middleware & Gateways"]
        CORS["CORSMiddleware (Origin & Credentials)"]
        CSRF["CSRFMiddleware (Origin Check & Token Binding)"]
        RateLimit["RateLimiter (In-Memory IP Sliding Window)"]
        SessionCheck["get_current_admin (HttpOnly HMAC-SHA256 Cookie)"]
    end

    subgraph AppEndpoints["FastAPI Application"]
        HealthEndpoint["GET /health"]
        PublicPortfolio["GET /api/portfolio/content"]
        AuthEndpoints["/api/admin/auth/* (login, csrf, me, logout)"]
        AdminTelemetry["/api/admin/stats & /account/*"]
        CMSEndpoints["/api/admin/cms/* (projects, profile, skills...)"]
    end

    subgraph StorageEngine["Data & Publishing Engine"]
        PostgresDB[("PostgreSQL Database")]
        AdvisoryLock["PostgreSQL Advisory Locks (847291038 / 847291039)"]
        SnapshotSvc["Snapshot Service (SHA-256 Hash Idempotency)"]
        LocalJSON["frontend/src/data/portfolio-content.json"]
        DeploySvc["Deploy Service (Cloudflare Deploy Hook + Retry)"]
        R2Storage["Cloudflare R2 (S3 Boto3 Media Uploads)"]
    end

    PublicBrowser -->|Bundled Static Content| LocalJSON
    PublicBrowser -->|Health Probe| HealthEndpoint
    AdminDashboard --> CORS --> CSRF

    CSRF -->|Public Pre-Auth| AuthEndpoints
    CSRF --> SessionCheck --> AdminTelemetry
    CSRF --> SessionCheck --> CMSEndpoints

    AuthEndpoints --> RateLimit --> PostgresDB
    CMSEndpoints --> AdvisoryLock --> PostgresDB
    CMSEndpoints --> SnapshotSvc --> LocalJSON
    SnapshotSvc --> DeploySvc -->|HTTP POST Webhook| CloudflarePages["Cloudflare Pages Deployment"]
    CMSEndpoints --> R2Storage
```

---

## 2. Core Security & Publishing Subsystems

Before reviewing specific routes, these five core subsystems govern how requests are processed:

### 2.1 CSRF & Origin Verification
- **Code Location**: [backend/app/middleware/csrf.py](file:///d:/portfolio/backend/app/middleware/csrf.py#L20-L100)
- **How It Works**:
  1. Intercepts all state-changing HTTP methods (`POST`, `PUT`, `DELETE`, `PATCH`).
  2. Inspects the incoming `Origin` header and checks it against `settings.CORS_ORIGINS`. In development, requests from `localhost` / `127.0.0.1` are permitted.
  3. Verifies that the `X-CSRF-Token` header matches the `csrf_token` cookie using constant-time comparison (`timing_safe_compare` via `secrets.compare_digest`) to prevent timing attacks.
  4. For `/api/admin/auth/login`, validates that the token is a valid, unexpired pre-auth token.
  5. For all authenticated admin routes (`/api/admin/*`), extracts the active session payload from the `admin_session` cookie and confirms that the CSRF token was cryptographically bound to that session's session ID (`sid`).

### 2.2 Session Authentication Dependency
- **Code Location**: [backend/app/api/deps.py](file:///d:/portfolio/backend/app/api/deps.py#L7-L27)
- **How It Works**:
  1. Injected as `admin: Dict[str, Any] = Depends(get_current_admin)` across all protected endpoints.
  2. Reads the `admin_session` HttpOnly cookie.
  3. Calls `verify_session_token(token)` ([backend/app/core/security.py](file:///d:/portfolio/backend/app/core/security.py#L93-L125)), which splits the value into payload and HMAC-SHA256 signature using `settings.SESSION_SECRET`.
  4. Verifies timestamp expiration against `settings.SESSION_DURATION_SECONDS` (8 hours).
  5. If missing, tampered, or expired, immediately aborts with `HTTP 401 Unauthorized`.

### 2.3 Rate Limiting
- **Code Location**: [backend/app/core/rate_limit.py](file:///d:/portfolio/backend/app/core/rate_limit.py#L1-L67)
- **How It Works**:
  1. Tracks failed authentication attempts per client IP (parsed via `X-Forwarded-For` with reverse-proxy support).
  2. Allows up to 5 attempts within a 15-minute sliding window.
  3. On the 6th failed attempt, enforces a temporary lock and returns `HTTP 429 Too Many Requests` with a `Retry-After: <seconds>` header.
  4. On successful login, the counter for that IP is immediately reset.

### 2.4 Two-Phase Publishing Pipeline (`_commit_and_publish`)
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L62-L119)
- **How It Works**:
  1. **Phase 1 (PostgreSQL Commit)**: Executes `db.commit()` so all database updates are persisted as the single source of truth.
  2. **Phase 2 (Advisory Lock & Snapshot)**: Acquires a PostgreSQL transaction-scoped advisory lock (`SELECT pg_advisory_xact_lock(847291039)`). This serializes snapshot generation so concurrent admin saves cannot produce race conditions.
  3. Calls `generate_and_commit_snapshot()` ([backend/app/services/snapshot.py](file:///d:/portfolio/backend/app/services/snapshot.py#L69-L140)):
     - Queries `get_published_content(db)` to build the complete clean snapshot.
     - Validates payload structure (presence of `siteSettings`, `profile`, `projects`, etc.).
     - Computes a deterministic SHA-256 digest of the sorted JSON bytes.
     - If the hash matches the latest `ContentVersion` in PostgreSQL, it skips rewriting (idempotency check).
     - Otherwise, increments `ContentVersion` in PostgreSQL and writes `portfolio-content.json` atomically via `NamedTemporaryFile` + `os.replace`.
  4. Calls `enqueue_deployment_job()` and `execute_deployment_job()` ([backend/app/services/deploy.py](file:///d:/portfolio/backend/app/services/deploy.py#L13-L114)):
     - In production: Dispatches an HTTP POST request to `settings.CLOUDFLARE_DEPLOY_HOOK_URL` with 3 retries and exponential backoff. Marks the job as `TRIGGERED`.
     - In development: Marks the job as `SUCCESS` immediately.

### 2.5 Media Asset Processing & Storage
- **Code Location**: [backend/app/services/storage.py](file:///d:/portfolio/backend/app/services/storage.py#L69-L308)
- **How It Works**:
  1. Enforces strict folder allowlisting (`projects`, `profile`, `settings`).
  2. Validates binary magic byte headers (`PNG`, `JPEG`, `WEBP`) to prevent executable files disguised with image extensions.
  3. For SVGs, runs XML defused parsing via `defusedxml.ElementTree` and scans for forbidden tags (`script`, `iframe`, `foreignobject`, `animate`) and dangerous CSS/JS patterns (`javascript:`, `expression(`, `@import`).
  4. If Cloudflare R2 credentials are present, uploads the sanitized asset to the R2 bucket via `boto3` with standard S3v4 signing. If running locally without R2, writes safely to `frontend/public/images/uploads/`.

---

## 3. Public API Endpoints

### 3.1 Health Check Probe
- **Method & Path**: `GET /health`
- **Code Location**: [backend/app/main.py](file:///d:/portfolio/backend/app/main.py#L55-L58)
- **Authentication**: None (Public)
- **How It Works**: Returns the operational status and running environment. Used by deployment platforms (Render, Railway, Fly.io, Kubernetes) for liveness/readiness probes.
- **Response `200 OK`**:
  ```json
  {
    "status": "ok",
    "environment": "development"
  }
  ```

---

### 3.2 Published Content Aggregator
- **Method & Path**: `GET /api/portfolio/content`
- **Code Location**: [backend/app/api/v1/endpoints/portfolio.py](file:///d:/portfolio/backend/app/api/v1/endpoints/portfolio.py#L19-L186)
- **Authentication**: None (Public, read-only)
- **How It Works**:
  1. Reads `SiteSettings` for `id = "default"`.
  2. Reads the `Profile` record.
  3. Queries `Project`, `Experience`, `Education`, and `Certification` tables with `.filter(is_published == True)`.
  4. Orders all records by their respective `display_order.asc()`.
  5. Assembles all public entities into a unified JSON object matching the TypeScript `PortfolioContent` schema.
  6. Used during build time by Cloudflare Pages (`frontend/scripts/generate-content.js`) and during runtime by `usePortfolioSync` in [frontend/src/context/PortfolioContext.tsx](file:///d:/portfolio/frontend/src/context/PortfolioContext.tsx#L42-L55).
- **Response `200 OK`**:
  ```json
  {
    "siteSettings": { "heroHeadline": "...", "availabilityStatus": "Available", ... },
    "profile": { "name": "Nitesh", "headline": "...", ... },
    "projects": [ ... ],
    "experiences": [ ... ],
    "educations": [ ... ],
    "skillCategories": [ ... ],
    "certifications": [ ... ],
    "socialLinks": [ ... ]
  }
  ```

---

## 4. Admin Authentication & Session APIs (`/api/admin/auth`)

Mounted in [backend/app/main.py](file:///d:/portfolio/backend/app/main.py#L51) via `api_v1_router` under `/api/admin/auth`.

### 4.1 Issue / Rotate CSRF Token
- **Method & Path**: `GET /api/admin/auth/csrf`
- **Code Location**: [backend/app/api/v1/endpoints/auth.py](file:///d:/portfolio/backend/app/api/v1/endpoints/auth.py#L37-L65)
- **Authentication**: Optional
- **How It Works**:
  1. Reads the `admin_session` cookie if present.
  2. If a valid authenticated session exists, generates a token cryptographically bound to that session's `sid`: `create_session_bound_csrf_token(sid)`.
  3. If unauthenticated, generates an ephemeral pre-authentication CSRF token: `create_preauth_csrf_token()`.
  4. Sets the `csrf_token` cookie (`httpOnly=False` so frontend JavaScript can read it and place it in the `X-CSRF-Token` header).
  5. Returns the token in the JSON body.
- **Frontend Caller**: `adminApi.getCsrfToken()` in [frontend/src/api/adminApi.ts](file:///d:/portfolio/frontend/src/api/adminApi.ts#L27-L36).
- **Response `200 OK`**:
  ```json
  {
    "csrf_token": "a1b2c3d4..."
  }
  ```

---

### 4.2 Admin Login
- **Method & Path**: `POST /api/admin/auth/login`
- **Code Location**: [backend/app/api/v1/endpoints/auth.py](file:///d:/portfolio/backend/app/api/v1/endpoints/auth.py#L67-L155)
- **Authentication**: Pre-auth CSRF token required in `X-CSRF-Token` header
- **Rate Limit**: Max 5 failed attempts per 15 minutes per IP
- **How It Works**:
  1. `CSRFMiddleware` verifies that the `Origin` header matches allowed origins and validates the pre-auth CSRF token.
  2. Rate limiter evaluates the client IP. If locked, immediately returns `HTTP 429` with `Retry-After`.
  3. Queries the `admin_users` table for `username == payload.username`.
  4. Verifies the password using Argon2id (`verify_password`).
  5. If the user is not found or DB is unreachable, falls back to a timing-safe comparison (`timing_safe_compare`) against `settings.ADMIN_USERNAME` and `settings.ADMIN_PASSWORD`.
  6. Upon successful authentication:
     - Resets the IP rate limiter.
     - Generates an authenticated session token containing `username`, `sid` (UUID), and `exp`.
     - Generates a new session-bound CSRF token bound to `sid`.
     - Attaches the `admin_session` cookie (`HttpOnly=True`, `SameSite=Lax/None`, `Secure=True/False`).
     - Attaches the rotated `csrf_token` cookie.
  7. On failure: increments rate limiter failure count and returns `HTTP 401 Unauthorized` with a generic message.
- **Request Body (`LoginRequest`)**:
  ```json
  {
    "username": "nitesh",
    "password": "your_secure_password"
  }
  ```
- **Response `200 OK`**:
  ```json
  {
    "success": true,
    "message": "Authenticated successfully",
    "csrf_token": "rotated_bound_token"
  }
  ```

---

### 4.3 Check Authentication Status
- **Method & Path**: `GET /api/admin/auth/me`
- **Code Location**: [backend/app/api/v1/endpoints/auth.py](file:///d:/portfolio/backend/app/api/v1/endpoints/auth.py#L158-L176)
- **Authentication**: None (Reads session cookie if present)
- **How It Works**:
  - Validates the `admin_session` cookie signature.
  - If unauthenticated, returns `HTTP 200` with `authenticated: false` (intentionally avoids noisy `401` console errors during initial frontend application boot).
- **Frontend Caller**: `adminApi.getAuthStatus()` in [frontend/src/context/AuthContext.tsx](file:///d:/portfolio/frontend/src/context/AuthContext.tsx#L38-L52).
- **Response `200 OK`**:
  ```json
  {
    "authenticated": true,
    "username": "nitesh"
  }
  ```

---

### 4.4 Admin Logout
- **Method & Path**: `POST /api/admin/auth/logout`
- **Code Location**: [backend/app/api/v1/endpoints/auth.py](file:///d:/portfolio/backend/app/api/v1/endpoints/auth.py#L178-L196)
- **Authentication**: Requires valid session and CSRF token
- **How It Works**:
  1. Invalidates the session on the client by deleting both the `admin_session` and `csrf_token` cookies.
  2. Returns a success confirmation message.
- **Frontend Caller**: `adminApi.logout()` in [frontend/src/api/adminApi.ts](file:///d:/portfolio/frontend/src/api/adminApi.ts#L56-L62).
- **Response `200 OK`**:
  ```json
  {
    "success": true,
    "message": "Logged out successfully"
  }
  ```

---

## 5. Admin Telemetry & Account APIs (`/api/admin`)

### 5.1 Server Runtime Telemetry
- **Method & Path**: `GET /api/admin/stats`
- **Code Location**: [backend/app/api/v1/endpoints/admin.py](file:///d:/portfolio/backend/app/api/v1/endpoints/admin.py#L14-L52)
- **Authentication**: Required (`get_current_admin`)
- **How It Works**:
  1. Calculates server uptime in seconds: `time.time() - app.state.start_time`.
  2. Uses `psutil.Process()` to query process resident set size (`rss`) and virtual memory size (`vms`).
  3. Reports active security protections without leaking environment variables, secrets, or file system paths.
- **Response `200 OK` (`ServerStatsResponse`)**:
  ```json
  {
    "status": "online",
    "serverTime": "2026-11-23T11:55:00Z",
    "uptime": 14285.42,
    "pythonVersion": "3.12.0",
    "memoryUsage": {
      "rss": 54231040,
      "vms": 142385152
    },
    "features": {
      "rateLimiting": true,
      "timingSafeAuth": true,
      "httpOnlyCookies": true,
      "csrfProtection": true
    }
  }
  ```

---

### 5.2 Change Admin Password
- **Method & Path**: `POST /api/admin/account/change-password`
- **Code Location**: [backend/app/api/v1/endpoints/account.py](file:///d:/portfolio/backend/app/api/v1/endpoints/account.py#L14-L39)
- **Authentication**: Required (`get_current_admin` + session-bound CSRF)
- **How It Works**:
  1. Queries the `admin_users` table for the authenticated admin's username.
  2. Verifies `payload.current_password` against `user.password_hash` using Argon2id.
  3. Hashes `payload.new_password` with Argon2id.
  4. Records an audit log entry in the `audit_logs` table.
  5. Commits the transaction to PostgreSQL.
- **Request Body (`ChangePasswordSchema`)**:
  ```json
  {
    "current_password": "old_password_123",
    "new_password": "new_secure_password_456"
  }
  ```
- **Response `200 OK`**:
  ```json
  {
    "success": true,
    "message": "Admin password updated successfully."
  }
  ```

---

## 6. CMS Content Management APIs (`/api/admin/cms`)

All endpoints in this section require:
1. Valid session cookie (`admin_session`) verified via `get_current_admin`.
2. Valid session-bound CSRF token header (`X-CSRF-Token`) for state-changing operations (`POST`, `PUT`, `DELETE`).
3. State-changing operations automatically execute `log_action()` and trigger `_commit_and_publish()`.

---

### 6.1 CMS Overview & Metrics
- **Method & Path**: `GET /api/admin/cms/overview`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L124-L189)
- **How It Works**: Aggregates total and draft project counts, total skills, experiences, certifications, latest `ContentVersion`, latest 6 `AuditLog` records, and the latest `DeploymentJob`.
- **Response `200 OK` (`OverviewStatsResponseSchema`)**:
  ```json
  {
    "total_projects": 6,
    "published_projects": 5,
    "draft_projects": 1,
    "total_skills": 28,
    "total_experiences": 3,
    "total_certifications": 5,
    "last_content_version": 12,
    "latest_update": "2026-11-20T18:10:00Z",
    "latest_audit_logs": [ ... ],
    "latest_deployment": { ... }
  }
  ```

---

### 6.2 Projects Management

#### List Projects
- **Method & Path**: `GET /api/admin/cms/projects`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L192-L202)
- **Query Params**: `category` (optional filter).
- **How It Works**: Returns all project entries (both published and draft) ordered by `display_order.asc()`.

#### Create Project
- **Method & Path**: `POST /api/admin/cms/projects`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L204-L225)
- **Constraints Enforced**:
  - Uniqueness of `id` (slug).
  - **Featured Project Limit**: If `is_featured == True`, acquires PostgreSQL advisory lock `847291038` and verifies that the current count of featured projects is strictly less than 5.
- **Lifecycle**: Inserts record -> logs audit -> `_commit_and_publish()` compiles snapshot and triggers Cloudflare rebuild.
- **Request Body (`ProjectCreateSchema`)**:
  ```json
  {
    "id": "neural-search",
    "title": "Neural Search Engine",
    "category": "AI / ML",
    "short_description": "Dense vector semantic search engine.",
    "full_description": "Built using hybrid BM25 and ColBERT embeddings.",
    "technologies": ["Python", "FastAPI", "FAISS"],
    "image_url": "/images/projects/placeholder.svg",
    "alt_text": "Neural search architecture diagram",
    "github_url": "https://github.com/...",
    "live_url": "https://...",
    "is_featured": true,
    "is_published": true,
    "display_order": 1,
    "highlights": ["Sub-20ms search latency", "95% recall@10"]
  }
  ```

#### Get Project by Slug
- **Method & Path**: `GET /api/admin/cms/projects/{project_id}`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L227-L237)

#### Update Project
- **Method & Path**: `PUT /api/admin/cms/projects/{project_id}`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L239-L262)
- **How It Works**: Updates specified fields (`exclude_unset=True`). If changing from `is_featured: false` to `true`, invokes `_validate_featured_limit(db, target_project_id=project_id)`. Triggers `_commit_and_publish()`.

#### Delete Project
- **Method & Path**: `DELETE /api/admin/cms/projects/{project_id}`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L264-L278)

#### Reorder Projects
- **Method & Path**: `POST /api/admin/cms/projects/reorder`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L280-L296)
- **Request Body (`ReorderRequest`)**:
  ```json
  {
    "orders": [
      { "id": "carvalue-ai", "display_order": 1 },
      { "id": "documind", "display_order": 2 }
    ]
  }
  ```

---

### 6.3 Author Profile

#### Get Profile
- **Method & Path**: `GET /api/admin/cms/profile`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L299-L308)

#### Update Profile
- **Method & Path**: `PUT /api/admin/cms/profile`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L310-L330)
- **Request Body (`ProfileUpdateSchema`)**: Updates `name`, `role`, `headline`, `image_url`, `bio_paragraphs`, `technical_pillars`, `interests`, and `journey_milestones`. Triggers `_commit_and_publish()`.

---

### 6.4 Skills & Categories

#### List Skills with Categories
- **Method & Path**: `GET /api/admin/cms/skills`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L333-L343)
- **How It Works**: Queries `SkillCategory` and eager-loads child `Skill` records ordered by `display_order`.

#### Create Category
- **Method & Path**: `POST /api/admin/cms/categories`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L345-L360)
- **Request Body**: `{ "id": "cloud-infra", "title": "Cloud Infrastructure", "description": "...", "display_order": 5 }`

#### Create Skill
- **Method & Path**: `POST /api/admin/cms/skills`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L362-L377)
- **Request Body**: `{ "category_id": "cloud-infra", "name": "Kubernetes", "level": "Proficient", "display_order": 1 }`

#### Update Skill
- **Method & Path**: `PUT /api/admin/cms/skills/{skill_id}`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L379-L397)

#### Delete Skill
- **Method & Path**: `DELETE /api/admin/cms/skills/{skill_id}`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L399-L415)

---

### 6.5 Work Experience

- **List**: `GET /api/admin/cms/experiences` ([cms.py#L418](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L418))
- **Create**: `POST /api/admin/cms/experiences` ([cms.py#L426](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L426)) — Creates role, company, location, period, bullets, and tech stack.
- **Update**: `PUT /api/admin/cms/experiences/{exp_id}` ([cms.py#L443](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L443))
- **Delete**: `DELETE /api/admin/cms/experiences/{exp_id}` ([cms.py#L463](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L463))
- **Reorder**: `POST /api/admin/cms/experiences/reorder` ([cms.py#L479](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L479))

---

### 6.6 Academic Education

- **List**: `GET /api/admin/cms/educations` ([cms.py#L495](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L495))
- **Create**: `POST /api/admin/cms/educations` ([cms.py#L503](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L503)) — Creates degree, field, institution, period, grade, coursework details.
- **Update**: `PUT /api/admin/cms/educations/{edu_id}` ([cms.py#L516](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L516))
- **Delete**: `DELETE /api/admin/cms/educations/{edu_id}` ([cms.py#L536](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L536))

---

### 6.7 Certifications & Awards

- **List**: `GET /api/admin/cms/certifications` ([cms.py#L555](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L555))
- **Create**: `POST /api/admin/cms/certifications` ([cms.py#L563](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L563)) — Creates credential with type (`Award`, `Certification`, `Fellowship`, `Honor`).
- **Update**: `PUT /api/admin/cms/certifications/{cert_id}` ([cms.py#L580](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L580))
- **Delete**: `DELETE /api/admin/cms/certifications/{cert_id}` ([cms.py#L600](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L600))
- **Reorder**: `POST /api/admin/cms/certifications/reorder` ([cms.py#L616](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L616))

---

### 6.8 Social Links

- **List**: `GET /api/admin/cms/social-links` ([cms.py#L632](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L632))
- **Create**: `POST /api/admin/cms/social-links` ([cms.py#L640](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L640))
- **Update**: `PUT /api/admin/cms/social-links/{link_id}` ([cms.py#L653](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L653))
- **Delete**: `DELETE /api/admin/cms/social-links/{link_id}` ([cms.py#L673](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L673))
- **Reorder**: `POST /api/admin/cms/social-links/reorder` ([cms.py#L689](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L689))

---

### 6.9 Site Settings & Hero

#### Get Settings
- **Method & Path**: `GET /api/admin/cms/settings`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L705-L714)

#### Update Settings
- **Method & Path**: `PUT /api/admin/cms/settings`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L716-L751)
- **How It Works**: Updates headline, subtitle, availability status (`Available`, `Open to Work`, etc.), primary and secondary CTAs, showcase image, and key metric statistics array. Triggers `_commit_and_publish()`.

---

### 6.10 Deployment & Audit Logs

#### List Deployment Jobs
- **Method & Path**: `GET /api/admin/cms/deployments`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L754-L766)
- **Query Params**: `limit` (default: 10, max: 50).
- **How It Works**: Returns recent build triggers, versions, statuses (`PENDING`, `TRIGGERED`, `SUCCESS`, `FAILED`), and Cloudflare build error messages if any.

#### Manually Trigger Deployment
- **Method & Path**: `POST /api/admin/cms/deployments/trigger`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L768-L783)
- **Status Code**: `202 Accepted`
- **How It Works**: Bypasses the hash idempotency check (`force=True`), rebuilds the snapshot, logs a `TRIGGER` audit record, and initiates an immediate Cloudflare deploy hook execution.

#### List Audit Trail
- **Method & Path**: `GET /api/admin/cms/audit-logs`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L786-L798)
- **Query Params**: `limit` (default: 50, max: 100).
- **How It Works**: Returns chronological records of all admin actions (`CREATE`, `UPDATE`, `DELETE`, `REORDER`, `PUBLISH`) with actor username, timestamp, and metadata diff.

---

### 6.11 Media Asset Upload

- **Method & Path**: `POST /api/admin/cms/media/upload`
- **Code Location**: [backend/app/api/v1/endpoints/cms.py](file:///d:/portfolio/backend/app/api/v1/endpoints/cms.py#L801-L868)
- **Content-Type**: `multipart/form-data`
- **Form Fields**:
  - `file`: Raw image file binary (max 5 MB).
  - `folder`: Permitted folder name (`projects`, `profile`, `settings`).
- **Processing Flow**:
  1. Validates folder name against `ALLOWED_FOLDERS`.
  2. Reads file in 64 KB chunks, rejecting payloads exceeding 5 MB with `HTTP 413`.
  3. Validates file header magic bytes (PNG, JPEG, WEBP) or executes XML defused sanitization for SVGs.
  4. Generates a collision-resistant UUID filename: `{uuid4()}{ext}`.
  5. Uploads to Cloudflare R2 bucket (or local uploads directory in development).
  6. Records an audit log entry.
- **Response `201 Created` (`MediaUploadResponseSchema`)**:
  ```json
  {
    "url": "https://pub-xxxxxx.r2.dev/projects/3b8f1a2c.webp",
    "filename": "3b8f1a2c.webp",
    "content_type": "image/webp",
    "size_bytes": 184520,
    "storage_provider": "cloudflare_r2"
  }
  ```

---

## 7. Frontend Client Communication Architecture

The React frontend utilizes a centralized HTTP client in [frontend/src/api/client.ts](file:///d:/portfolio/frontend/src/api/client.ts#L26-L103) that wraps the browser `fetch` API:

1. **Automatic Base URL Resolution**: Prepends `import.meta.env.VITE_API_BASE_URL`. In development, this is left empty to leverage Vite's reverse proxy, avoiding cross-origin overhead.
2. **Credential Inclusion**: Always includes `credentials: 'include'` so that both `admin_session` (HttpOnly) and `csrf_token` cookies are automatically transmitted.
3. **Automated CSRF Token Injection**:
   - For state-changing methods (`POST`, `PUT`, `DELETE`), reads the token from document cookie `csrf_token` or memory cache.
   - If missing, it transparently fetches `/api/admin/auth/csrf` before dispatching the request.
   - Injects the token into the `X-CSRF-Token` header.
4. **Structured Error Normalization**: Catches HTTP errors and unrolls FastAPI Pydantic validation errors (`detail: [{loc, msg}]`) into human-readable strings displayed by the toast notification system.

---

## 8. Comprehensive API Index Table

| Method | Endpoint Path | Source File Location | Auth | CSRF | Description |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `GET` | `/health` | `backend/app/main.py:55` | No | No | Deployment health check probe |
| `GET` | `/api/portfolio/content` | `backend/app/api/v1/endpoints/portfolio.py:20` | No | No | Aggregated published portfolio snapshot |
| `GET` | `/api/admin/auth/csrf` | `backend/app/api/v1/endpoints/auth.py:38` | No | No | Issues / rotates CSRF tokens |
| `POST`| `/api/admin/auth/login` | `backend/app/api/v1/endpoints/auth.py:68` | Pre | Yes | Admin login with rate limiting & Argon2id |
| `GET` | `/api/admin/auth/me` | `backend/app/api/v1/endpoints/auth.py:159` | Session | No | Checks session validity without 401 error |
| `POST`| `/api/admin/auth/logout` | `backend/app/api/v1/endpoints/auth.py:179` | Session | Yes | Clears session and CSRF cookies |
| `GET` | `/api/admin/stats` | `backend/app/api/v1/endpoints/admin.py:15` | Session | No | Server uptime and memory telemetry |
| `POST`| `/api/admin/account/change-password` | `backend/app/api/v1/endpoints/account.py:15` | Session | Yes | Verifies current and hashes new password |
| `GET` | `/api/admin/cms/overview` | `backend/app/api/v1/endpoints/cms.py:125` | Session | No | Overview counts, latest job & audit logs |
| `GET` | `/api/admin/cms/projects` | `backend/app/api/v1/endpoints/cms.py:193` | Session | No | Lists all projects (published + draft) |
| `POST`| `/api/admin/cms/projects` | `backend/app/api/v1/endpoints/cms.py:205` | Session | Yes | Creates project (enforces 5 featured limit) |
| `GET` | `/api/admin/cms/projects/{id}` | `backend/app/api/v1/endpoints/cms.py:228` | Session | No | Retrieves single project by slug |
| `PUT` | `/api/admin/cms/projects/{id}` | `backend/app/api/v1/endpoints/cms.py:240` | Session | Yes | Updates project & compiles snapshot |
| `DELETE`| `/api/admin/cms/projects/{id}` | `backend/app/api/v1/endpoints/cms.py:265` | Session | Yes | Deletes project & compiles snapshot |
| `POST`| `/api/admin/cms/projects/reorder` | `backend/app/api/v1/endpoints/cms.py:281` | Session | Yes | Updates display order sequence |
| `GET` | `/api/admin/cms/profile` | `backend/app/api/v1/endpoints/cms.py:300` | Session | No | Retrieves author profile data |
| `PUT` | `/api/admin/cms/profile` | `backend/app/api/v1/endpoints/cms.py:311` | Session | Yes | Updates profile & compiles snapshot |
| `GET` | `/api/admin/cms/skills` | `backend/app/api/v1/endpoints/cms.py:334` | Session | No | Lists skill categories with skills |
| `POST`| `/api/admin/cms/categories` | `backend/app/api/v1/endpoints/cms.py:346` | Session | Yes | Creates new skill category domain |
| `POST`| `/api/admin/cms/skills` | `backend/app/api/v1/endpoints/cms.py:363` | Session | Yes | Adds skill item to a category |
| `PUT` | `/api/admin/cms/skills/{id}` | `backend/app/api/v1/endpoints/cms.py:380` | Session | Yes | Updates skill name or proficiency |
| `DELETE`| `/api/admin/cms/skills/{id}` | `backend/app/api/v1/endpoints/cms.py:400` | Session | Yes | Deletes skill from category |
| `GET` | `/api/admin/cms/experiences` | `backend/app/api/v1/endpoints/cms.py:419` | Session | No | Lists career experience records |
| `POST`| `/api/admin/cms/experiences` | `backend/app/api/v1/endpoints/cms.py:427` | Session | Yes | Creates career experience appointment |
| `PUT` | `/api/admin/cms/experiences/{id}`| `backend/app/api/v1/endpoints/cms.py:444` | Session | Yes | Updates experience record |
| `DELETE`| `/api/admin/cms/experiences/{id}`| `backend/app/api/v1/endpoints/cms.py:464` | Session | Yes | Deletes experience record |
| `POST`| `/api/admin/cms/experiences/reorder`| `backend/app/api/v1/endpoints/cms.py:480` | Session | Yes | Reorders career experiences |
| `GET` | `/api/admin/cms/educations` | `backend/app/api/v1/endpoints/cms.py:496` | Session | No | Lists education records |
| `POST`| `/api/admin/cms/educations` | `backend/app/api/v1/endpoints/cms.py:504` | Session | Yes | Creates academic degree record |
| `PUT` | `/api/admin/cms/educations/{id}` | `backend/app/api/v1/endpoints/cms.py:517` | Session | Yes | Updates academic degree record |
| `DELETE`| `/api/admin/cms/educations/{id}` | `backend/app/api/v1/endpoints/cms.py:537` | Session | Yes | Deletes academic degree record |
| `GET` | `/api/admin/cms/certifications` | `backend/app/api/v1/endpoints/cms.py:556` | Session | No | Lists certifications & awards |
| `POST`| `/api/admin/cms/certifications` | `backend/app/api/v1/endpoints/cms.py:564` | Session | Yes | Creates certification or award |
| `PUT` | `/api/admin/cms/certifications/{id}`| `backend/app/api/v1/endpoints/cms.py:581` | Session | Yes | Updates certification details |
| `DELETE`| `/api/admin/cms/certifications/{id}`| `backend/app/api/v1/endpoints/cms.py:601` | Session | Yes | Deletes certification record |
| `POST`| `/api/admin/cms/certifications/reorder`| `backend/app/api/v1/endpoints/cms.py:617` | Session | Yes | Reorders certifications list |
| `GET` | `/api/admin/cms/social-links` | `backend/app/api/v1/endpoints/cms.py:633` | Session | No | Lists social and public links |
| `POST`| `/api/admin/cms/social-links` | `backend/app/api/v1/endpoints/cms.py:641` | Session | Yes | Creates new social link channel |
| `PUT` | `/api/admin/cms/social-links/{id}`| `backend/app/api/v1/endpoints/cms.py:654` | Session | Yes | Updates social link platform or URL |
| `DELETE`| `/api/admin/cms/social-links/{id}`| `backend/app/api/v1/endpoints/cms.py:674` | Session | Yes | Deletes social link channel |
| `POST`| `/api/admin/cms/social-links/reorder`| `backend/app/api/v1/endpoints/cms.py:690` | Session | Yes | Reorders social links |
| `GET` | `/api/admin/cms/settings` | `backend/app/api/v1/endpoints/cms.py:706` | Session | No | Retrieves site hero & settings |
| `PUT` | `/api/admin/cms/settings` | `backend/app/api/v1/endpoints/cms.py:717` | Session | Yes | Updates headline, availability & stats |
| `GET` | `/api/admin/cms/deployments` | `backend/app/api/v1/endpoints/cms.py:755` | Session | No | Lists deployment job history |
| `POST`| `/api/admin/cms/deployments/trigger` | `backend/app/api/v1/endpoints/cms.py:769` | Session | Yes | Forces snapshot build & Cloudflare webhook |
| `GET` | `/api/admin/cms/audit-logs` | `backend/app/api/v1/endpoints/cms.py:787` | Session | No | Retrieves audit trail ledger |
| `POST`| `/api/admin/cms/media/upload` | `backend/app/api/v1/endpoints/cms.py:802` | Session | Yes | Uploads media to Cloudflare R2 |
