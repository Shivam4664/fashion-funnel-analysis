-- Load sessions.csv as table `sessions`
SELECT SUM(visited) AS visited, SUM(viewed) AS viewed, SUM(carted) AS carted,
       SUM(checkout) AS checkout, SUM(purchased) AS purchased
FROM sessions;

-- Step conversion by device and city tier
SELECT device, city_tier,
       ROUND(100.0 * SUM(carted) / NULLIF(SUM(viewed), 0), 1) AS view_to_cart_pct,
       ROUND(100.0 * SUM(purchased) / NULLIF(SUM(checkout), 0), 1) AS checkout_to_buy_pct
FROM sessions
GROUP BY device, city_tier
ORDER BY checkout_to_buy_pct;

-- Stage-wise conversion and drop-off (CTE + LAG, MySQL 8+)
WITH funnel AS (
  SELECT 1 AS step, 'visited' AS stage, SUM(visited) AS n FROM sessions
  UNION ALL SELECT 2, 'viewed', SUM(viewed) FROM sessions
  UNION ALL SELECT 3, 'carted', SUM(carted) FROM sessions
  UNION ALL SELECT 4, 'checkout', SUM(checkout) FROM sessions
  UNION ALL SELECT 5, 'purchased', SUM(purchased) FROM sessions
)
SELECT stage, n,
       LAG(n) OVER (ORDER BY step) - n AS lost,
       ROUND(100.0 * n / LAG(n) OVER (ORDER BY step), 1) AS from_previous_pct
FROM funnel
ORDER BY step;

-- Weakest category and user type on View to Cart (RANK, 1 = weakest)
WITH seg AS (
  SELECT category, user_type, 100.0 * SUM(carted) / NULLIF(SUM(viewed), 0) AS view_to_cart_pct
  FROM sessions
  GROUP BY category, user_type
)
SELECT category, user_type, ROUND(view_to_cart_pct, 1) AS view_to_cart_pct,
       RANK() OVER (ORDER BY view_to_cart_pct) AS weakness_rank
FROM seg
ORDER BY weakness_rank;

-- Monthly conversion trend
SELECT SUBSTR(`date`, 1, 7) AS month, COUNT(*) AS sessions, SUM(purchased) AS orders,
       ROUND(100.0 * SUM(purchased) / COUNT(*), 2) AS conversion_pct
FROM sessions
GROUP BY SUBSTR(`date`, 1, 7)
ORDER BY month;
