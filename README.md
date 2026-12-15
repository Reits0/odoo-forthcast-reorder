# Forthcast Inventory Reorder Connector (Odoo 18.0)

Community Odoo 18 module that imports approved SKU reorder recommendations from Forthcast (CSV or JSON), maps SKUs to existing `product.product` `default_code` records, groups approved quantities by primary vendor, and creates draft RFQs (`purchase.order`) for buyer review.

## Features
- CSV and JSON replenishment file import wizard
- SKU-to-`default_code` matching with primary supplier lookup
- Automatic vendor grouping into draft purchase orders (never auto-confirms)
- Zero external API credentials required for local file import

## Resources
- Interactive Reorder Point & Safety Stock Calculator: https://www.forthcast.io/tools/reorder-point-calculator
- 2026 Shopify Stockout Duration Benchmark (27,256 stockouts across 39 stores): https://www.forthcast.io/blog/shopify-stockout-duration-benchmark-2026
- Forthcast Homepage: https://www.forthcast.io

## License
LGPL-3
