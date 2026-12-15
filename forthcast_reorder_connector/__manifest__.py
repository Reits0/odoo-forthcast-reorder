{
    "name": "Forthcast Inventory Reorder Connector",
    "version": "18.0.1.0.0",
    "category": "Inventory/Purchase",
    "summary": "Import Forthcast SKU reorder recommendations and create draft Purchase Orders in Odoo",
    "description": """
Forthcast Inventory Reorder Connector
=====================================
Import approved SKU replenishment recommendations from Forthcast (CSV or JSON)
into Odoo, map SKUs to existing internal product codes and vendors, review
suggested order quantities, and create draft Purchase Orders under user control.

Features:
- Review imported SKUs, current stock, suggested reorder quantities, and lead times
- Map Forthcast SKUs to Odoo product.product default_code records
- Automatically group approved lines by primary vendor into draft RFQs (purchase.order)
- Zero automatic PO confirmation: buyers always review and approve before sending

Documentation & free reorder calculator: https://www.forthcast.io/tools/reorder-point-calculator
    """,
    "author": "Forthcast",
    "website": "https://www.forthcast.io",
    "license": "LGPL-3",
    "depends": ["purchase", "stock"],
    "data": [
        "security/ir.model.access.csv",
        "views/import_reorder_wizard_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
