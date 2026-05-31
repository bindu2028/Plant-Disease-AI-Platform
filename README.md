


## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Environment Configuration](#environment-configuration)
  - [Docker (recommended)](#docker-recommended)
  - [Manual Setup](#manual-setup)
- [Dataset](#dataset)
- [ML Models](#ml-models)
- [API Reference](#api-reference)
- [Frontend](#frontend)
- [Mobile App](#mobile-app)
- [Testing](#testing)
- [Deployment Runbook](#deployment-runbook)
- [CI/CD Pipeline](#cicd-pipeline)
- [Contributing](#contributing)
- [License](#license)

---

## Architecture Overview

```
┌──────────────┐    ┌──────────────┐    ┌───────────────────┐
│  React SPA   │───▶│  Nginx       │───▶│  Flask REST API   │
│  (port 3000) │    │  (port 80)   │    │  (port 5000)      │
└──────────────┘    └──────────────┘    └──────┬────────────┘
                                               │
┌──────────────┐                        ┌──────▼────────────┐
│ Flutter App  │───────────────────────▶│  PostgreSQL 15    │
│  (mobile)    │                        │  (port 5432)      │
└──────────────┘                        └───────────────────┘
                                               │
                                        ┌──────▼────────────┐
                                        │  Redis 7          │
                                        │  (port 6379)      │
                                        └──────┬────────────┘
                                               │
                                ┌──────────────▼───────────────┐
                                │  Celery Workers + Beat       │
                                │  (async prediction tasks)    │
                                └──────────────────────────────┘
                                               │
                                ┌──────────────▼───────────────┐
                                │  TF Serving / CNN Models     │
                                │  (EfficientNetB0 + custom)   │
                                └──────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, React Router 6, Axios, Recharts, Framer Motion |
| **Backend** | Flask 2.3, Flask-JWT-Extended, Flask-SQLAlchemy, Flask-Migrate |
| **Database** | PostgreSQL 15 (prod), SQLite (dev) |
| **Cache / Broker** | Redis 7 |
| **Task Queue** | Celery 5.3, Celery Beat |
| **ML** | TensorFlow 2.14, EfficientNetB0 / MobileNetV2 / ResNet50V2 |
| **Mobile** | Flutter (Dart) |
| **Infra** | Docker Compose, Nginx, TensorFlow Serving, Flower |
| **CI/CD** | GitHub Actions |

## Project Structure

```
plant/
├── backend/                  # Flask REST API
│   ├── app.py                # Application factory
│   ├── config.py             # Configuration classes
│   ├── auth/                 # JWT authentication
│   ├── models/               # SQLAlchemy models (User, PredictionHistory)
│   ├── routes/               # API route blueprints
│   │   ├── auth_routes.py    # /auth/*
│   │   ├── prediction_routes.py  # /api/predict/*
│   │   └── task_routes.py    # /api/tasks/*
│   ├── tasks/                # Celery async tasks
│   ├── tests/                # pytest test suite
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/                 # React SPA
│   ├── src/
│   │   ├── App.js            # Router & route guards
│   │   ├── context/          # AuthContext (JWT state)
│   │   ├── services/         # Axios API client
│   │   ├── pages/            # Landing, Login, Register, Dashboard,
│   │   │                     # Scan, Results, History, Compounds, Profile
│   │   ├── components/       # Layout, Header, Sidebar
│   │   ├── hooks/            # useTheme
│   │   └── __tests__/        # Jest test suite
│   ├── package.json
│   └── Dockerfile
├── model/                    # ML training & inference
│   ├── train_model.py        # CNN training (3 architectures)
│   ├── predict.py            # DiseasePredictor class
│   └── compound_classifier/  # Compound classification sub-model
│       ├── train_compound_model.py
│       └── compound_database.json
├── mobile_app/               # Flutter cross-platform app
│   └── lib/
│       ├── main.dart
│       ├── screens/          # home, scan, result, history
│       ├── services/         # api_service.dart
│       └── utils/            # theme.dart
├── utils/
│   └── remedies.json         # Natural remedy database (5 categories)
├── dataset/                  # Image dataset (5 classes)
│   ├── Bacteria/
│   ├── Fungi/
│   ├── Healthy/
│   ├── Pests/
│   └── Virus/
├── nginx/                    # Reverse proxy config
├── docker-compose.yml        # 8 services
├── .env.example              # Environment template
├── .github/workflows/ci.yml  # CI/CD pipeline
└── README.md
```

## Getting Started

### Prerequisites

- **Docker Desktop** (recommended) — or install manually:
  - Python 3.10+
  - Node.js 18+
  - PostgreSQL 15+
  - Redis 7+
- Git

### Environment Configuration

```bash
# Copy template and edit values
cp .env.example .env
```

Key variables in `.env`:

| Variable | Description | Default |
|---|---|---|
| `JWT_SECRET_KEY` | Secret for signing JWTs | (change in production) |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://plant_user:plant_pass@localhost:5432/plant_db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `FLASK_ENV` | `development` or `production` | `development` |
| `MODEL_PATH` | Path to trained `.h5` model | `model/saved_models/best_model.h5` |

### Docker (recommended)

```bash
# Start all core services (frontend, backend, celery, postgres, redis, tf-serving)
docker-compose up --build

# Include Nginx (production profile)
docker-compose --profile production up --build

# Include Flower monitoring
docker-compose --profile monitoring up --build

# Stop everything
docker-compose down

# Reset volumes (wipe database)
docker-compose down -v
```

**Service ports:**

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://192.168.1.6:5000 |
| TF Serving REST | http://localhost:8501 |
| Flower (monitoring) | http://localhost:5555 |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

## Deployment Runbook

Use the staged rollout path below:

1. Deploy and validate staging
2. Lock API contract behavior
3. Promote to production

Commands:

```bash
# Staging
npm run deploy:staging

# Production
npm run deploy:production
```

Required env files:

- `.env.staging` from `.env.staging.example`
- `.env.production` from `.env.production.example`

Observability endpoints:

- Liveness: `GET /health`
- Readiness: `GET /health/ready`
- Metrics: `GET /metrics`
- Contract source: `GET /api/contracts`

Detailed procedure: see `DEPLOYMENT.md`.

### Manual Setup

#### Backend

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt

# Run migrations
flask db upgrade

# Start dev server
flask run
```

#### Frontend

```bash
cd frontend
npm install --force
npm start          # development at :3000
npm run build      # production build
```

#### Celery (requires Redis running)

```bash
cd backend
celery -A tasks.celery worker --loglevel=info
celery -A tasks.celery beat --loglevel=info    # in separate terminal
```

## Dataset

The image dataset contains **5 classes** corresponding to folder names:

| Class | Folder | Description |
|---|---|---|
| Bacteria | `dataset/Bacteria/` | Bacterial infections (spots, blight) |
| Fungi | `dataset/Fungi/` | Fungal diseases (mildew, rust, rot) |
| Healthy | `dataset/Healthy/` | Healthy plant images |
| Pests | `dataset/Pests/` | Insect / pest damage |
| Virus | `dataset/Virus/` | Viral infections (mosaic, leaf curl) |

Images are loaded via `tf.keras.preprocessing.image.ImageDataGenerator` with `flow_from_directory`, which reads class names from folder names.

## ML Models

### Disease Detection CNN

Three architectures are supported (configured in `model/train_model.py`):

1. **EfficientNetB0** (default) — best accuracy-to-size ratio
2. **MobileNetV2** — optimized for mobile/edge deployment
3. **ResNet50V2** — highest capacity, most parameters

Training configuration:

```python
CONFIG = {
    'image_size': (224, 224),
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'classes': ['Bacteria', 'Fungi', 'Healthy', 'Pests', 'Virus'],
}
```

```bash
# Train model
cd model
python train_model.py --data_dir ../dataset --model_type efficientnet --epochs 50
```

The trained model is saved to `model/saved_models/best_model.h5` with a companion `class_labels.json`.

### Compound Classifier

Classifies natural compounds by source organism (plant, fungi, bacteria, virus). Trained separately:

```bash
cd model/compound_classifier
python train_compound_model.py
```

## API Reference

### Authentication

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/auth/register` | POST | — | Register new user |
| `/auth/login` | POST | — | Login, get JWT tokens |
| `/auth/logout` | POST | Bearer | Invalidate token |
| `/auth/refresh` | POST | Bearer (refresh) | Get new access token |
| `/auth/profile` | GET | Bearer | Get current user profile |
| `/auth/profile` | PUT | Bearer | Update profile |

#### Register

```json
POST /auth/register
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "securepassword"
}
→ 201 { "access_token": "...", "refresh_token": "...", "user": {...} }
```

#### Login

```json
POST /auth/login
{
  "email": "alice@example.com",
  "password": "securepassword"
}
→ 200 { "access_token": "...", "refresh_token": "...", "user": {...} }
```

### Prediction

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/predict/disease` | POST | Bearer | Synchronous disease prediction |
| `/api/predict/disease/async` | POST | Bearer | Async prediction (returns task ID) |
| `/api/predict/compound` | POST | Bearer | Compound classification |
| `/api/predict/history` | GET | Bearer | User prediction history |
| `/api/predict/result/<id>` | GET | Bearer | Single prediction result |

#### Predict Disease

```bash
curl -X POST http://192.168.1.6:5000/api/predict/disease \
  -H "Authorization: Bearer <token>" \
  -F "image=@leaf_photo.jpg"
```

Response:

```json
{
  "prediction": {
    "predicted_class": "Bacteria",
    "confidence": 0.94,
    "category": "bacteria",
    "is_healthy": false,
    "all_predictions": {
      "Bacteria": 0.94,
      "Fungi": 0.03,
      "Healthy": 0.01,
      "Pests": 0.01,
      "Virus": 0.01
    },
    "treatments": {...},
    "remedies": [...]
  }
}
```

### Tasks (Celery)

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/tasks/<id>/status` | GET | Bearer | Get async task status |
| `/api/tasks/<id>/result` | GET | Bearer | Get async task result |
| `/api/tasks/<id>/cancel` | POST | Bearer | Cancel running task |

### Health

```
GET /health → { "status": "healthy", "service": "Plant Disease Detection API", "version": "1.0.0" }
```

## Frontend

React 18 SPA with 10 pages:

| Page | Route | Description |
|---|---|---|
| Landing | `/` | Public marketing page |
| Login | `/login` | Email/password sign-in |
| Register | `/register` | Account creation |
| Dashboard | `/dashboard` | Overview stats & recent scans |
| Scan | `/scan` | Upload image for prediction |
| Results | `/results/:id` | Detailed prediction result |
| History | `/history` | Paginated prediction history |
| Compounds | `/compounds` | Natural compound database browser |
| Profile | `/profile` | User settings |
| 404 | `*` | Not found page |

Features: dark/light theme, responsive layout, drag-and-drop upload, animated charts (Recharts), toast notifications.

## Mobile App

Cross-platform Flutter app in `mobile_app/`:

```bash
cd mobile_app
flutter pub get
flutter run            # debug on connected device/emulator
flutter build apk      # Android release
flutter build ios      # iOS release
```

Screens: Home, Scan (camera + gallery), Result, History.

## Testing

### Backend (pytest)

```bash
cd backend
pip install pytest pytest-cov
pytest -v                          # run all tests
pytest -v --tb=short               # short tracebacks
pytest -v --cov=. --cov-report=term-missing   # with coverage
```

Test files:

| File | Coverage |
|---|---|
| `tests/test_models.py` | User & PredictionHistory ORM models |
| `tests/test_auth_routes.py` | Registration, login, JWT, profile |
| `tests/test_prediction_routes.py` | Disease/compound prediction, history |
| `tests/test_api.py` | Health check, CORS, error handling, config |

### Frontend (Jest + React Testing Library)

```bash
cd frontend
npm test                     # watch mode
npm test -- --coverage       # with coverage report
npm test -- --watchAll=false # single CI run
```

Test files:

| File | Coverage |
|---|---|
| `src/App.test.js` | Routing, auth guards, public/protected routes |
| `src/__tests__/AuthContext.test.js` | Login, register, logout, token storage |
| `src/__tests__/Login.test.js` | Form submission, error handling, navigation |
| `src/__tests__/Landing.test.js` | Brand rendering, stats, features |
| `src/__tests__/NotFound.test.js` | 404 display, home link |
| `src/__tests__/api.test.js` | Service mocks, prediction & task APIs |

## CI/CD Pipeline

GitHub Actions workflow in `.github/workflows/ci.yml`:

- **Triggers:** push/PR to `main` and `develop`
- **Backend job:** Python 3.10, PostgreSQL service, pytest + coverage
- **Frontend job:** Node 18, npm install, lint, Jest tests, production build
- **Docker job:** builds all images, validates compose config
- **Deploy job:** (manual / on main merge) — placeholder for your deployment target

```bash
# Run locally with act (optional)
act -j backend-test
act -j frontend-test
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes and add tests
4. Run tests: `pytest -v` and `npm test`
5. Commit: `git commit -m "feat: add my feature"`
6. Push and open a Pull Request

## License



