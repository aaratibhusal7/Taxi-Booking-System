
import mysql.connector
from mysql.connector import Error
def connect_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="MyNewPassword@123",
            database="taxi_booking_system"
        )

        return connection
    except Error as error:
        print("Database connection error:", error)
        return None
# Test the connection
if __name__ == "__main__":
    db = connect_db()

    if db and db.is_connected():
        print("Successfully connected to Taxi Booking System database!")
        db.close()
