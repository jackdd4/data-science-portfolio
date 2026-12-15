# Food sales analysis

Run [the queries](fooddata.sql) against a selected MySQL 8 database or SQLite with window functions. Each row represents a sales line with an ISO date (`Date`), City, Region, Category, Product, Qty, UnitPrice and TotalPrice. Assume complete fields, comparable currency and consistent units. Without order IDs, rows cannot establish order counts.

The latest observed calendar year may be incomplete. Missing months remain absent. Demand uses units and includes tied leaders. Q8 averages line prices equally, while Q9 divides total revenue by total units and returns NULL for zero volume. Costs are unavailable, so margin cannot be estimated.

Run `python check_queries.py` for an in-memory SQLite example covering all eleven queries. The original sales database is unavailable. The fixture provides no evidence about real sales.
