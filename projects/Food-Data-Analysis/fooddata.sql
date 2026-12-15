-- ISO dates. Q1, Q5, Q6 and Q7 use the latest observed calendar year.
-- Q1. Revenue in that year, including partial years.
SELECT SUBSTR(Date, 1, 4) AS SalesYear, SUM(TotalPrice) AS Revenue
FROM fooddata
WHERE SUBSTR(Date, 1, 4) = (SELECT SUBSTR(MAX(Date), 1, 4) FROM fooddata)
GROUP BY SUBSTR(Date, 1, 4);

-- Q2. All-time city revenue.
SELECT City, SUM(TotalPrice) AS Revenue
FROM fooddata GROUP BY City ORDER BY Revenue DESC, City;

-- Q3. Units sold by city and product.
SELECT City, Category, Product, SUM(Qty) AS Units
FROM fooddata GROUP BY City, Category, Product
ORDER BY City, Units DESC, Category, Product;

-- Q4. Top products in each city by units, retaining ties.
WITH ranked AS (
    SELECT City, Category, Product, SUM(Qty) AS Units,
           DENSE_RANK() OVER (PARTITION BY City ORDER BY SUM(Qty) DESC) AS PositionInCity
    FROM fooddata GROUP BY City, Category, Product
)
SELECT City, Category, Product, Units FROM ranked
WHERE PositionInCity = 1 ORDER BY City, Category, Product;

-- Q5. Revenue by month, highest first.
SELECT SUBSTR(Date, 1, 7) AS SalesMonth, SUM(TotalPrice) AS Revenue
FROM fooddata
WHERE SUBSTR(Date, 1, 4) = (SELECT SUBSTR(MAX(Date), 1, 4) FROM fooddata)
GROUP BY SUBSTR(Date, 1, 7) ORDER BY Revenue DESC, SalesMonth;

-- Q6. Most cookie units sold in each observed Q4 month, retaining ties.
WITH ranked AS (
    SELECT SUBSTR(Date, 1, 7) AS SalesMonth, Product, SUM(Qty) AS Units,
           DENSE_RANK() OVER (PARTITION BY SUBSTR(Date, 1, 7) ORDER BY SUM(Qty) DESC) AS PositionInMonth
    FROM fooddata
    WHERE Category = 'Cookies' AND SUBSTR(Date, 6, 2) IN ('10', '11', '12')
      AND SUBSTR(Date, 1, 4) = (SELECT SUBSTR(MAX(Date), 1, 4) FROM fooddata)
    GROUP BY SUBSTR(Date, 1, 7), Product
)
SELECT SalesMonth, Product, Units FROM ranked
WHERE PositionInMonth = 1 ORDER BY SalesMonth, Product;

-- Q7. Observed category revenue in chronological order.
SELECT SUBSTR(Date, 1, 7) AS SalesMonth, Category, SUM(TotalPrice) AS Revenue
FROM fooddata
WHERE SUBSTR(Date, 1, 4) = (SELECT SUBSTR(MAX(Date), 1, 4) FROM fooddata)
GROUP BY SUBSTR(Date, 1, 7), Category ORDER BY SalesMonth, Category;

-- Q8. Each sales line gets one vote.
SELECT Category, AVG(UnitPrice) AS MeanLineUnitPrice
FROM fooddata GROUP BY Category ORDER BY Category;

-- Q9. Realized revenue per unit by region.
SELECT Region, 1.0 * SUM(TotalPrice) / NULLIF(SUM(Qty), 0) AS RevenuePerUnit
FROM fooddata GROUP BY Region ORDER BY Region;

-- Q10. Highest-value sales lines.
SELECT * FROM fooddata ORDER BY TotalPrice DESC, Date, City, Product LIMIT 10;

-- Q11. Total units sold.
SELECT Product, Category, SUM(Qty) AS Units
FROM fooddata GROUP BY Product, Category ORDER BY Units DESC, Category, Product;
