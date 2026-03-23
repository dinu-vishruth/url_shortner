import os
import sys

# Ensure Vercel can resolve the 'app' directory by appending root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

# This file is used by Vercel to detect the ASGI application
