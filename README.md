# KisanLens Edge

**An offline-first, AI-powered paddy disease diagnosis platform for farmers in Odisha.**

KisanLens Edge is designed to help farmers identify common paddy diseases using a photograph of a rice leaf. The long-term goal is to perform diagnosis directly on the farmer's device, provide curated agricultural guidance in Odia and English, and synchronize anonymized observations when internet connectivity becomes available.

The project prioritizes offline usability, accessibility, privacy, and reliable agricultural information.

---

## 1. Problem Statement

Farmers in rural Odisha frequently experience unreliable internet connectivity. Many agricultural advisory applications depend on cloud services and do not adequately support local-language users.

KisanLens Edge aims to address these challenges through:

- On-device paddy disease diagnosis.
- Odia-first agricultural guidance.
- Offline access to essential functionality.
- Local storage of farmer observations.
- Synchronization when connectivity returns.
- Regional disease monitoring for agriculture officers.

## 2. Project Objectives

1. Identify common paddy diseases from leaf photographs.
2. Provide confidence-based predictions rather than forcing uncertain diagnoses.
3. Display curated, expert-reviewed agricultural guidance in Odia and English.
4. Support offline diagnosis and observation history.
5. Synchronize anonymized observations when online.
6. Provide agriculture officers with regional disease insights.

## 3. Technology Stack

| Layer                          | Technology                           |
| ------------------------------ | ------------------------------------ |
| Frontend                       | React, TypeScript                    |
| Build Tool                     | Vite                                 |
| Styling                        | Tailwind CSS v4                      |
| Backend                        | Node.js, Express 5, TypeScript       |
| Validation                     | Zod                                  |
| Security                       | Helmet, CORS                         |
| Logging                        | Pino HTTP                            |
| Frontend Testing               | Vitest, React Testing Library, jsdom |
| Backend Testing                | Vitest, Supertest                    |
| Code Quality                   | ESLint 9, Prettier                   |
| CI                             | GitHub Actions                       |
| Planned On-device ML           | ONNX Runtime Web                     |
| Planned Local Storage          | IndexedDB, Dexie                     |
| Planned Synchronization        | Yjs                                  |
| Planned Database               | MongoDB                              |
| Planned Officer Authentication | JWT                                  |

Technologies marked as planned are not yet implemented.

## 4. Current Development Status

### Implemented

- [x] Monorepo initialized with client, server, and ML directories.
- [x] React + TypeScript + Vite frontend.
- [x] Tailwind CSS v4 configuration.
- [x] ESLint and Prettier.
- [x] Frontend Vitest and React Testing Library.
- [x] Express + TypeScript backend.
- [x] Environment variable validation using Zod.
- [x] Helmet security middleware.
- [x] CORS configuration.
- [x] Centralized error handling.
- [x] API health endpoint.
- [x] Backend Supertest integration tests.
- [x] GitHub Actions CI workflow.
- [x] Git and environment-file configuration.

### In Progress / Planned

- [ ] Dataset selection and licence verification.
- [ ] Paddy disease classification model.
- [ ] Model evaluation on field-style photographs.
- [ ] ONNX export and quantization.
- [ ] Installable Progressive Web App.
- [ ] Service worker and offline caching.
- [ ] Camera-based disease diagnosis.
- [ ] IndexedDB observation storage.
- [ ] Diagnosis history.
- [ ] Background synchronization.
- [ ] Officer authentication and dashboard.
- [ ] Regional disease heatmap.
- [ ] Production deployment.

**Important:** The current application is a development foundation. End-to-end disease diagnosis and offline PWA functionality are not yet available.

## 5. Repository Structure

```text
KisanLens/
│
├── client/
│   ├── public/
│   └── src/
│       ├── app/
│       │   ├── App.tsx
│       │   ├── App.test.tsx
│       │   └── globals.css
│       ├── test/
│       └── main.tsx
│
├── server/
│   ├── src/
│   │   ├── config/
│   │   │   └── env.ts
│   │   ├── middleware/
│   │   │   └── error-handler.ts
│   │   ├── routes/
│   │   │   └── health.routes.ts
│   │   ├── app.ts
│   │   └── server.ts
│   ├── tests/
│   │   └── app.test.ts
│   ├── .env.example
│   └── vitest.config.ts
│
├── ml/
│   ├── training/
│   ├── eval/
│   └── export/
│
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── DESIGN.md
│   ├── RULES.md
│   ├── TASKS.md
│   └── TEST_PLAN.md
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── eslint.config.mjs
├── .prettierrc.json
├── .gitignore
├── package.json
├── package-lock.json
└── README.md
```

## 6. Prerequisites

Install the following before running the project:

- Node.js 22 or a compatible supported version.
- npm.
- Git.

