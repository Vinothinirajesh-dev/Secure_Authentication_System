# 🔐 Secure Authentication System

A secure authentication system built with Python, Flask, PyJWT, and bcrypt that allows users to register, login, and manage sessions securely using JWT tokens and encrypted passwords.

---

## 🚀 Features

- 👤 User Registration with encrypted passwords
- 🔑 JWT-based Login Authentication
- 🔄 Access Token & Refresh Token system
- 🛡️ bcrypt Password Hashing (cost factor 12)
- 🗄️ PostgreSQL Database for user storage
- 🔒 Protected API routes with token verification
- ✅ Input validation and error handling
- 🧪 Automated test suite with pytest

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Web framework for REST API |
| PyJWT | JWT token generation & verification |
| bcrypt | Password hashing & encryption |
| PostgreSQL | Relational database |
| Flask-SQLAlchemy | ORM for database management |
| Flask-CORS | Cross-Origin Resource Sharing |
| python-dotenv | Environment variable management |

---

## 📁 Project Structure

```
Secure_Authentication_System/
│
├── app.py              # Main Flask application & API routes
├── auth.py             # bcrypt hashing + JWT tokens + decorators
├── database.py         # SQLAlchemy User model
├── schema.sql          # PostgreSQL database schema
├── tests.py            # pytest test suite
├── requirements.txt    # Python dependencies
├── .gitignore          # Git ignore file
└── templates/
    └── index.html      # Frontend UI
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/Vinothinirajesh-dev/Secure_Authentication_System.git
cd Secure_Authentication_System
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install required libraries
```bash
pip install -r requirements.txt
```

### 4. Set up PostgreSQL database
```bash
psql -U postgres -c "CREATE DATABASE auth_db;"
psql -U postgres -d auth_db -f schema.sql
```

### 5. Configure environment variables
Create a `.env` file in the project folder and add:
```
SECRET_KEY=your-long-random-secret-key
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/auth_db
FLASK_ENV=development
FLASK_DEBUG=1
```

### 6. Run the application
```bash
python app.py
```

### 7. Open in browser
```
http://127.0.0.1:5000
```

---

## 🔌 API Endpoints

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/register` | ❌ | Register new user |
| POST | `/api/login` | ❌ | Login & get JWT tokens |
| POST | `/api/refresh` | ✅ | Rotate token pair |
| GET | `/api/profile` | ✅ | Get user profile |
| PUT | `/api/profile` | ✅ | Update profile |
| POST | `/api/change-password` | ✅ | Change password |
| POST | `/api/logout` | ✅ | Logout user |

---

## 🔒 Security Features

- **bcrypt Hashing** — Passwords are never stored as plain text
- **JWT Tokens** — Stateless authentication with signed tokens
- **Access Token** — Expires in 15 minutes for security
- **Refresh Token** — Expires in 7 days for session management
- **SQL Injection Prevention** — SQLAlchemy ORM, no raw queries
- **Input Validation** — All user inputs are validated

---

## 🧪 Running Tests

```bash
python -m pytest tests.py -v
```

---

## 👨‍💻 Author

**Vinothini Rajesh**

---

## 🙏 Acknowledgements

- [Flask](https://flask.palletsprojects.com/) for the web framework
- [PyJWT](https://pyjwt.readthedocs.io/) for JWT authentication
- [bcrypt](https://pypi.org/project/bcrypt/) for password hashing
- [PostgreSQL](https://www.postgresql.org/) for the database
- Codec Technologies for the internship opportunity
