
  
    

  create  table "analytics_db"."silver_silver"."dim_customer__dbt_tmp"
  
  
    as
  
  (
    -- Customer dimension with deduplication
SELECT DISTINCT
    customer_unique_id,
    -- Get most recent customer_id for this unique customer
    FIRST_VALUE(customer_id) OVER (
        PARTITION BY customer_unique_id 
        ORDER BY customer_id DESC
    ) as customer_id,
    FIRST_VALUE(customer_zip_code_prefix) OVER (
        PARTITION BY customer_unique_id 
        ORDER BY customer_id DESC
    ) as customer_zip_code_prefix,
    FIRST_VALUE(customer_city) OVER (
        PARTITION BY customer_unique_id 
        ORDER BY customer_id DESC
    ) as customer_city,
    FIRST_VALUE(customer_state) OVER (
        PARTITION BY customer_unique_id 
        ORDER BY customer_id DESC
    ) as customer_state,
    CURRENT_TIMESTAMP as _dbt_updated_at
FROM "analytics_db"."bronze"."bronze_customers"
  );
  