import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Trade, User, UserRole
from auth import get_password_hash

async def seed_data():
    async with AsyncSessionLocal() as session:
        # Create default trades
        trades = [
            "Fitter", "Welder", "Helper", "Technician",
            "Supervisor", "Electrician", "Plumber", "Rigger"
        ]
        
        for trade_name in trades:
            result = await session.execute(select(Trade).where(Trade.name == trade_name))
            if not result.scalar_one_or_none():
                trade = Trade(name=trade_name, description=f"{trade_name} role")
                session.add(trade)
                print(f"Created trade: {trade_name}")
        
        # Create default admin user
        result = await session.execute(select(User).where(User.email == "admin@payroll.com"))
        if not result.scalar_one_or_none():
            admin_user = User(
                email="admin@payroll.com",
                password_hash=get_password_hash("admin123"),
                full_name="System Admin",
                role=UserRole.ADMIN
            )
            session.add(admin_user)
            print("Created default admin user: admin@payroll.com / admin123")
        
        await session.commit()
        print("Database seeding completed!")

if __name__ == "__main__":
    asyncio.run(seed_data())
