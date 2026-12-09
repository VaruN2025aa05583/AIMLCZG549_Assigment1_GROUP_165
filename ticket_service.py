"""Mock ticket service: simulates the write action (creating an approval ticket)."""
import datetime
import uuid

PENDING_STATUS = "Pending Manager Approval"


def submit_request(request_data):
    """Create a mock ticket. Nothing is persisted; the caller keeps the returned record."""
    ticket_id = str(uuid.uuid4())[:8].upper()
    return {
        "id": ticket_id,
        "ticket": f"SAR-{ticket_id}",
        "status": PENDING_STATUS,
        "application": request_data["application"],
        "role": request_data["role"],
        "justification": request_data["justification"],
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
