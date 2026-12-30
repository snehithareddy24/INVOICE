def normalize(value: str | None) -> str:
    return ' '.join((value or '').casefold().split())


def find_duplicates(invoice, records: list[dict], exclude_id: int | None = None) -> list[int]:
    number, vendor = normalize(invoice.invoice_number), normalize(invoice.vendor_name)
    if not number or not vendor:
        return []
    return [r['id'] for r in records if r['id'] != exclude_id
            and normalize(r['invoice_number']) == number
            and normalize(r['vendor_name']) == vendor]
