import bcrypt
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from database import users_col

router = APIRouter(prefix="/api/auth", tags=["Auth"])

class LoginRequest(BaseModel):
    userId: str
    password: str

class PasswordChangeRequest(BaseModel):
    userId: str
    oldPassword: str
    newPassword: str

@router.post("/login")
async def login(req: LoginRequest):
    if not req.userId or not req.password:
        raise HTTPException(status_code=400, detail="Please provide User ID and Password")
    
    user = await users_col.find_one({"userId": req.userId})
    if not user:
        return {"success": False, "message": "Invalid User ID or Password"}
    
    password_bytes = req.password.encode('utf-8')
    hashed_bytes = user["password"].encode('utf-8')
    
    is_match = bcrypt.checkpw(password_bytes, hashed_bytes)
    if not is_match:
        return {"success": False, "message": "Invalid User ID or Password"}
    
    return {
        "success": True,
        "user": {
            "userId": user["userId"],
            "role": user.get("role", "customer")
        }
    }

@router.patch("/password")
async def change_password(req: PasswordChangeRequest):
    if not req.userId or not req.oldPassword or not req.newPassword:
        raise HTTPException(status_code=400, detail="Please fill all required fields")
    
    user = await users_col.find_one({"userId": req.userId})
    if not user:
        return {"success": False, "message": "User not found"}
    
    password_bytes = req.oldPassword.encode('utf-8')
    hashed_bytes = user["password"].encode('utf-8')
    
    if not bcrypt.checkpw(password_bytes, hashed_bytes):
        return {"success": False, "message": "Incorrect old password"}
    
    new_hashed = bcrypt.hashpw(req.newPassword.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    await users_col.update_one({"userId": req.userId}, {"$set": {"password": new_hashed}})
    
    return {"success": True, "message": "Password updated successfully"}
