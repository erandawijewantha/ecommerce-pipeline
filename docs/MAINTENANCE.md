# Data Pipeline Maintenance Guide

## 🚀 Running the Pipeline

### Full Pipeline Run (Bronze → Silver → Gold)
```bash
# 1. Load Bronze layer
docker exec -it bronze-etl python /app/load_to_bronze.py

# 2. Transform to Silver & Gold
docker exec -it dbt-transform dbt run

# 3. Run data quality tests
docker exec -it dbt-transform dbt test
```

### Incremental Updates
```bash
# Only update Silver/Gold (if Bronze already loaded)
docker exec -it dbt-transform dbt run --models silver.* gold.*
```

---

## 🔍 Monitoring & Validation

### Check Pipeline Health
```bash
# View Bronze logs
cat logs/bronze_load.log

# Check table counts
docker exec -it analytics-database psql -U datauser -d analytics_db -c "
SELECT 
    schemaname,
    COUNT(*) as table_count,
    SUM(n_live_tup) as total_rows
FROM pg_stat_user_tables
WHERE schemaname IN ('bronze', 'silver', 'gold')
GROUP BY schemaname
ORDER BY schemaname;
"
```

### Expected Row Counts
```
bronze.bronze_customers:       99,441
bronze.bronze_orders:          96,455
bronze.bronze_order_items:    112,650
bronze.bronze_order_payments: 103,887

silver.dim_customer:           96,096
silver.fact_orders:            96,455
silver.fact_order_items:      112,650

gold.daily_sales_summary:         612
gold.customer_lifetime_value:  96,096
```

---

## 🐛 Troubleshooting

### Issue: Bronze load fails
```bash
# Check Bronze database is running
docker-compose ps bronze-db

# Check Bronze logs
docker logs bronze-etl

# Restart Bronze
docker-compose restart bronze-db bronze-etl
```

### Issue: dbt models fail
```bash
# Check dbt connection
docker exec -it dbt-transform dbt debug

# Check specific model
docker exec -it dbt-transform dbt run --models silver.fact_orders

# View compiled SQL
cat dbt/target/compiled/ecommerce/models/silver/fact_orders.sql
```

### Issue: Database connection errors
```bash
# Restart all services
docker-compose restart

# Check network
docker network inspect ecommerce-pipeline_data-net

# Check environment variables
docker exec -it dbt-transform env | grep DB
```

---

## 🔄 Updating the Pipeline

### Adding New dbt Models
1. Create `.sql` file in `dbt/models/silver/` or `dbt/models/gold/`
2. Run: `docker exec -it dbt-transform dbt run --models <model_name>`
3. Test: `docker exec -it dbt-transform dbt test --models <model_name>`

### Modifying Existing Models
1. Edit the `.sql` file
2. Run: `docker exec -it dbt-transform dbt run --models <model_name> --full-refresh`

### Adding Data Quality Tests
Edit `dbt/models/silver/schema.yml`:
```yaml
models:
  - name: fact_orders
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
      - name: total_payment
        tests:
          - not_null
```

---

## 🗂️ Backup & Recovery

### Backup Database
```bash
# Backup all schemas
docker exec -it analytics-database pg_dump -U datauser -d analytics_db -F c -f /tmp/backup.dump

# Copy to host
docker cp analytics-database:/tmp/backup.dump ./backups/analytics_db_$(date +%Y%m%d).dump
```

### Restore Database
```bash
# Copy backup to container
docker cp ./backups/backup.dump analytics-database:/tmp/restore.dump

# Restore
docker exec -it analytics-database pg_restore -U datauser -d analytics_db -c /tmp/restore.dump
```

---

## 📊 Performance Optimization

### Add Indexes (if queries are slow)
```sql
-- On analytics database
CREATE INDEX idx_orders_customer ON silver.fact_orders(customer_unique_id);
CREATE INDEX idx_orders_date ON silver.fact_orders(order_purchase_timestamp);
CREATE INDEX idx_items_product ON silver.fact_order_items(product_id);
```

### Vacuum Database
```bash
docker exec -it analytics-database psql -U datauser -d analytics_db -c "VACUUM ANALYZE;"
```

---

## 🔐 Security

### Rotate Passwords
1. Update `.env` file with new passwords
2. Restart services: `docker-compose down && docker-compose up -d`
3. Update analyst credentials

### Grant Access to New Users
```sql
CREATE USER new_analyst WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE analytics_db TO new_analyst;
GRANT USAGE ON SCHEMA silver, gold TO new_analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA silver, gold TO new_analyst;
```

---

## 📅 Scheduled Maintenance

### Daily Tasks (if automated)
- Run full pipeline
- Check logs for errors
- Validate row counts

### Weekly Tasks
- Review query performance
- Check disk space
- Backup database

### Monthly Tasks
- Review and optimize slow queries
- Update documentation
- Security audit