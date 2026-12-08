# Synthetic demonstration data

`sample_customers.csv` contains 20 fabricated retail-like rows produced solely to test and demonstrate upload, clustering, and exports. It is not derived from real people or retail records and must not be cited as empirical evidence.

- `customer_id`: synthetic identifier; generally do not select as a model feature.
- `visits_per_month`: fabricated visit count.
- `avg_order_value`: fabricated average order value.
- `annual_spend`: fabricated derived spend-like value.
- `items_per_order`: fabricated average basket size.

The application does not load this CSV automatically. Upload it manually if you want a smoke test.
