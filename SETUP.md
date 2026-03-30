# Quick Start Guide - PostgreSQL & DBMS Setup

## Prerequisites

Before starting, you need:
1. Python 3.7+
2. PostgreSQL 10+ installed and running
3. Git (optional, for version control)

---

## ⚡ Quick Setup (Windows)

### 1. Install PostgreSQL
- Download from: https://www.postgresql.org/download/windows/
- Run installer, note the password you set for `postgres` user
- Ensure PostgreSQL service is running

### 2. Create Database
Open Command Prompt and run:
```cmd
psql -U postgres
```
Enter your password. Then type:
```sql
CREATE DATABASE attendance_tracker;
\q
```

### 3. Install Python Dependencies
```cmd
cd attendance_tracker
pip install -r requirements.txt
```

### 4. Configure .env File
Edit `.env` file and update DATABASE_URL:
```
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/attendance_tracker
```

Replace `your_password` with the password you set during PostgreSQL installation.

### 5. Run Application
```cmd
python app.py
```

Visit: **http://localhost:5000**

---

## ⚡ Quick Setup (macOS)

### 1. Install PostgreSQL
```bash
brew install postgresql@14
brew services start postgresql@14
```

### 2. Create Database
```bash
createdb attendance_tracker
```

### 3. Install Python Dependencies
```bash
cd attendance_tracker
pip install -r requirements.txt
```

### 4. Configure .env File
Edit `.env`:
```
DATABASE_URL=postgresql://username:password@localhost:5432/attendance_tracker
```

For default setup (no password):
```
DATABASE_URL=postgresql://localhost/attendance_tracker
```

### 5. Run Application
```bash
python app.py
```

Visit: **http://localhost:5000**

---

## ⚡ Quick Setup (Linux - Ubuntu/Debian)

### 1. Install PostgreSQL
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### 2. Create Database
```bash
sudo -u postgres createdb attendance_tracker
```

### 3. Install Python Dependencies
```bash
cd attendance_tracker
pip install -r requirements.txt
```

### 4. Configure .env File
Edit `.env`:
```
DATABASE_URL=postgresql://postgres@localhost/attendance_tracker
```

### 5. Run Application
```bash
python app.py
```

Visit: **http://localhost:5000**

---

## Optional: Install Tesseract OCR

For PDF and image calendar support:

**Windows:**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer, install to default location

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

---

## Testing the Installation

### Test 1: Database Connection
```python
python
import psycopg2
conn = psycopg2.connect("dbname=attendance_tracker user=postgres password=your_password")
print("Database connected!")
conn.close()
```

### Test 2: Run Application
```bash
python app.py
# Should see output like:
# WARNING in app.run(): This is a development server. 
# Running on http://127.0.0.1:5000
```

### Test 3: Access Web Interface
- Open browser to: http://localhost:5000
- You should see login page

---

## First Use Steps

1. **Register** with your college name
2. **Create a Semester** (e.g., "Spring 2024")
3. **Upload Timetable** (CSV file)
4. **Upload Calendar** (CSV/PDF/Image)
5. **Calculate Attendance**

---

## Common Issues & Solutions

### Issue: "Could not translate host name 'localhost' to address"
**Solution:** Ensure PostgreSQL is running
```bash
# Windows
net start postgresql-x64-14

# macOS
brew services start postgresql@14

# Linux
sudo systemctl start postgresql
```

### Issue: "Password authentication failed"
**Solution:** Check `.env` DATABASE_URL has correct credentials
```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/attendance_tracker
```

### Issue: "Port 5000 already in use"
**Solution:** Find and kill the process
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID [PID] /F

# macOS
lsof -i :5000
kill -9 [PID]

# Linux
sudo lsof -i :5000
sudo kill -9 [PID]
```

### Issue: "No module named 'psycopg2'"
**Solution:** 
```bash
pip uninstall psycopg2-binary
pip install psycopg2-binary
```

---

## Database Backup & Restore

### Backup
```bash
pg_dump attendance_tracker > backup.sql
```

### Restore
```bash
psql attendance_tracker < backup.sql
```

---

## Environment Variables

Create `.env` file in project root:
```env
# Flask Settings
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/attendance_tracker
```

---

## Troubleshooting Database

### Check if PostgreSQL is running
```bash
psql --version
```

### Connect to database manually
```bash
psql attendance_tracker
```

### List all databases
```bash
\l
```

### View all tables
```sql
\dt
```

### Check tables
```sql
SELECT * FROM users;
SELECT * FROM colleges;
SELECT * FROM semesters;
```

---

## Next Steps

After setup is complete:
1. Create an account
2. Explore the application
3. Upload sample timetable and calendar
4. Calculate your attendance metrics

For more detailed documentation, see **README.md**

---

Created: March 29, 2026  
Support: Refer to README.md for comprehensive documentation
