"""
Manual migration script to safely convert existing single-tenant data to multi-tenant
Run this BEFORE running alembic upgrade
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timedelta, timezone
import uuid

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

DATABASE_URL = os.environ.get('DATABASE_URL')
ASYNC_DATABASE_URL = DATABASE_URL.replace('postgresql://', 'postgresql+asyncpg://')

engine = create_async_engine(ASYNC_DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def migrate_to_multitenant():
    """Migrate existing single-tenant data to multi-tenant structure"""
    async with AsyncSessionLocal() as session:
        print("Starting multi-tenant migration...")
        
        try:
            # Step 1: Create companies table
            print("Step 1: Creating companies table...")
            await session.execute(text("""
                CREATE TABLE IF NOT EXISTS companies (
                    id VARCHAR(36) PRIMARY KEY,
                    company_name VARCHAR(255) NOT NULL,
                    company_email VARCHAR(255) NOT NULL UNIQUE,
                    plan VARCHAR(50) DEFAULT 'ENTERPRISE',
                    trial_start_date TIMESTAMP WITH TIME ZONE,
                    trial_end_date TIMESTAMP WITH TIME ZONE,
                    is_active BOOLEAN DEFAULT true,
                    max_employees INTEGER DEFAULT 999,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                )
            """))
            await session.execute(text("CREATE INDEX IF NOT EXISTS ix_companies_company_email ON companies(company_email)"))
            await session.execute(text("CREATE INDEX IF NOT EXISTS ix_companies_company_name ON companies(company_name)"))
            print("✓ Companies table created")
            
            # Step 2: Create default company for existing data
            print("Step 2: Creating default company...")
            default_company_id = str(uuid.uuid4())
            trial_end = datetime.now(timezone.utc) + timedelta(days=365)  # 1 year for existing data
            
            await session.execute(text("""
                INSERT INTO companies (id, company_name, company_email, plan, trial_start_date, trial_end_date, is_active, max_employees)
                VALUES (:id, :name, :email, 'ENTERPRISE', CURRENT_TIMESTAMP, :trial_end, true, 999)
                ON CONFLICT (company_email) DO NOTHING
            """), {
                "id": default_company_id,
                "name": "Default Company",
                "email": "default@payrollsystem.com",
                "trial_end": trial_end
            })
            print(f"✓ Default company created: {default_company_id}")
            
            # Step 3: Add company_id columns to tables (nullable first)
            print("Step 3: Adding company_id columns...")
            tables = ['users', 'trades', 'sites', 'employees']
            for table in tables:
                await session.execute(text(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS company_id VARCHAR(36)"))
                print(f"  ✓ Added company_id to {table}")
            
            # Step 4: Update existing records with default company_id
            print("Step 4: Migrating existing data to default company...")
            for table in tables:
                await session.execute(text(f"""
                    UPDATE {table} SET company_id = :company_id WHERE company_id IS NULL
                """), {"company_id": default_company_id})
                print(f"  ✓ Migrated {table}")
            
            # Step 5: Make company_id NOT NULL
            print("Step 5: Making company_id NOT NULL...")
            for table in tables:
                await session.execute(text(f"ALTER TABLE {table} ALTER COLUMN company_id SET NOT NULL"))
                print(f"  ✓ {table}.company_id is now NOT NULL")
            
            # Step 6: Add foreign key constraints
            print("Step 6: Adding foreign key constraints...")
            for table in tables:
                try:
                    await session.execute(text(f"""
                        ALTER TABLE {table} ADD CONSTRAINT fk_{table}_company 
                        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
                    """))
                    print(f"  ✓ Added FK constraint to {table}")
                except Exception as e:
                    if "already exists" in str(e):
                        print(f"  - FK constraint already exists on {table}")
                    else:
                        raise
            
            # Step 7: Create indexes
            print("Step 7: Creating indexes...")
            indexes = [
                ("ix_users_company_id", "users", "company_id"),
                ("ix_trades_company_id", "trades", "company_id"),
                ("ix_sites_company_id", "sites", "company_id"),
                ("ix_employees_company_id", "employees", "company_id"),
                ("idx_company_email_unique", "users", "company_id, email", True),
                ("idx_company_trade_unique", "trades", "company_id, name", True),
                ("idx_company_site_code_unique", "sites", "company_id, code", True),
            ]
            
            for idx_name, table, columns, *unique in indexes:
                is_unique = unique[0] if unique else False
                unique_str = "UNIQUE" if is_unique else ""
                try:
                    await session.execute(text(f"CREATE {unique_str} INDEX IF NOT EXISTS {idx_name} ON {table}({columns})"))
                    print(f"  ✓ Created index {idx_name}")
                except Exception as e:
                    print(f"  - Index {idx_name} might already exist")
            
            # Step 8: Drop old unique constraints that are now company-scoped
            print("Step 8: Dropping old global unique constraints...")
            old_constraints = [
                ('users', 'users_email_key'),
                ('trades', 'trades_name_key'),
                ('sites', 'sites_code_key'),
                ('employees', 'employees_aadhaar_key'),
                ('employees', 'employees_pan_key'),
                ('employees', 'employees_uan_key'),
                ('employees', 'employees_esi_no_key'),
            ]
            
            for table, constraint in old_constraints:
                try:
                    await session.execute(text(f"ALTER TABLE {table} DROP CONSTRAINT IF EXISTS {constraint}"))
                    print(f"  ✓ Dropped constraint {constraint}")
                except Exception as e:
                    print(f"  - Constraint {constraint} might not exist")
            
            await session.commit()
            print("\n✅ Multi-tenant migration completed successfully!")
            print(f"Default company ID: {default_company_id}")
            print("All existing data has been migrated to the default company.")
            
        except Exception as e:
            await session.rollback()
            print(f"\n❌ Migration failed: {str(e)}")
            raise

if __name__ == "__main__":
    asyncio.run(migrate_to_multitenant())
