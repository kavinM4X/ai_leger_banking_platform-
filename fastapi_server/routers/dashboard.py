from fastapi import APIRouter
from pydantic import BaseModel
from database import customers_col, loans_col, transactions_col
from routers.customer import enrich_customer_with_priority
from services.llm_service import generate_morning_brief

router = APIRouter(prefix="/api/dashboard", tags=["RM Dashboard"])

class MorningBriefRequest(BaseModel):
    top5: list

@router.get("/rm")
async def get_rm_dashboard():
    cust_cursor = customers_col.find({})
    customers = await cust_cursor.to_list(length=1000)

    loan_cursor = loans_col.find({})
    loans = await loan_cursor.to_list(length=2000)

    susp_cursor = transactions_col.find({"is_suspicious": True})
    susp_txns = await susp_cursor.to_list(length=1000)
    suspicious_customer_ids = set(t.get("customer_id") for t in susp_txns)

    enriched = []
    for c in customers:
        c_loans = [l for l in loans if l.get("customer_id") == c.get("customer_id")]
        en = enrich_customer_with_priority(c, c_loans)
        if c.get("customer_id") in suspicious_customer_ids:
            en["suspicious"] = True
            if en.get("priority") != "HIGH":
                en["priority"] = "MEDIUM"
        enriched.append(en)

    unique_map = {}
    for c in enriched:
        cid = c.get("customer_id")
        if cid not in unique_map:
            unique_map[cid] = c

    sorted_customers = list(unique_map.values())
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    sorted_customers.sort(key=lambda x: (order.get(x.get("priority", "LOW"), 2), -x.get("overdueDays", 0)))

    top5 = sorted_customers[:5]

    return {
        "success": True,
        "allCustomers": sorted_customers,
        "top5": top5
    }

@router.post("/rm/brief")
async def get_morning_brief_endpoint(req: MorningBriefRequest):
    try:
        brief = await generate_morning_brief(req.top5)
        return {"success": True, "data": brief}
    except Exception as e:
        return {"success": False, "message": str(e)}
