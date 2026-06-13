# AccrediFlow — Deployment Guide
**Version:** 1.0 | **Date:** 2026-06-03

---

## 1. Quick Start (Development)

### Prerequisites
- Python 3.11+ 
- Node.js 18+
- MongoDB 6.0+
- Redis 7+

### Backend
```bash
cd backend
cp ../.env.example .env          # Edit your values
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# API docs: http://localhost:8000/api/docs
```

### Frontend
```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
# App: http://localhost:3000
```

### Celery Worker (separate terminal)
```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

### Celery Beat (scheduled tasks)
```bash
cd backend
celery -A app.workers.celery_app beat --loglevel=info
```

---

## 2. Docker Compose (Recommended)

### Development
```bash
cp .env.example .env    # Fill all values
docker-compose up -d
```
Services: MongoDB :27017, Redis :6379, Backend :8000, Frontend :3000, Flower :5555

### Production
```bash
cp .env.example .env.prod    # Fill production values
# Add SSL certificates to nginx/ssl/cert.pem and nginx/ssl/key.pem
docker-compose -f docker-compose.prod.yml up -d
```

---

## 3. Environment Variables Reference

### Critical (must set in production)
| Variable | Description | Example |
|---|---|---|
| `APP_SECRET_KEY` | 32+ char random string | `openssl rand -hex 32` |
| `JWT_SECRET_KEY` | 32+ char random string | `openssl rand -hex 32` |
| `MONGODB_URL` | MongoDB connection string | `mongodb://user:pass@host:27017` |
| `REDIS_URL` | Redis URL | `redis://:password@host:6379/0` |
| `SMTP_HOST` | Email server | `smtp.gmail.com` |
| `SMTP_USERNAME` | Email address | `noreply@college.edu` |
| `SMTP_PASSWORD` | App password | (from email provider) |
| `FRONTEND_URL` | Public URL | `https://feedback.college.edu` |

### Optional
| Variable | Default | Description |
|---|---|---|
| `AI_PROVIDER` | `disabled` | `openai` or `gemini` |
| `OPENAI_API_KEY` | — | For AI insights |
| `LOG_LEVEL` | `INFO` | `DEBUG`/`INFO`/`WARNING` |

---

## 4. Production Checklist

### Security
- [ ] Change all default passwords in `.env.prod`
- [ ] Generate strong `APP_SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Configure SSL certificates in `nginx/ssl/`
- [ ] Enable `APP_ENV=production` (disables API docs)
- [ ] Set `ALLOWED_ORIGINS` to your actual domain
- [ ] Enable MongoDB authentication
- [ ] Set Redis `requirepass`
- [ ] Review CORS settings

### Performance
- [ ] Set MongoDB `wiredTigerCacheSizeGB` ≥ 2 for production
- [ ] Allocate Redis `maxmemory` ≥ 512mb
- [ ] Set `CELERY_WORKER_CONCURRENCY` to CPU count × 2
- [ ] Enable Nginx `gzip` compression (already in nginx.prod.conf)
- [ ] Set Gunicorn workers to CPU × 2 + 1

### Data & Backup
- [ ] Configure MongoDB replica set (for high availability)
- [ ] Set up daily backup with `scripts/backup.sh`
- [ ] Test backup restore procedure

---

## 5. MongoDB Indexes (run once after first deployment)

```javascript
// Connect to MongoDB and run:
use accredflow

db.feedback_campaigns.createIndex({"department_id":1,"academic_year":1,"status":1})
db.feedback_campaigns.createIndex({"subject_id":1,"academic_year":1})
db.feedback_tokens.createIndex({"token":1},{unique:true})
db.feedback_tokens.createIndex({"campaign_id":1,"status":1})
db.feedback_tokens.createIndex({"expires_at":1})
db.feedback_responses.createIndex({"campaign_id":1,"submitted_at":-1})
db.feedback_responses.createIndex({"token_id":1},{unique:true})
db.attainment_records.createIndex({"program_id":1,"academic_year":1})
db.users.createIndex({"email":1},{unique:true})
```

---

## 6. First-Time Setup

After deployment, seed the system via the API:

```bash
# 1. Create Super Admin
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@college.edu","password":"Admin@123","full_name":"System Admin","role":"super_admin","institution_id":"INST001"}'

# 2. Login and get token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d '{"email":"admin@college.edu","password":"Admin@123"}'

# 3. Create Department, Program, POs, Subjects, COs via API
# Refer to Swagger at http://localhost:8000/api/docs
```

---

## 7. Monitoring

- **Celery tasks:** http://localhost:5555 (Flower dashboard)
- **API health:** http://localhost:8000/health
- **MongoDB:** Use MongoDB Compass or `mongosh`
- **Logs:** `docker-compose logs -f backend`

---

## 8. Updating

```bash
git pull
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d --no-deps backend celery_worker celery_beat frontend
```

---

*AccrediFlow v1.0 — NBA/NAAC Ready*
