from fastapi import APIRouter
from pydantic import BaseModel
from database import customers_col, loans_col
from routers.customer import enrich_customer_with_priority
from services.llm_service import generate_call_script

router = APIRouter(prefix="/api/collections", tags=["Collections"])

class GenerateScriptRequest(BaseModel):
    customerId: str
    loanId: str

@router.post("/generate")
async def generate_script_endpoint(req: GenerateScriptRequest):
    if not req.customerId or not req.loanId:
        return {"success": False, "message": "customerId and loanId are required"}

    customer = await customers_col.find_one({"customer_id": req.customerId})
    loan = await loans_col.find_one({"loan_id": req.loanId})
    if not customer or not loan:
        return {"success": False, "message": "Customer or Loan not found"}

    enriched = enrich_customer_with_priority(customer, [loan])

    context = {
        "customer": {
            "account_title": customer.get("account_title"),
            "category": customer.get("category"),
            "product": customer.get("product")
        },
        "loan": {
            "product": loan.get("product"),
            "sanctioned_amount": loan.get("sanctioned_amount"),
            "outstanding": loan.get("outstanding"),
            "days_past_due": loan.get("days_past_due"),
            "status": loan.get("status")
        }
    }

    try:
        script_data = await generate_call_script(context)
        return {"success": True, "data": script_data}
    except Exception:
        return {"success": False, "error": "Unable to generate a valid collection response."}

class ContactedRequest(BaseModel):
    customerId: str
    loanId: str

@router.post("/contacted")
async def mark_contacted_endpoint(req: ContactedRequest):
    if not req.customerId or not req.loanId:
        return {"success": False, "message": "customerId and loanId are required"}
    
    from datetime import datetime, timezone
    res = await loans_col.update_one(
        {"loan_id": req.loanId, "customer_id": req.customerId},
        {"$set": {
            "status": "CONTACTED",
            "last_contacted": datetime.now(timezone.utc).isoformat()
        }}
    )
    
    if res.modified_count == 0:
        return {"success": False, "message": "Loan not found or already contacted"}

    return {"success": True, "message": "Successfully marked as contacted"}
