FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    # software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Initialize Alembic if not exists, then make scripts executable
RUN if [ ! -d "alembic" ]; then \
        echo "Initializing Alembic..."; \
        alembic init alembic; \
    fi && \
    chmod +x run_migrations.py 2>/dev/null || true

# Create a startup script that runs migrations then starts streamlit
# RUN echo '#!/bin/bash\n\
# set -e\n\
# echo "🚀 Starting application..."\n\
# \n\
# # Run migrations\n\
# python run_migrations.py\n\
# \n\
# if [ $? -eq 0 ]; then\n\
#   echo "✅ Migrations successful, starting Streamlit..."\n\
#   exec streamlit run app.py --server.port=8501 --server.address=0.0.0.0\n\
# else\n\
#   echo "❌ Migration failed, exiting..."\n\
#   exit 1\n\
# fi' > /app/start.sh && chmod +x /app/start.sh

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run Streamlit app
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]