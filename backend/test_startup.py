"""
Test script to check what's failing
"""
import sys

try:
    print("1. Importing database...")
    from database import Base, engine
    print("✓ Database imported")
    
    print("2. Importing models...")
    from models import User, VoiceListing, ProductListing, Order, LogisticsJob
    print("✓ Models imported")
    
    print("3. Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created")
    
    print("4. Importing FastAPI...")
    from fastapi import FastAPI
    print("✓ FastAPI imported")
    
    print("\n✅ All imports successful! Starting main app...")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
