# Analyst Access Guide - E-Commerce Data Pipeline

## 🔌 Connection Details

### Option 1: pgAdmin (Web UI)
- **URL**: http://localhost:5050
- **Email**: admin@company.com
- **Password**: [check .env file]

#### Add Server in pgAdmin:
1. Right-click "Servers" → Register → Server
2. **Name**: Analytics Database
3. **Connection Tab**:
   - Host: analytics-db (or localhost if connecting from outside Docker)
   - Port: 5432 (inside Docker) or 5433 (from host machine)
   - Database: analytics_db
   - Username: datauser
   - Password: [from .env]

### Option 2: Direct Connection (BI Tools)
```
Host: localhost
Port: 5433
Database: analytics_db
Username: analyst_readonly
Password: analyst_password
```

---

## 📊 Available Data Layers

### 🥇 GOLD Layer (START HERE)
**Pre-aggregated, analysis-ready tables**

#### `gold.daily_sales_summary`
Daily sales metrics - Use for trends, dashboards, time-series analysis
```sql
SELECT 
    sale_date,
    total_orders,
    total_customers,
    total_revenue,
    avg_order_value
FROM gold.daily_sales_summary
WHERE sale_date >= '2018-01-01'
ORDER BY sale_date DESC
LIMIT 10;
```

**Use Cases:**
- Revenue trend analysis
- Daily performance dashboards
- Month-over-month comparisons

---

#### `gold.customer_lifetime_value`
Customer segmentation and lifetime metrics
```sql
-- Customer segments breakdown
SELECT 
    customer_segment,
    COUNT(*) as customers,
    ROUND(AVG(lifetime_value), 2) as avg_ltv,
    ROUND(SUM(lifetime_value), 2) as total_revenue
FROM gold.customer_lifetime_value
GROUP BY customer_segment
ORDER BY total_revenue DESC;
```

**Use Cases:**
- Customer segmentation
- Retention analysis
- Marketing campaign targeting
- LTV calculations

---

### 🥈 SILVER Layer (Clean Data)
**Use for custom analysis when Gold tables don't meet your needs**

#### `silver.dim_customer`
Customer master data (96,096 unique customers)
```sql
SELECT * FROM silver.dim_customer LIMIT 5;
```

#### `silver.fact_orders`
Order-level data with aggregated payments (96,455 orders)
```sql
-- Orders with high value
SELECT 
    order_id,
    customer_unique_id,
    order_purchase_timestamp,
    total_payment
FROM silver.fact_orders
WHERE total_payment > 1000
ORDER BY total_payment DESC
LIMIT 10;
```

#### `silver.fact_order_items`
Line-item level detail
```sql
-- Top selling products
SELECT 
    product_category_name,
    COUNT(*) as items_sold,
    ROUND(SUM(item_total), 2) as revenue
FROM silver.fact_order_items
GROUP BY product_category_name
ORDER BY revenue DESC
LIMIT 10;
```

---

### 🥉 BRONZE Layer (Raw Data)
**Avoid using directly - use Silver/Gold instead**

Contains 8 raw tables from source system. Only use for data quality investigations.

---

## 🔄 Data Freshness

- **Update Frequency**: Manual runs (designed for daily automation)
- **Data Range**: September 2016 - August 2018
- **Last Refresh**: Check `_dbt_updated_at` column in any Silver/Gold table
```sql
SELECT MAX(_dbt_updated_at) as last_refresh
FROM gold.daily_sales_summary;
```

---

## 📈 Common Analysis Queries

### Revenue Analysis
```sql
-- Monthly revenue trend
SELECT 
    DATE_TRUNC('month', sale_date) as month,
    SUM(total_revenue) as monthly_revenue,
    SUM(total_orders) as monthly_orders
FROM gold.daily_sales_summary
GROUP BY month
ORDER BY month;
```

### Customer Behavior
```sql
-- Repeat customer analysis
SELECT 
    customer_segment,
    COUNT(*) as customers,
    ROUND(AVG(total_orders), 2) as avg_orders_per_customer,
    ROUND(AVG(lifetime_value), 2) as avg_ltv
FROM gold.customer_lifetime_value
GROUP BY customer_segment;
```

### Product Performance
```sql
-- Category performance
SELECT 
    product_category_name as category,
    COUNT(DISTINCT order_id) as orders,
    SUM(item_total) as revenue,
    AVG(item_total) as avg_item_value
FROM silver.fact_order_items
GROUP BY product_category_name
ORDER BY revenue DESC
LIMIT 20;
```

---

## 🎯 Best Practices

1. **Start with Gold tables** - Pre-aggregated for performance
2. **Use Silver for custom joins** - When Gold doesn't have what you need
3. **Avoid Bronze** - Raw data, use Silver instead
4. **Check data freshness** - Look at `_dbt_updated_at` timestamps
5. **Use WHERE clauses** - Filter dates to improve query performance

---

## ⚠️ Known Limitations

- **Date Range**: Data only covers Sep 2016 - Aug 2018
- **Customer Retention**: Only 3% repeat rate (97% one-time buyers)
- **Seller Locations**: 57 sellers (1.8%) have null city/state
- **No real-time data**: Dataset is historical snapshot

---

## 🆘 Support

**Data Quality Issues**: Check Bronze layer or contact data team
**Schema Questions**: See `docs/data_dictionary.md`
**Access Issues**: Contact data engineering team
**Feature Requests**: Submit via [your process]

---

## 🔗 Additional Resources

- Data Dictionary: `docs/data_dictionary.md`
- Architecture Diagram: `docs/architecture.md`
- GitHub Repo: [your-repo-url]