#!/bin/bash

# Install dependencies
pip install -r requirements.txt

# Run migrations (optional but good practice)
python3.9 manage.py migrate

# Collect static files into STATIC_ROOT
python3.9 manage.py collectstatic --noinput --clear
