-- Session-Level E-Commerce Funnel Conversion & Cart Drop-Off Analysis
WITH session_flags AS (
    SELECT
        session_id,
        MAX(device) AS device,
        MAX(channel) AS channel,
        MAX(CASE WHEN event = 'view' THEN 1 ELSE 0 END) AS has_view,
        MAX(CASE WHEN event = 'addtocart' THEN 1 ELSE 0 END) AS has_cart,
        MAX(CASE WHEN event = 'transaction' THEN 1 ELSE 0 END) AS has_purchase
    FROM events
    GROUP BY session_id
)
SELECT
    device,
    channel,
    COUNT(*) AS view_sessions,
    SUM(has_cart) AS cart_sessions,
    SUM(has_purchase) AS purchase_sessions,
    ROUND(100.0 * SUM(has_cart) / COUNT(*), 2) AS view_to_cart_pct,
    ROUND(100.0 * SUM(has_purchase) / NULLIF(SUM(has_cart), 0), 2) AS cart_to_purchase_pct,
    ROUND(100.0 * (1.0 - (1.0 * SUM(has_purchase) / NULLIF(SUM(has_cart), 0))), 2) AS cart_dropoff_pct
FROM session_flags
GROUP BY device, channel
ORDER BY view_sessions DESC;
