import pymysql

try:
    connection = pymysql.connect(
        host='127.0.0.1',   # Use 127.0.0.1 instead of localhost
        user='root',
        password='kala@2004',  # leave '' if no password
        database='smart_library',
        port=3306,
        cursorclass=pymysql.cursors.DictCursor
    )
    print("Connected to MySQL80 successfully!")
    connection.close()
except pymysql.err.OperationalError as e:
    print("Connection failed:", e)
