
  
    

  create  table "analytics_db"."silver_gold"."customer_lifetime_value__dbt_tmp"
  
  
    as
  
  (
    SELECT 
    c.customer_unique_id,
    c.customer_state,
    COUNT(o.order_id) as total_orders,
    SUM(o.total_payment) as lifetime_value,
    AVG(o.total_payment) as avg_order_value,
    MIN(o.order_purchase_timestamp) as first_order_date,
    MAX(o.order_purchase_timestamp) as last_order_date,
    CASE 
        WHEN COUNT(o.order_id) = 1 THEN 'One-Time'
        WHEN COUNT(o.order_id) BETWEEN 2 AND 3 THEN 'Repeat'
        ELSE 'Loyal'
    END as customer_segment,
    CURRENT_TIMESTAMP as _dbt_updated_at
FROM "analytics_db"."silver_silver"."dim_customer" c  -- CHANGED: removed 's'
LEFT JOIN "analytics_db"."silver_silver"."fact_orders" o
    ON c.customer_unique_id = o.customer_unique_id
GROUP BY c.customer_unique_id, c.customer_state
  );
  