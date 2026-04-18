import pymysql

def create_database():
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='12345'
        )
        
        cursor = connection.cursor()
        
        cursor.execute("CREATE DATABASE IF NOT EXISTS ai_job_attendense_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        print("Database 'ai_job_attendense_db' created successfully or already exists!")
        
        cursor.close()
        connection.close()
        
        return True
    except Exception as e:
        print(f"Error creating database: {e}")
        return False

if __name__ == "__main__":
    create_database()
