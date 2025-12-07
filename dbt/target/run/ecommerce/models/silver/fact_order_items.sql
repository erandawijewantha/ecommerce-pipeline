
  
    

  create  table "analytics_db"."silver_silver"."fact_order_items__dbt_tmp"
  
  
    as
  
  (
    -- Order items with product and seller info
SELECT 
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,
    oi.price,
    oi.freight_value,
    oi.price + oi.freight_value as item_total,
    p.product_category_name,
    COALESCE(s.seller_city, 'Unknown') as seller_city,
    COALESCE(s.seller_state, 'Unknown') as seller_state,
    CURRENT_TIMESTAMP as _dbt_updated_at
FROM "analytics_db"."bronze"."bronze_order_items" oi
LEFT JOIN "analytics_db"."bronze"."bronze_products" p
    ON oi.product_id = p.product_id
LEFT JOIN "analytics_db"."bronze"."bronze_sellers" s
    ON oi.seller_id = s.seller_id
  );
  