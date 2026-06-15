# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# --- ADDED SECTION ---
# Install C build tools (like gcc) and libraries needed by bcrypt
# This fixes the Python package installation error
RUN apt-get update && apt-get install -y \
    build-essential \
    libffi-dev \
    --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
# --- END OF ADDED SECTION ---

# Copy the dependencies file
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code
COPY . .

# Expose the port the app runs on
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

