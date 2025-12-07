"""
Bronze Layer ETL - Load to analytics_db.bronze schema
"""
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text
import logging
from datetime import datetime
import os
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/logs/bronze_load.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# CHANGED: Point to analytics-db instead
ANALYTICS_HOST = 'analytics-db'
DB_USER = os.getenv('DB_USER', 'datauser')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_NAME = 'analytics_db'

DB_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{ANALYTICS_HOST}:5432/{DB_NAME}"
DATA_DIR = '/data/raw'

FILE_MAPPINGS = {
    'CUSTOMERS.csv': 'bronze.bronze_customers',
    'GEO_LOCATION.csv': 'bronze.bronze_geolocation',# CHANGED: Added bronze. prefix
    'ORDER_ITEMS.csv': 'bronze.bronze_order_items',
    'ORDER_PAYMENTS.csv': 'bronze.bronze_order_payments',
    'ORDER_REVIEW_RATINGS.csv': 'bronze.bronze_order_reviews',
    'ORDERS.csv': 'bronze.bronze_orders',
    'PRODUCTS.csv': 'bronze.bronze_products',
    'SELLERS.csv': 'bronze.bronze_sellers',
}

DATE_COLUMNS = {
    'bronze.bronze_orders': {
        'columns': [
            'order_purchase_timestamp',
            'order_approved_at',
            'order_delivered_carrier_date',
            'order_delivered_customer_date',
            'order_estimated_delivery_date'
        ],
        'format': '%m/%d/%Y %H:%M'
    },
    'bronze.bronze_order_reviews': {
        'columns': [
            'review_creation_date',
            'review_answer_timestamp'
        ],
        'format': '%m/%d/%Y %H:%M'
    }
}

def parse_dates(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Parse date columns"""
    if table_name not in DATE_COLUMNS:
        return df
    
    config = DATE_COLUMNS[table_name]
    for col in config['columns']:
        if col in df.columns:
            try:
                logger.info(f"  Parsing {col}...")
                df[col] = pd.to_datetime(df[col], format=config['format'], errors='coerce')
                null_count = df[col].isna().sum()
                if null_count > 0:
                    logger.warning(f"    {null_count} dates failed to parse")
            except Exception as e:
                logger.error(f"    Error: {str(e)}")
    return df

def load_csv_to_bronze(csv_file: str, table_name: str, engine) -> dict:
    """Load single CSV to Bronze schema"""
    try:
        filepath = os.path.join(DATA_DIR, csv_file)
        logger.info(f"\n{'='*70}")
        logger.info(f"Loading: {csv_file} → {table_name}")
        
        if not os.path.exists(filepath):
            logger.error(f"File not found: {filepath}")
            return {'status': 'failed', 'table': table_name, 'error': 'File not found'}
        
        df = pd.read_csv(filepath)
        logger.info(f"Read {len(df):,} rows")
        
        df.columns = [col.lower() for col in df.columns]
        df = parse_dates(df, table_name)
        
        df['_ingestion_timestamp'] = datetime.now()
        df['_source_file'] = csv_file
        df['_row_number'] = range(1, len(df) + 1)
        
        # CHANGED: Added schema parameter
        schema, table = table_name.split('.')
        
        start = datetime.now()
        df.to_sql(
            name=table,
            con=engine,
            schema=schema,  # ADDED
            if_exists='replace',
            index=False,
            method='multi',
            chunksize=1000
        )
        
        duration = (datetime.now() - start).total_seconds()
        logger.info(f"✅ SUCCESS: {len(df):,} rows in {duration:.2f}s")
        
        return {'status': 'success', 'table': table_name, 'rows': len(df), 'duration': duration}
        
    except Exception as e:
        logger.error(f"❌ FAILED: {str(e)}")
        return {'status': 'failed', 'table': table_name, 'error': str(e)}

def main():
    """Main execution"""
    logger.info("BRONZE LAYER ETL STARTED")
    
    try:
        logger.info(f"Connecting to {ANALYTICS_HOST}...")
        engine = create_engine(DB_URL)
        
        # ADDED: Create bronze schema
        with engine.connect() as conn:
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS bronze;"))
            conn.commit()
            logger.info("✅ Bronze schema ready")
        
    except Exception as e:
        logger.error(f"Connection failed: {str(e)}")
        sys.exit(1)
    
    results = []
    for csv_file, table_name in FILE_MAPPINGS.items():
        result = load_csv_to_bronze(csv_file, table_name, engine)
        results.append(result)
    
    success = sum(1 for r in results if r['status'] == 'success')
    total_rows = sum(r.get('rows', 0) for r in results)
    
    logger.info(f"\n✅ Success: {success}/{len(results)}")
    logger.info(f"📊 Total rows: {total_rows:,}")
    
    for r in results:
        if r['status'] == 'success':
            logger.info(f"  ✅ {r['table']}: {r['rows']:,} rows")
        else:
            logger.error(f"  ❌ {r['table']}: {r.get('error')}")

if __name__ == "__main__":
    main()