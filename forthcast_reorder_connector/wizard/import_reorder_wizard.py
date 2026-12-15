import base64
import csv
import io
import json
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ForthcastReorderImportWizard(models.TransientModel):
    _name = "forthcast.reorder.import.wizard"
    _description = "Import Forthcast Reorder Recommendations to Draft POs"

    file_data = fields.Binary(string="Forthcast Export (CSV or JSON)", required=True)
    file_name = fields.Char(string="Filename")
    default_vendor_id = fields.Many2one(
        "res.partner",
        string="Fallback Vendor",
        domain=[("supplier_rank", ">", 0)],
        help="Used only when a matched product has no vendor pricelist configured.",
    )
    notes = fields.Text(
        string="Import Summary",
        readonly=True,
    )

    def _parse_rows(self):
        raw = base64.b64decode(self.file_data or b"").decode("utf-8-sig")
        name = (self.file_name or "").lower()
        if name.endswith(".json") or raw.lstrip().startswith(("[", "{")):
            payload = json.loads(raw)
            rows = payload.get("items", payload) if isinstance(payload, dict) else payload
            if not isinstance(rows, list):
                raise UserError(_("JSON must contain a list of reorder items."))
            return rows
        reader = csv.DictReader(io.StringIO(raw))
        return list(reader)

    def action_create_draft_pos(self):
        self.ensure_one()
        rows = self._parse_rows()
        if not rows:
            raise UserError(_("No reorder rows found in uploaded file."))

        Product = self.env["product.product"]
        PurchaseOrder = self.env["purchase.order"]
        by_vendor = {}
        skipped = []

        for idx, row in enumerate(rows, start=1):
            sku = str(row.get("sku") or row.get("default_code") or "").strip()
            raw_qty = row.get("recommended_qty") or row.get("order_qty") or row.get("qty") or 0
            try:
                qty = float(raw_qty)
            except (TypeError, ValueError):
                qty = 0.0
            if not sku or qty <= 0:
                skipped.append(f"Row {idx}: missing sku or non-positive qty")
                continue

            product = Product.search([("default_code", "=", sku)], limit=1)
            if not product:
                skipped.append(f"Row {idx}: SKU '{sku}' not found in Odoo")
                continue

            seller = product.seller_ids[:1]
            vendor = seller.partner_id if seller else self.default_vendor_id
            if not vendor:
                skipped.append(f"Row {idx}: SKU '{sku}' has no vendor and no fallback vendor set")
                continue

            unit_price = seller.price if seller else product.standard_price
            by_vendor.setdefault(vendor.id, []).append((product, qty, unit_price))

        if not by_vendor:
            raise UserError(
                _("No draft purchase orders could be created.\n%s") % "\n".join(skipped[:15])
            )

        created_pos = self.env["purchase.order"]
        for vendor_id, lines in by_vendor.items():
            po_lines = [
                (
                    0,
                    0,
                    {
                        "product_id": product.id,
                        "name": product.display_name,
                        "product_qty": qty,
                        "product_uom": product.uom_po_id.id,
                        "price_unit": price,
                        "date_planned": fields.Datetime.now(),
                    },
                )
                for product, qty, price in lines
            ]
            created_pos |= PurchaseOrder.create(
                {
                    "partner_id": vendor_id,
                    "origin": f"Forthcast Import ({self.file_name or 'upload'})",
                    "order_line": po_lines,
                }
            )

        return {
            "type": "ir.actions.act_window",
            "name": _("Draft Purchase Orders (Forthcast)"),
            "res_model": "purchase.order",
            "view_mode": "list,form",
            "domain": [("id", "in", created_pos.ids)],
        }
