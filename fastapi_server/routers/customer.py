from fastapi import APIRouter
from database import customers_col, loans_col

router = APIRouter(prefix="/api", tags=["Customer"])

def enrich_customer_with_priority(c: dict, loans: list) -> dict:
    overdue_days = 0
    loan_amount = 0
    issues = []

    for l in loans:
        loan_amount += l.get("outstanding", 0) or 0
        if l.get("days_past_due", 0) > overdue_days:
            overdue_days = l.get("days_past_due", 0)

    kyc_issue = c.get("posting_restrict") == "KYC"
    priority = "LOW"

    if overdue_days > 45 or kyc_issue:
        priority = "HIGH"
    elif overdue_days > 15:
        priority = "MEDIUM"

    if overdue_days > 0:
        issues.append(f"Loan overdue: {overdue_days} days")
    if kyc_issue:
        issues.append("KYC verification required")
    if not issues:
        issues.append("Account in good standing")

    c_copy = dict(c)
    if "_id" in c_copy:
        c_copy["_id"] = str(c_copy["_id"])

    c_copy["loanAmount"] = loan_amount
    c_copy["overdueDays"] = overdue_days
    c_copy["priority"] = priority
    c_copy["issues"] = issues
    c_copy["kycIssue"] = kyc_issue
    c_copy["suspicious"] = False

    return c_copy

@router.get("/customer/{customer_id}")
async def get_customer_and_loan(customer_id: str):
    customer = await customers_col.find_one({"customer_id": customer_id})
    if not customer:
        return {"success": False, "message": "Customer not found"}
    
    cursor = loans_col.find({"customer_id": customer_id})
    loans = await cursor.to_list(length=100)
    for l in loans:
        if "_id" in l:
            l["_id"] = str(l["_id"])

    enriched = enrich_customer_with_priority(customer, loans)
    return {"success": True, "customer": enriched, "loans": loans}
