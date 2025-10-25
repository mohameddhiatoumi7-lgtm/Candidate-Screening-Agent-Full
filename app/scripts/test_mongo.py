import asyncio
from app.core.database import db
from app.schemas.user_schema import UserCreate

async def test_mongo():
    user = UserCreate(
        email="test@joblens.ai",
        full_name="John Doe",
        password="secret",
        role="candidate"
    )
    result = await db.users.insert_one(user.dict())
    print("✅ User inserted:", result.inserted_id)

    found = await db.users.find_one({"_id": result.inserted_id})
    print("📄 Found user:", found)

asyncio.run(test_mongo())
