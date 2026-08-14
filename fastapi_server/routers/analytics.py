import math
import random
from datetime import datetime, timezone
from fastapi import APIRouter
from pydantic import BaseModel
from database import customers_col, transactions_col
from services.llm_service import generate_spend_brief

router = APIRouter(prefix="/api", tags=["Analytics"])

class AddTransactionRequest(BaseModel):
    customerId: str
    type: str  # DEBIT or CREDIT
    amount: float
    category: str = "Others"
    description: str = ""

class SpendBriefRequest(BaseModel):
    customerId: str

@router.get("/transactions/{customer_id}")
async def get_transactions(customer_id: str):
    cursor = transactions_col.find({"customer_id": customer_id}).sort("txn_date", -1)
    txns = await cursor.to_list(length=500)

    for t in txns:
        if "_id" in t:
            t["_id"] = str(t["_id"])

    cat_totals = {"Food": 0.0, "Bills": 0.0, "Shopping": 0.0, "Travel": 0.0, "Others": 0.0, "Salary": 0.0}
    total_spend = 0.0

    max_date_ms = 0
    for t in txns:
        if t.get("txn_date"):
            if isinstance(t["txn_date"], datetime):
                dt_ms = t["txn_date"].timestamp() * 1000
            else:
                try:
                    dt_ms = datetime.fromisoformat(str(t["txn_date"]).replace("Z", "+00:00")).timestamp() * 1000
                except Exception:
                    dt_ms = 0
            if dt_ms > max_date_ms:
                max_date_ms = dt_ms

    if max_date_ms == 0:
        max_date_ms = datetime.now(timezone.utc).timestamp() * 1000

    anchor_date = datetime.fromtimestamp(max_date_ms / 1000.0, tz=timezone.utc)
    
    m6 = []
    for i in range(5, -1, -1):
        month = anchor_date.month - i
        year = anchor_date.year
        while month <= 0:
            month += 12
            year -= 1
        d_label = datetime(year, month, 1).strftime("%b")
        m6.append({"year": year, "month": month, "label": d_label, "amount": 0.0})

    for t in txns:
        amt = abs(float(t.get("amount", 0.0)))
        cat = t.get("category")
        if not cat:
            cat = "Salary" if t.get("txn_type") == "CREDIT" else "Others"
        
        if cat in cat_totals:
            cat_totals[cat] += amt
        else:
            cat_totals["Others"] += amt
        total_spend += amt

        t_date = t.get("txn_date")
        if t_date:
            if isinstance(t_date, datetime):
                d = t_date
            else:
                try:
                    d = datetime.fromisoformat(str(t_date).replace("Z", "+00:00"))
                except Exception:
                    d = None
            if d:
                for m in m6:
                    if m["year"] == d.year and m["month"] == d.month:
                        m["amount"] += amt
                        break

    monthly = [m["amount"] for m in m6]
    month_labels = [m["label"] for m in m6]

    return {
        "success": True,
        "txns": txns,
        "catTotals": cat_totals,
        "totalSpend": total_spend,
        "monthly": monthly,
        "monthLabels": month_labels
    }

@router.post("/transactions")
async def add_transaction(req: AddTransactionRequest):
    customer = await customers_col.find_one({"customer_id": req.customerId})
    if not customer:
        return {"success": False, "message": "Customer not found"}

    txn_amount = -abs(req.amount) if req.type == "DEBIT" else abs(req.amount)
    current_balance = customer.get("working_balance", 0.0)
    new_balance = current_balance + txn_amount

    await customers_col.update_one(
        {"customer_id": req.customerId},
        {"$set": {"working_balance": new_balance}}
    )

    now = datetime.now(timezone.utc)
    txn_doc = {
        "txn_id": f"TXN{random.randint(1000000, 9999999)}",
        "account_id": customer.get("account_id", ""),
        "customer_id": req.customerId,
        "txn_date": now,
        "value_date": now,
        "amount": txn_amount,
        "txn_type": req.type,
        "narrative": req.description,
        "category": req.category,
        "channel": "WEB"
    }

    res = await transactions_col.insert_one(txn_doc)
    txn_doc["_id"] = str(res.inserted_id)
    txn_doc["txn_date"] = now.isoformat()
    txn_doc["value_date"] = now.isoformat()

    return {"success": True, "transaction": txn_doc}

@router.post("/analytics/brief")
async def get_spend_brief_endpoint(req: SpendBriefRequest):
    if not req.customerId:
        return {"success": False, "message": "Missing customerId"}

    cursor = transactions_col.find({"customer_id": req.customerId, "txn_type": "DEBIT"})
    txns = await cursor.to_list(length=500)

    if not txns:
        return {
            "success": True,
            "data": {
                "greeting": "Hello.",
                "spending_analysis": "You have no recent debit transactions.",
                "anomaly_warning": "No significant spending anomalies were detected."
            }
        }

    total_spend = 0.0
    cat_totals = {}
    amounts = []

    for t in txns:
        amt = abs(float(t.get("amount", 0.0)))
        total_spend += amt
        amounts.append(amt)
        cat = t.get("category") or "Others"
        cat_totals[cat] = cat_totals.get(cat, 0.0) + amt

    transaction_count = len(txns)
    average_spend = total_spend / transaction_count

    variance = sum((x - average_spend) ** 2 for x in amounts) / transaction_count
    std_dev = math.sqrt(variance)
    anomaly_threshold = average_spend + (2 * std_dev)

    anomalies = []
    for t in txns:
        amt = abs(float(t.get("amount", 0.0)))
        is_susp = t.get("is_suspicious")
        narrative = t.get("narrative", "")
        counterparty = t.get("counterparty", "Unknown")

        if is_susp is True or is_susp == "Y":
            anomalies.append(f"Suspicious flag: ₹{amt} to {counterparty} ({narrative})")
        elif transaction_count > 5 and amt > anomaly_threshold and amt > 5000:
            anomalies.append(f"Unusually high spend: ₹{amt} to {counterparty} ({narrative})")

    highest_cat = max(cat_totals, key=cat_totals.get) if cat_totals else "Others"

    context = {
        "totalSpend": round(total_spend),
        "transactionCount": transaction_count,
        "averageSpend": round(average_spend),
        "highestCategory": highest_cat,
        "categoryBreakdown": cat_totals,
        "anomalies": anomalies
    }

    try:
        brief = await generate_spend_brief(context)
        return {"success": True, "data": brief}
    except Exception as e:
        return {"success": False, "message": str(e)}
