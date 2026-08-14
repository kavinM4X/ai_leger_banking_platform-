import motor.motor_asyncio
from config import MONGO_URI

client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client.get_default_database()

# Collections
customers_col = db["customers"]
loans_col = db["loans"]
transactions_col = db["transactions"]
tickets_col = db["tickets"]
users_col = db["users"]
