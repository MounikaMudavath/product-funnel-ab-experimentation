-- 1. Device-Level Checkout Drop-Off Comparison
SELECT
    device,
    SUM(view_sessions) AS total_views,
    SUM(cart_sessions) AS total_carts,
    SUM(purchase_sessions) AS total_purchases,
    ROUND((100.0 * SUM(cart_sessions) / SUM(view_sessions))::numeric, 2) AS view_to_cart_pct,
    ROUND((100.0 * (1.0 - (1.0 * SUM(purchase_sessions) / NULLIF(SUM(cart_sessions), 0))))::numeric, 2) AS cart_dropoff_pct,
    ROUND((100.0 * SUM(purchase_sessions) / SUM(view_sessions))::numeric, 2) AS overall_conv_pct
FROM product_analytics.vw_funnel_conversion
GROUP BY device
ORDER BY total_views DESC;

-- 2. Acquisition Channel Performance Ranking
SELECT
    channel,
    SUM(view_sessions) AS sessions,
    SUM(purchase_sessions) AS purchases,
    ROUND((100.0 * SUM(purchase_sessions) / SUM(view_sessions))::numeric, 2) AS conversion_pct
FROM product_analytics.vw_funnel_conversion
GROUP BY channel
ORDER BY conversion_pct DESC;

-- 3. A/B Variant Retention Scorecard
SELECT * FROM product_analytics.vw_ab_experiment_summary ORDER BY version;
