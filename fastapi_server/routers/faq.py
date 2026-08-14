from fastapi import APIRouter
from pydantic import BaseModel
from services.rag_service import process_faq_query

router = APIRouter(prefix="/api/ai", tags=["AI FAQ RAG"])

class FAQRequest(BaseModel):
    question: str

@router.post("/faq")
async def faq_endpoint(req: FAQRequest):
    if not req.question or not req.question.strip():
        return {"success": False, "error": "Question is required"}

    try:
        data = await process_faq_query(req.question.strip())
        return {"success": True, "data": data}
    except Exception as e:
        print("FAQ endpoint error:", e)
        return {"success": False, "error": "Sorry, I am unable to answer right now. Please try again."}
