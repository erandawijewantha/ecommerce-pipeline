-- Orders fact table with payments aggregated
WITH order_payments_agg AS (
    SELECT 
        order_id,
        SUM(payment_value) as total_payment,
        COUNT(*) as payment_count
    FROM {{ source('bronze', 'bronze_order_payments') }}
    GROUP BY order_id
)

SELECT 
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_customer_date,
    p.total_payment,
    p.payment_count,
    CURRENT_TIMESTAMP as _dbt_updated_at
FROM {{ source('bronze', 'bronze_orders') }} o
LEFT JOIN {{ source('bronze', 'bronze_customers') }} c
    ON o.customer_id = c.customer_id
LEFT JOIN order_payments_agg p
    ON o.order_id = p.order_id