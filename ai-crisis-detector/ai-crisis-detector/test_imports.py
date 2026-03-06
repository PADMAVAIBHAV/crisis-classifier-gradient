"""Quick test script to validate backend"""
import sys
sys.path.insert(0, '/Users/VAIBHAV/Desktop/digitalOceam/ai-crisis-detector/ai-crisis-detector')

print("Testing imports...")

print("✓ Importing config...")
from backend.config import settings
print(f"  - Debug: {settings.DEBUG}")

print("✓ Importing models...")
from backend.models import NewsArticle, CrisisAlert

print("✓ Importing services...")
from backend.services.news_service import news_service
from backend.services.classification_service import classification_service

print("✓ Importing API...")
from backend.api import router

print("✓ Importing main app...")
from main import app

print("\n✅ ALL IMPORTS SUCCESSFUL!")
print(f"✅ App Title: {app.title}")
print(f"✅ API Endpoints: {len(app.routes)}")
