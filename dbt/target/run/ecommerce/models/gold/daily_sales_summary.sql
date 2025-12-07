
  
    

  create  table "analytics_db"."silver_gold"."daily_sales_summary__dbt_tmp"
  
  
    as
  
  (
    SELECT 
    DATE(o.order_purchase_timestamp) as sale_date,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT o.customer_unique_id) as total_customers,
    SUM(o.total_payment) as total_revenue,
    AVG(o.total_payment) as avg_order_value,
    CURRENT_TIMESTAMP as _dbt_updated_at
FROM "analytics_db"."silver_silver"."fact_orders" o
WHERE o.order_purchase_timestamp IS NOT NULL
GROUP BY DATE(o.order_purchase_timestamp)
  );
  