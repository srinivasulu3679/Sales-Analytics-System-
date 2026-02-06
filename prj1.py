import oracledb
import csv
import pandas as pd

conn_params = {
    "user": "system",
    "password": "1234",
    "dsn": "localhost:1521/xe"
}

try:
    connection = oracledb.connect(**conn_params)
    cursor = connection.cursor()

    data_to_insert = []
    with open('sales_data.csv', mode='r', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            # We map the CSV keys (with spaces/caps) to the correct order for our SQL
            clean_row = (
                int(row['Order ID']),  # Matches 'Order ID'
                row['Date'],         # Matches 'Date'
                row['Product'],         # Matches 'Product'
                int(row['Quantity']),   # Matches 'Quantity'
                float(row['Price']),    # Matches 'Price'
                row['City']             # Matches 'City'
            )
            data_to_insert.append(clean_row)

    sql = """
    INSERT INTO sales (order_id, order_date, product, quantity, price, city)
    VALUES (:1, TO_DATE(:2, 'YYYY-MM-DD'), :3, :4, :5, :6)
    """
    
    cursor.executemany(sql, data_to_insert)
    connection.commit()
    print(f"Success! {cursor.rowcount} rows inserted into the 'sales' table.")
    

    print("\n" + "="*40)
    print("    BUSINESS INSERT REPORT")
    print("="*40)

    df_revenue = pd.read_sql("SELECT SUM(quantity * price) AS TOTAL_REVENUE FROM   sales", connection )
    total_rev  =  df_revenue['TOTAL_REVENUE'].iloc[0]
    print(f"TOTAL REVENUE:  ${total_rev:,.2f}")


    query_monthly = """
        SELECT TRUNC(order_date, 'MM') AS MONTH, 
               SUM(quantity * price) AS REVENUE
        FROM sales
        GROUP BY TRUNC(order_date, 'MM')
        ORDER BY MONTH"""
    df_monthly =  pd.read_sql(query_monthly, connection)
    print("\n---   Monthly Sales Trend")
    print(df_monthly)

    query_city  =  """SELECT city, SUM(quantity * price) AS REVENUE
        FROM sales
        GROUP BY city
        ORDER BY REVENUE DESC"""
    
    df_city  = pd.read_sql(query_city,  connection)
    print("\n---   City   wise Sales ")
    print(df_city)

    query_product =  """ SELECT product, SUM(quantity) AS UNITS_SOLD
        FROM sales
        GROUP BY product
        ORDER BY UNITS_SOLD DESC """
    
    df_product = pd.read_sql(query_product,  connection)
    print("\n--- Top Selling Products ---")
    print(df_product)

except oracledb.Error as e:
    print(f"Oracle Error: {e}")
except ValueError as e:
    print(f"Data conversion error: {e}. Check if numbers or dates are formatted correctly.")
except KeyError as e:
    print(f"Still a header mismatch! Python couldn't find: {e}")
finally:
    if 'cursor' in locals(): cursor.close()
    if 'connection' in locals(): connection.close()