## 7. Getting Started

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd KisanLens
```

### Step 2: Install dependencies

Run from the project root:

```bash
npm install
```

### Step 3: Configure backend environment

Create the local environment file:

```bash
cp server/.env.example server/.env
```

Default backend configuration:

```env
NODE_ENV=development
PORT=5000
CLIENT_ORIGIN=http://localhost:5173
```

The server currently does not require a MongoDB connection to run its health endpoint.

### Step 4: Start the backend

Open a terminal at the project root:

```bash
npm run dev:server
```

Backend URL:

```text
http://localhost:5000
```

Health endpoint:

```text
http://localhost:5000/api/v1/health
```

### Step 5: Start the frontend

Open another terminal at the project root:

```bash
npm run dev:client
```

Frontend URL:

```text
http://localhost:5173
```

## 8. Available Commands

Run all commands from the repository root.

### Development

| Command              | Description                       |
| -------------------- | --------------------------------- |
| `npm run dev:client` | Start frontend development server |
| `npm run dev:server` | Start backend development server  |

### Testing

| Command               | Description                    |
| --------------------- | ------------------------------ |
| `npm test`            | Run frontend and backend tests |
| `npm run test:client` | Run frontend tests             |
| `npm run test:server` | Run backend tests              |

### Code Quality

| Command                | Description                             |
| ---------------------- | --------------------------------------- |
| `npm run lint`         | Run ESLint                              |
| `npm run lint:fix`     | Automatically fix supported lint issues |
| `npm run format`       | Format project files                    |
| `npm run format:check` | Verify formatting                       |

### TypeScript Validation

```bash
npm run typecheck --workspace=client
npm run typecheck --workspace=server
```

### Production Builds

```bash
npm run build --workspace=client
npm run build --workspace=server
```

## 9. Continuous Integration

GitHub Actions is configured in:

```text
.github/workflows/ci.yml
```

The workflow runs on:

- Pushes to `main`.
- Pull requests targeting `main`.
- Manual workflow dispatch.

The CI pipeline performs:

1. Dependency installation using `npm ci`.
2. Prettier formatting verification.
3. ESLint validation.
4. Frontend TypeScript validation.
5. Backend TypeScript validation.
6. Frontend production build.
7. Backend production build.
8. Frontend tests.
9. Backend tests.

## 10. Architecture and Development Principles

### Offline-First Design

The final diagnosis workflow must not depend on an internet connection. The model and required advisory content will be available locally.

### On-Device Machine Learning

The planned ML pipeline will train and evaluate a lightweight paddy disease classifier and export it to ONNX format for browser-based inference.

### Confidence-Based Diagnosis

Every prediction must include a confidence score. Low-confidence predictions must direct the farmer to consult an agriculture officer rather than present an uncertain result as a confirmed diagnosis.

### Curated Agricultural Guidance

Disease-specific guidance will be maintained as reviewed Odia and English content. Runtime LLM-generated agricultural advice is outside the project scope.

### Privacy

- Farmers should be able to use the application without creating an account.
- Observations should use anonymous device identifiers.
- Precise GPS coordinates and unnecessary personal information must not be collected.
- Image metadata must be removed before uploads.

## 11. Project Documentation

| Document                             | Purpose                                     |
| ------------------------------------ | ------------------------------------------- |
| [PRD](docs/PRD.md)                   | Product requirements and objectives         |
| [Architecture](docs/ARCHITECTURE.md) | System architecture and technical decisions |
| [Design](docs/DESIGN.md)             | UI design system and UX requirements        |
| [Development Rules](docs/RULES.md)   | Coding, privacy, and development standards  |
| [Tasks](docs/TASKS.md)               | Development roadmap and task tracking       |
| [Test Plan](docs/TEST_PLAN.md)       | Functional and quality verification         |

## 12. Model Evaluation and Accuracy

The project will report model performance using a fixed held-out evaluation dataset.

Evaluation should include:

- Overall classification accuracy.
- Per-class precision, recall, and F1-score.
- Confusion matrix.
- Separate evaluation on field-style photographs.
- Model size after ONNX quantization.
- Inference time on representative Android devices.

The target model size is under 15 MB.

**No model accuracy is claimed at this stage.** Results will be added only after actual model training and evaluation.

## 13. Development Roadmap

| Phase   | Description                                  | Status                   |
| ------- | -------------------------------------------- | ------------------------ |
| Phase 1 | Project setup and development infrastructure | Essential setup complete |
| Phase 2 | ML model development and evaluation          | Pending                  |
| Phase 3 | PWA shell and offline support                | Pending                  |
| Phase 4 | On-device disease diagnosis                  | Pending                  |
| Phase 5 | Local storage and diagnosis history          | Pending                  |
| Phase 6 | Offline synchronization                      | Pending                  |
| Phase 7 | Agriculture officer dashboard                | Pending                  |
| Phase 8 | Testing and hardening                        | Pending                  |
| Phase 9 | Deployment                                   | Pending                  |

## 14. Contribution Guidelines

- Follow the development standards in `docs/RULES.md`.
- Keep commits focused and descriptive.
- Write tests for new features and API routes.
- Run linting, formatting, typechecks, builds, and tests before committing.
- Never commit secrets, credentials, or local environment files.
- Verify dataset licences before using or distributing training data.

---

**KisanLens Edge — Making paddy disease diagnosis more accessible, reliable, and usable offline for farmers in Odisha.**
