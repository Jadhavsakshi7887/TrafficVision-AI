
import psycopg2

try:
    # Connect to PostgreSQL
    connection = psycopg2.connect(
        host="localhost",
        database="vehicle_analytics",
        user="vehicle_user",
        password="vehicle_pass",
        port="5432"
    )

    print("Successfully connected to PostgreSQL!")

    cursor = connection.cursor()

    # Create vehicle events table
    create_table_query = """
    CREATE TABLE IF NOT EXISTS vehicle_events (
        id BIGSERIAL PRIMARY KEY,
        track_id INTEGER NOT NULL,
        vehicle_type VARCHAR(30) NOT NULL,
        vehicle_color VARCHAR(30),
        direction VARCHAR(20),
        camera_id VARCHAR(100) DEFAULT 'camera_1',
        crossed_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
    );
    """

    cursor.execute(create_table_query)
    connection.commit()

    print("Vehicle events table created successfully!")

    cursor.close()
    connection.close()

    print("Database connection closed.")

except Exception as error:
    print("Database error:", error)
