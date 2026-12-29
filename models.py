from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class ExtractedInvoice(BaseModel):
    invoice_number: Optional[str] = None
    date: Optional[str] = None
    vendor: Optional[str] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = "USD"
    line_items: List[Dict[str, Any]] = Field(default_factory=list)
    raw_confidence: Optional[float] = None

class ExtractedContact(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    address: Optional[str] = None

class GenericExtraction(BaseModel):
    source: str
    extracted_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    data: Dict[str, Any]
    notes: Optional[str] = None
