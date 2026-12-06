# Use the official Python image from the Docker Hub
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the application code into the container
COPY . .

# Install the project and development dependencies
RUN pip install --no-cache-dir ".[dev]"

# Specify the command to run the application
ENTRYPOINT ["python", "-m", "app.cli"]