from datetime import date
from decimal import Decimal
import re

from modules.models import Invoice, Verification


def verify(invoice: Invoice, duplicate_ids: list[int] | None = None) -> Verification:
    warnings = []
    for field in ('invoice_number', 'invoice_date', 'vendor_name', 'customer_name', 'subtotal', 'total', 'currency'):
        value = getattr(invoice, field)
        if value is None or (isinstance(value, str) and not value.strip()):
            warnings.append(f'Missing {field.replace("_", " ")}.')
    for field in ('invoice_date', 'due_date'):
        value = getattr(invoice, field)
        if value:
            try:
                date.fromisoformat(value)
            except ValueError:
                warnings.append(f'{field.replace("_", " ").title()} must be a valid YYYY-MM-DD date.')
    if not invoice.gstin:
        warnings.append('GSTIN not found. Confirm whether GST registration applies.')
    elif not re.fullmatch(r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][A-Z0-9]Z[A-Z0-9]', invoice.gstin.upper()):
        warnings.append('GSTIN format looks incorrect.')
    amounts = ('subtotal', 'cgst', 'sgst', 'igst', 'other_taxes', 'discount', 'total')
    for field in amounts:
        value = getattr(invoice, field)
        if value is not None and value < 0:
            warnings.append(f'{field.replace("_", " ").title()} is negative. Check credit-note handling.')
    if invoice.subtotal is not None and invoice.total is not None:
        money = lambda value: Decimal(str(value or 0))
        expected = sum(money(getattr(invoice, f)) for f in ('subtotal', 'cgst', 'sgst', 'igst', 'other_taxes')) - money(invoice.discount)
        if abs(expected - money(invoice.total)) > Decimal('0.02'):
            warnings.append(f'Total differs from subtotal plus taxes minus discount ({expected:.2f}).')
    if invoice.igst and (invoice.cgst or invoice.sgst):
        warnings.append('Both IGST and CGST/SGST are present. Confirm the tax treatment.')
    if invoice.cgst is not None and invoice.sgst is not None and abs(invoice.cgst - invoice.sgst) > 0.02:
        warnings.append('CGST and SGST differ. Confirm the tax amounts.')
    for index, item in enumerate(invoice.line_items, 1):
        if all(x is not None for x in (item.quantity, item.unit_price, item.line_total)):
            expected = item.quantity * item.unit_price + (item.tax or 0)
            if abs(expected - item.line_total) > 0.02:
                warnings.append(f'Line {index} total differs from quantity × price plus tax.')
    if invoice.low_confidence_fields:
        warnings.append('Confirm low-confidence fields: ' + ', '.join(invoice.low_confidence_fields) + '.')
    if duplicate_ids:
        warnings.append('Matching invoice number and vendor found in record(s) ' + ', '.join(map(str, duplicate_ids)) + '.')
    status = 'Potential Duplicate' if duplicate_ids else 'Needs Review' if warnings else 'Passed'
    return Verification(status=status, warnings=warnings)
