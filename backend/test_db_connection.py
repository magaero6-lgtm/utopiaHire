"""
Test Database Connection

Tests the new environment-aware configuration and database connectivity.
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

from app.core.config import get_settings


async def test_connection():
    """Test database connection with new environment configuration"""
    
    print("=" * 60)
    print("DATABASE CONNECTION TEST")
    print("=" * 60)
    
    # Load settings
    settings = get_settings()
    
    print(f"\n✓ Configuration loaded successfully")
    print(f"  Environment: {settings.environment}")
    print(f"  Debug: {settings.debug}")
    print(f"  Database URL: {settings.database_url}")
    print(f"  App Name: {settings.app_name}")
    
    # Create engine
    try:
        engine = create_async_engine(
            settings.database_url,
            echo=False,
            future=True
        )
        print(f"\n✓ Database engine created")
    except Exception as e:
        print(f"\n✗ Failed to create engine: {e}")
        return False
    
    # Test connection
    try:
        async with engine.connect() as conn:
            # Execute simple query
            result = await conn.execute(text("SELECT 1"))
            row = result.fetchone()
            
            if row and row[0] == 1:
                print(f"✓ Database connection successful")
            else:
                print(f"✗ Unexpected query result")
                return False
            
            # Check database type
            if "sqlite" in settings.database_url:
                # List tables in SQLite
                result = await conn.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
                )
                tables = result.fetchall()
                
                print(f"\n✓ Found {len(tables)} tables in database:")
                for table in tables:
                    print(f"  - {table[0]}")
            else:
                # PostgreSQL
                result = await conn.execute(
                    text("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")
                )
                tables = result.fetchall()
                
                print(f"\n✓ Found {len(tables)} tables in database:")
                for table in tables:
                    print(f"  - {table[0]}")
        
        print(f"\n✓ All database tests passed!")
        return True
        
    except Exception as e:
        print(f"\n✗ Database connection failed: {e}")
        return False
    finally:
        await engine.dispose()


async def test_models():
    """Test that models can be imported"""
    print("\n" + "=" * 60)
    print("MODEL IMPORT TEST")
    print("=" * 60)
    
    try:
        from app.models import (
            User, UserProfile, OnboardingProgress,
            ResumeHistory, SavedJob, Analytics
        )
        from app.models.user_profile import ExperienceLevel, WorkArrangement
        
        print("\n✓ All models imported successfully:")
        print("  - User")
        print("  - UserProfile (NEW)")
        print("  - OnboardingProgress")
        print("  - ResumeHistory")
        print("  - SavedJob")
        print("  - Analytics")
        print("  - ExperienceLevel (NEW enum)")
        print("  - WorkArrangement (NEW enum)")
        
        return True
    except Exception as e:
        print(f"\n✗ Model import failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_services():
    """Test that services can be imported"""
    print("\n" + "=" * 60)
    print("SERVICE IMPORT TEST")
    print("=" * 60)
    
    try:
        from app.services.profile_extraction_service import ProfileExtractionService
        from app.services.user_context_service import UserContextService, UserContext
        from app.services.validation_service import ValidationService
        
        print("\n✓ All new services imported successfully:")
        print("  - ProfileExtractionService (NEW)")
        print("  - UserContextService (NEW)")
        print("  - ValidationService (NEW)")
        
        # Test validation service
        print("\n✓ Testing ValidationService...")
        result = ValidationService.validate_skills("Python, React, nodejs")
        print(f"  Skills validation: {result['valid']}")
        
        result = ValidationService.validate_skills("Python, reac, java")
        if result['invalid']:
            print(f"  Fuzzy matching works: 'reac' → {result['invalid'][0]['suggestions']}")
        
        return True
    except Exception as e:
        print(f"\n✗ Service import failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("UTOPIAHIRE DATABASE & CONFIGURATION TEST")
    print("=" * 60 + "\n")
    
    # Test configuration and database
    db_ok = await test_connection()
    
    # Test models
    models_ok = await test_models()
    
    # Test services
    services_ok = await test_services()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Database Connection: {'✓ PASS' if db_ok else '✗ FAIL'}")
    print(f"Model Imports:       {'✓ PASS' if models_ok else '✗ FAIL'}")
    print(f"Service Imports:     {'✓ PASS' if services_ok else '✗ FAIL'}")
    
    if db_ok and models_ok and services_ok:
        print("\n✓ All tests passed! System is ready.")
        return 0
    else:
        print("\n✗ Some tests failed. Please check errors above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
