import random
from datetime import datetime, timezone
from fastapi import APIRouter
from pydantic import BaseModel
from database import tickets_col, customers_col

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

class CreateTicketRequest(BaseModel):
    customerId: str = "C001"
    question: str

class UpdateStatusRequest(BaseModel):
    status: str

class ResolveTicketRequest(BaseModel):
    rmResponse: str

@router.post("")
async def create_ticket(req: CreateTicketRequest):
    customer_id = req.customerId or "C001"
    ticket_id = f"TKT-{random.randint(10000, 99999)}"
    now = datetime.now(timezone.utc)

    doc = {
        "ticketId": ticket_id,
        "customerId": customer_id,
        "question": req.question,
        "status": "OPEN",
        "createdAt": now,
        "updatedAt": now
    }

    await tickets_col.insert_one(doc)
    return {
        "success": True,
        "ticket": {
            "ticketId": ticket_id,
            "status": "OPEN"
        }
    }

@router.get("")
async def get_all_tickets():
    cursor = tickets_col.find({}).sort("createdAt", -1)
    tickets = await cursor.to_list(length=1000)

    cust_cursor = customers_col.find({}, {"customer_id": 1, "account_title": 1})
    customers = await cust_cursor.to_list(length=1000)
    customer_map = {}
    for c in customers:
        title = c.get("account_title", "")
        customer_map[c.get("customer_id")] = title.split(" - ")[0] if title else "Customer"

    for t in tickets:
        if "_id" in t:
            t["_id"] = str(t["_id"])
        if "createdAt" in t and isinstance(t["createdAt"], datetime):
            t["createdAt"] = t["createdAt"].isoformat()
        if "resolvedAt" in t and isinstance(t["resolvedAt"], datetime):
            t["resolvedAt"] = t["resolvedAt"].isoformat()
        t["customerName"] = customer_map.get(t.get("customerId"), "Unknown Customer")

    return {"success": True, "tickets": tickets}

@router.get("/customer/{customer_id}")
async def get_customer_tickets(customer_id: str):
    cursor = tickets_col.find({"customerId": customer_id}).sort("createdAt", -1)
    tickets = await cursor.to_list(length=500)

    for t in tickets:
        if "_id" in t:
            t["_id"] = str(t["_id"])
        if "createdAt" in t and isinstance(t["createdAt"], datetime):
            t["createdAt"] = t["createdAt"].isoformat()

    return {"success": True, "tickets": tickets}

@router.get("/{ticket_id}")
async def get_ticket(ticket_id: str):
    t = await tickets_col.find_one({"ticketId": ticket_id})
    if not t:
        return {"success": False, "error": "Ticket not found"}
    if "_id" in t:
        t["_id"] = str(t["_id"])
    return {"success": True, "ticket": t}

@router.patch("/{ticket_id}/status")
async def update_status(ticket_id: str, req: UpdateStatusRequest):
    t = await tickets_col.find_one_and_update(
        {"ticketId": ticket_id},
        {"$set": {"status": req.status, "updatedAt": datetime.now(timezone.utc)}},
        return_document=True
    )
    if not t:
        return {"success": False, "error": "Ticket not found"}
    if "_id" in t:
        t["_id"] = str(t["_id"])
    return {"success": True, "ticket": t}

@router.patch("/{ticket_id}/resolve")
async def resolve_ticket(ticket_id: str, req: ResolveTicketRequest):
    if not req.rmResponse:
        return {"success": False, "error": "RM response is required"}
    
    now = datetime.now(timezone.utc)
    t = await tickets_col.find_one_and_update(
        {"ticketId": ticket_id},
        {"$set": {"status": "RESOLVED", "rmResponse": req.rmResponse, "resolvedAt": now, "updatedAt": now}},
        return_document=True
    )
    if not t:
        return {"success": False, "error": "Ticket not found"}
    if "_id" in t:
        t["_id"] = str(t["_id"])
    return {"success": True, "ticket": t}
