import os
import sys
import json
from types import SimpleNamespace
from urllib.parse import quote_plus
from dotenv import load_dotenv
from sqlalchemy import create_engine
import pandas as pd
from mcp.server.fastmcp import FastMCP

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("mysql-mcp")

def get_connect_args(configs):
    """
    Get database connection arguments, supporting SSL and other generic configurations
    """
    connect_args = {}
    
    # Check if SSL is required
    use_ssl = getattr(configs, 'use_ssl', False)
    
    # TiDB defaults to using SSL if specified or if db_type is tidb (though here we simplify)
    if use_ssl:
        ssl_ca = getattr(configs, 'ssl_ca', '')
        if ssl_ca:
            connect_args = {
                'ssl': {
                    'ca': ssl_ca,
                    'check_hostname': False,
                    'verify_identity': False
                }
            }
    
    return connect_args

def get_mysql_config():
    """Create a config object from environment variables."""
    return SimpleNamespace(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", ""),
        use_ssl=os.getenv("MYSQL_USE_SSL", "false").lower() == "true",
        ssl_ca=os.getenv("MYSQL_SSL_CA", ""),
    )

def execute_query(sql, configs):
    """
    Execute SQL query and return DataFrame
    """
    try:
        cf_port = configs.port
    except:
        cf_port = 3306
        
    # URL-encode the password to handle special characters
    password_encoded = quote_plus(configs.password)
    
    # Get connection arguments
    connect_args = get_connect_args(configs)
    
    # Create engine
    connection_string = f'mysql+pymysql://{configs.user}:{password_encoded}@{configs.host}:{cf_port}/{configs.database}'
    engine = create_engine(connection_string, connect_args=connect_args)
    
    # Connect and read
    conn = engine.raw_connection()
    try:
        df = pd.read_sql(sql, conn)
        return df
    finally:
        conn.close()

@mcp.tool()
def read_sql(query_sql: str) -> str:
    """
    Execute a read-only SQL query on the configured MySQL database.
    Only SELECT and SHOW statements are allowed for safety.
    
    Args:
        query_sql: The SQL query to execute (e.g., "SELECT * FROM users LIMIT 10")
        
    Returns:
        A JSON string representation of the query result.
    """
    # Basic security check for read-only
    normalized_sql = query_sql.strip().upper()
    if not (normalized_sql.startswith("SELECT") or normalized_sql.startswith("SHOW")):
        return "Error: Only SELECT and SHOW statements are allowed in this read-only tool."

    try:
        config = get_mysql_config()
        
        df = execute_query(query_sql, config)
        
        if df is None or df.empty:
            return "[]"
            
        # Convert DataFrame to JSON string
        # orient='records' creates a list of dicts: [{'col1': val1, 'col2': val2}, ...]
        result_json = df.to_json(orient="records", date_format="iso", force_ascii=False)
        return result_json
    except Exception as e:
        return f"Error executing query: {str(e)}"

def main():
    """Entry point for the package."""
    mcp.run()

if __name__ == "__main__":
    main()
