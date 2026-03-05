# MySQL MCP Tool

This is a Model Context Protocol (MCP) tool for reading data from MySQL databases. It allows Large Language Models (LLMs) to execute secure, read-only SQL queries against your database.

## Features

- **Read-only Access**: Only allows `SELECT` and `SHOW` statements to ensure data safety.
- **Secure Configuration**: Uses `.env` file for database credentials.
- **JSON Output**: Returns query results in JSON format for easy parsing by LLMs.
- **SSL Support**: Supports SSL connections for cloud databases (like TiDB).

## Installation

1.  Clone this repository.
2.  Install dependencies:
    ```bash
    uv sync
    ```

## Configuration

1.  Copy `.env.example` to `.env`:
    ```bash
    cp .env.example .env
    ```
2.  Edit `.env` with your MySQL database credentials:

    ```ini
    MYSQL_HOST=localhost
    MYSQL_PORT=3306
    MYSQL_USER=your_username
    MYSQL_PASSWORD=your_password
    MYSQL_DATABASE=your_database
    
    # Optional: SSL Configuration
    MYSQL_USE_SSL=false
    MYSQL_SSL_CA=/path/to/ca-cert.pem
    ```

## Usage

Run the MCP server:

```bash
mcp run main.py
```

## Tools

### `read_sql`

Executes a SQL query and returns the results as JSON.

-   **Arguments**:
    -   `query_sql` (string): The SQL query to execute (e.g., "SELECT * FROM users LIMIT 10").
-   **Returns**:
    -   JSON string of the query results.
