from decimal import Decimal
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from app.schemas import InvoiceData

def _auto_fit_columns(ws) -> None:
    for col_idx, column_cells in enumerate(ws.columns, start =1 ):
        max_len = 0
        for cell in column_cells:
            val = str(cell.value or "")
            if not val.startswith("="):
                max_len = max(max_len, len(val))
        ws.column_dimensions[get_column_letter(col_idx)].width =min(max(max_len+4, 14), 48)


def build_invoice_excel(data: InvoiceData ) -> BytesIO:
    wb = Workbook()#new empty excel
    #background  for header
    header_fill = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
    #background for rows
    total_fill	=	PatternFill(start_color="F0FDFA",	end_color="F0FDFA",	fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    bold_font = Font(bold=True, size = 11)
    money_fmt = "#,##0.00" # num format for money
    qty_fmt = "#,##0.###"

    ws_summary = wb.active
    ws_summary.title="Invoice Summary"
    summary_rows = [
        ("Vendor	Name",	data.vendor_name),
        ("Vendor	Address",	data.vendor_address	or	"N/A"),
        ("Vendor	Tax	ID",	data.vendor_tax_id	or	"N/A"),
        ("Customer	Name",	data.customer_name	or	"N/A"),
        ("Invoice	Number",	data.invoice_number	or	"N/A"),
        ("Invoice	Date",	data.invoice_date	or	"N/A"),
        ("Due	Date",	data.due_date	or	"N/A"),
        ("Payment	Terms",	data.payment_terms	or	"N/A"),
        ("Currency",	data.currency),
        ("Subtotal",	data.subtotal),
        ("Tax	Amount",	data.tax_amount),
        ("Discount	Amount",	data.discount_amount),
        ("Grand	Total",	data.total_amount),
      
        ("Notes",	data.notes	or	""),
    ]

    ws_summary.append(["Field", "Extraction Value"])
    for	cell	in	ws_summary[1]:
        cell.fill	=	header_fill
        cell.font	=	header_font

    for row_idx, (field_name, value)in enumerate(summary_rows, start =2):
        ws_summary.append([field_name,	value])
        label_cell	=	ws_summary.cell(row=row_idx,	column=1)
        value_cell	=	ws_summary.cell(row=row_idx,	column=2)
        label_cell.font = bold_font
        value_cell.alignment	=	Alignment(horizontal="left",	vertical="top",	wrap_text=True)
        if	isinstance(value,	Decimal):
            value_cell.number_format	=	money_fmt
            value_cell.alignment	=	Alignment(horizontal="right")

        if field_name == "Grand Total":
            label_cell.fill = total_fill
            value_cell.fill	=	total_fill
            value_cell.font	=	bold_font
    _auto_fit_columns(ws_summary)
    ws_items	=	wb.create_sheet("Line	Items")
    ws_items.append(["#",	"Description",	"Quantity",	"Unit	Price",	"Tax	Rate	(%)",	"Line	Total"])

    for	cell in	ws_items[1]:
        cell.fill =	header_fill
        cell.font = header_font

    for	position,  item	in	enumerate(data.line_items,	start=1):
        ws_items.append([
            position,
            item.description,
            item.quantity,
            item.unit_price,
            item.tax_rate_percent	if	item.tax_rate_percent	is	not	None	else	"",
            item.line_total,
    ])
    last_row	=	len(data.line_items)	+	1

    for	row	in	ws_items.iter_rows(min_row=2,	max_row=last_row):
        row[1].alignment	=	Alignment(wrap_text=True,	vertical="top")
        row[2].number_format	=	qty_fmt
        row[3].number_format	=	money_fmt
        row[4].number_format	=	money_fmt
        row[5].number_format	=	money_fmt
    # main building rows.
    total_row	=	last_row	+	1
    label_cell	=	ws_items.cell(row=total_row,	column=2,	value="Total	of	Line	Items")
#
    sum_cell = ws_items.cell(
    row=total_row,
    column=6,
    value=f"=SUM(F2:F{last_row})" if data.line_items else Decimal("0.00"),
    )
    for cell in (label_cell, sum_cell):
        cell.font = bold_font
        cell.fill = total_fill
    sum_cell.number_format = money_fmt
    ws_items.freeze_panes = "A2"
    _auto_fit_columns(ws_items)
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer