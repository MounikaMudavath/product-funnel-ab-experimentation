-- 1. Session-Level E-Commerce Funnel Conversion View
CREATE OR REPLACE VIEW product_analytics.vw_funnel_conversion AS
WITH session_flags AS (
    SELECT
        session_id,
        MAX(device) AS device,
        MAX(channel) AS channel,
        MAX(CASE WHEN event = 'view' THEN 1 ELSE 0 END) AS has_view,
        MAX(CASE WHEN event = 'addtocart' THEN 1 ELSE 0 END) AS has_cart,
        MAX(CASE WHEN event = 'transaction' THEN 1 ELSE 0 END) AS has_purchase
    FROM product_analytics.funnel_events
    GROUP BY session_id
)
SELECT
    device,
    channel,
    COUNT(*) AS view_sessions,
    SUM(has_cart) AS cart_sessions,
    SUM(has_purchase) AS purchase_sessions,
    ROUND((100.0 * SUM(has_cart) / COUNT(*))::numeric, 2) AS view_to_cart_pct,
    ROUND((100.0 * SUM(has_purchase) / NULLIF(SUM(has_cart), 0))::numeric, 2) AS cart_to_purchase_pct,
    ROUND((100.0 * (1.0 - (1.0 * SUM(has_purchase) / NULLIF(SUM(has_cart), 0))))::numeric, 2) AS cart_dropoff_pct,
    ROUND((100.0 * SUM(has_purchase) / COUNT(*))::numeric, 2) AS overall_conversion_pct
FROM session_flags
GROUP BY device, channel;

-- 2. A/B Experiment Retention Summary View
CREATE OR REPLACE VIEW product_analytics.vw_ab_experiment_summary AS
SELECT
    version,
    COUNT(*) AS user_count,
    ROUND((100.0 * COUNT(*) / SUM(COUNT(*)) OVER ())::numeric, 2) AS traffic_split_pct,
    ROUND(AVG(sum_gamerounds)::numeric, 2) AS avg_game_rounds,
    ROUND((100.0 * AVG(retention_1::int))::numeric, 2) AS day1_retention_pct,
    ROUND((100.0 * AVG(retention_7::int))::numeric, 2) AS day7_retention_pct
FROM product_analytics.ab_experiment
GROUP BY version;
