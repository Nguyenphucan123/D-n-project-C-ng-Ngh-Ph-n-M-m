# Use the official Python slim image for a lightweight footprint
FROM python:3.11-slim

# Prevent Python from writing pyc files to disc and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Avoid interactive prompts during apt installations
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies required for PyQt6 (Qt6, X11, OpenGL, and Fontconfig)
RUN apt-get update --fix-missing --allow-releaseinfo-change && apt-get install -y --no-install-recommends \
    # GUI and system integration libraries
    libglib2.0-0 \
    libgl1 \
    libglx-mesa0 \
    libegl1 \
    libdbus-1-3 \
    libxkbcommon-x11-0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-xinerama0 \
    libxcb-xinput0 \
    libxcb-xfixes0 \
    libxcb-shape0 \
    libxcb-cursor0 \
    libfontconfig1 \
    libxrender1 \
    libxi6 \
    libxrandr2 \
    libxcursor1 \
    libxtst6 \
    libnss3 \
    libasound2 \
    # Utilities for clean font rendering
    fonts-liberation \
    # Cleanup apt cache to reduce image size
    && rm -rf /var/lib/apt/lists/*

# Set working directory inside the container
WORKDIR /app

# Copy dependency requirements first to leverage Docker layer caching
COPY requirements.txt /app/

# Install python packages
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . /app/

# Set GUI display environment variable and default Qt platform
ENV DISPLAY=:0
ENV QT_QPA_PLATFORM=xcb

# Run the app
CMD ["python", "app.py"]
