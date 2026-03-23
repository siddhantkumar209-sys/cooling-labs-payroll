"""
Check and fix admin user authentication
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, text
import os
from dotenv import load_dotenv
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

DATABASE_URL = os.environ.get('DATABASE_URL')
ASYNC_DATABASE_URL = DATABASE_URL.replace('postgresql://', 'postgresql+asyncpg://')

engine = create_async_engine(ASYNC_DATABASE_URL, connect_args={"statement_cache_size": 0})
AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def check_and_fix_admin():
    """Check admin user and fix if needed"""
    async with AsyncSessionLocal() as session:
        print("Checking admin user...")
        
        # Check if default company exists
        result = await session.execute(text("""
            SELECT id, company_name, company_email FROM companies 
            WHERE company_email = 'default@payrollsystem.com'
        """))
        company = result.first()
        
        if not company:
            print("❌ Default company not found!")
            return
        
        company_id = company[0]
        print(f"✓ Default company found: {company[1]} (ID: {company_id})")
        
        # Check if admin user exists
        result = await session.execute(text("""
            SELECT id, email, company_id, is_active FROM users 
            WHERE email = 'admin@payroll.com'
        """))
        admin_user = result.first()
        
        if admin_user:
            print(f"✓ Admin user exists: {admin_user[1]}")
            print(f"  Company ID: {admin_user[2]}")
            print(f"  Active: {admin_user[3]}")
            
            if admin_user[2] != company_id:
                print(f"⚠️  Admin user has wrong company_id, updating...")
                await session.execute(text("""
                    UPDATE users SET company_id = :company_id 
                    WHERE email = 'admin@payroll.com'
                """), {"company_id": company_id})
                await session.commit()
                print("✓ Updated admin user company_id")
        else:
            print("❌ Admin user not found, creating...")
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            password_hash = pwd_context.hash("admin123")
            
            import uuid
            user_id = str(uuid.uuid4())
            
            await session.execute(text("""
                INSERT INTO users (id, company_id, email, password_hash, full_name, role, is_active)
                VALUES (:id, :company_id, :email, :password_hash, :full_name, 'Admin', true)
            """), {
                "id": user_id,
                "company_id": company_id,
                "email": "admin@payroll.com",
                "password_hash": password_hash,
                "full_name": "System Admin"
            })
            await session.commit()
            print(f"✓ Created admin user with ID: {user_id}")
        
        # Verify admin can be retrieved with company
        result = await session.execute(text("""
            SELECT u.id, u.email, u.full_name, u.role, c.company_name 
            FROM users u
            JOIN companies c ON u.company_id = c.id
            WHERE u.email = 'admin@payroll.com'
        """))
        user_check = result.first()
        
        if user_check:
            print(f"\n✅ Admin user verification:")
            print(f"   Email: {user_check[1]}")
            print(f"   Name: {user_check[2]}")
            print(f"   Role: {user_check[3]}")
            print(f"   Company: {user_check[4]}")
        else:
            print("\n❌ Failed to verify admin user!")

if __name__ == "__main__":
    asyncio.run(check_and_fix_admin())
