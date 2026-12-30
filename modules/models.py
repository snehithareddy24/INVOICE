from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LineItem(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    description: str | None = None
    quantity: float | None = None
    unit_price: float | None = None
    tax: float | None = None
    line_total: float | None = None


class Invoice(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    invoice_number: str | None = None
    invoice_date: str | None = None
    due_date: str | None = None
    vendor_name: str | None = None
    vendor_address: str | None = None
    customer_name: str | None = None
    customer_address: str | None = None
    gstin: str | None = None
    subtotal: float | None = None
    cgst: float | None = None
    sgst: float | None = None
    igst: float | None = None
    other_taxes: float | None = None
    discount: float | None = None
    total: float | None = None
    currency: str | None = None
    payment_status: str | None = None
    line_items: list[LineItem] = Field(default_factory=list)
    low_confidence_fields: list[str] = Field(default_factory=list)


class Verification(BaseModel):
    status: Literal['Passed', 'Needs Review', 'Potential Duplicate']
    warnings: list[str] = Field(default_factory=list)
