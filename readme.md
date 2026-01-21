# 📇 CRM System - Professional Contact Management

Enterprise-grade Customer Relationship Management System built with Streamlit, SQLAlchemy, and modern Python best practices.

## 🚀 Features

- ✅ **Contact Management** - Create, Read, Update, Delete contacts
- ✅ **Input Validation** - Professional form validation with real-time feedback
- ✅ **Database Persistence** - SQLAlchemy ORM with PostgreSQL/SQLite support
- ✅ **Clean Architecture** - Layered architecture (UI → Service → Repository → Database)
- ✅ **Error Handling** - Comprehensive exception handling and user-friendly error messages
- ✅ **Logging** - Structured logging for debugging and monitoring
- ✅ **Type Safety** - Full type hints for better IDE support
- ✅ **Professional UI** - Custom CSS styling with Material Design principles

## 📋 Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)

## 🛠️ Installation

### Prerequisites

- Python 3.11+
- pip
- (Optional) PostgreSQL for production

### Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/crm-system.git
cd crm-system
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your preferred editor
```

5. **Initialize database**
```bash
# For SQLite (Development)
mkdir -p data
python -c "from src.database.connection import DatabaseConnection; DatabaseConnection.initialize()"

# For PostgreSQL (Production)
# Create database first, then run:
alembic upgrade head
```

6. **Run the application**
```bash
streamlit run app.py
```

7. **Open in browser**
```
http://localhost:8501
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file from `.env.example`:
```bash
# Database (SQLite for Development)
DATABASE_URL=sqlite:///data/contacts.db

# Or PostgreSQL for Production
# DATABASE_URL=postgresql://user:password@localhost:5432/contacts_db

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### Streamlit Configuration

Edit `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#2196F3"  # Material Blue
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F5F5F5"
textColor = "#262730"
font = "sans serif"

[server]
port = 8501
headless = true
```

## 📖 Usage

### Adding a Contact

1. Navigate to "Kontakte" page
2. Fill in Name and Phone Number
3. Click "➕ Hinzufügen"
4. Contact is validated and saved

### Searching Contacts

1. Use the search box to filter by name or phone
2. Results update in real-time

### Deleting a Contact

1. Click 🗑️ button next to contact
2. Confirm deletion in dialog
3. Contact is removed from database

## 📁 Project Structure
```
projekt/
├── .streamlit/
│   └── config.toml              # Streamlit configuration
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── contact.py           # SQLAlchemy Contact model
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py        # Database connection management
│   │   └── repository.py        # Data Access Layer (Repository Pattern)
│   ├── services/
│   │   ├── __init__.py
│   │   └── contact_service.py   # Business Logic Layer
│   ├── validators/
│   │   ├── __init__.py
│   │   └── contact_validator.py # Input validation logic
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── components.py        # Reusable UI components
│   │   └── styles.py            # CSS styling
│   └── utils/
│       ├── __init__.py
│       ├── logger.py            # Logging configuration
│       └── exceptions.py        # Custom exceptions
├── pages/
│   └── customers.py             # Main Customers page
├── data/                        # SQLite database (gitignored)
├── logs/                        # Log files (gitignored)
├── alembic/                     # Database migrations
│   └── versions/
├── app.py                       # Application entry point
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .env                         # Local environment (gitignored)
├── .gitignore
└── README.md                    # This file
```

## 🏗️ Architecture

### Layered Architecture
```
┌─────────────────────────────────────┐
│        Presentation Layer           │
│     (Streamlit UI - pages/)         │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│        Service Layer                │
│   (Business Logic - services/)      │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│     Data Access Layer               │
│    (Repository - database/)         │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│         Database Layer              │
│    (SQLAlchemy ORM - models/)       │
└─────────────────────────────────────┘
```

### Design Patterns Used

- **Repository Pattern** - Data access abstraction
- **Service Layer Pattern** - Business logic separation
- **Dependency Injection** - Loose coupling
- **Factory Pattern** - Object creation
- **Singleton Pattern** - Database connection
- **Context Manager** - Resource management
- **Strategy Pattern** - Validation rules

### Key Principles

- **SOLID Principles**
  - Single Responsibility
  - Open/Closed
  - Liskov Substitution
  - Interface Segregation
  - Dependency Inversion

- **Clean Code**
  - Meaningful names
  - Type hints
  - Comprehensive docstrings
  - DRY (Don't Repeat Yourself)

- **Error Handling**
  - Custom exceptions
  - Graceful degradation
  - User-friendly error messages

## 🔧 Development

### Code Style

This project follows PEP 8 and uses:

- **Type Hints** - All functions have type annotations
- **Docstrings** - Google-style docstrings
- **Black** - Code formatter
- **Flake8** - Linter
- **mypy** - Static type checker

### Running Tests
```bash
# Install dev dependencies
pip install -r requirements.txt

# Run tests
pytest

# With coverage
pytest --cov=src --cov-report=html
```

### Code Quality
```bash
# Format code
black src/ pages/ app.py

# Lint
flake8 src/ pages/ app.py

# Type check
mypy src/ pages/ app.py
```

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Add new field"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 🚀 Deployment

### Docker Deployment
```bash
# Build image
docker build -t crm-system .

# Run container
docker run -p 8501:8501 -e DATABASE_URL=postgresql://... crm-system
```

### Environment Setup

#### Development
```bash
ENVIRONMENT=development
DATABASE_URL=sqlite:///data/contacts.db
LOG_LEVEL=DEBUG
```

#### Production
```bash
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@host:5432/db
LOG_LEVEL=INFO
STREAMLIT_SERVER_HEADLESS=true
```

### Security Checklist

- [ ] Change SECRET_KEY in production
- [ ] Use strong database passwords
- [ ] Enable HTTPS
- [ ] Set proper CORS origins
- [ ] Review and limit API access
- [ ] Enable database backups
- [ ] Configure rate limiting
- [ ] Set up monitoring (Sentry, etc.)

## 📊 Database Schema
```sql
CREATE TABLE contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_contacts_phone ON contacts(phone);
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

### Contribution Guidelines

- Follow existing code style
- Add tests for new features
- Update documentation
- Keep commits atomic
- Write meaningful commit messages

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Your Name** - *Initial work* - [YourGithub](https://github.com/yourusername)

## 🙏 Acknowledgments

- Streamlit team for the amazing framework
- SQLAlchemy developers
- Material Design for UI inspiration
- All contributors and users

## 📞 Support

- 📧 Email: support@yourapp.com
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/crm-system/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/yourusername/crm-system/discussions)

## 🗺️ Roadmap

- [x] Basic CRUD operations
- [x] Input validation
- [x] Professional UI
- [ ] User authentication
- [ ] Multi-user support
- [ ] Export to CSV/Excel
- [ ] Import contacts
- [ ] Email integration
- [ ] Advanced search filters
- [ ] Contact groups/tags
- [ ] API endpoints
- [ ] Mobile responsive design

## 📈 Performance

- **Database**: Connection pooling for optimal performance
- **Caching**: Streamlit caching for expensive operations
- **Lazy Loading**: Efficient data loading patterns
- **Indexing**: Optimized database indexes

## 🔒 Security

- **Input Validation**: Server-side validation for all inputs
- **SQL Injection Protection**: SQLAlchemy ORM parameterized queries
- **XSS Protection**: Streamlit automatic escaping
- **CSRF Protection**: Built-in Streamlit protection

---

**Made with ❤️ using Streamlit and Python**

















