from flask import Flask, jsonify
import os
import mysql.connector
from datetime import datetime

app = Flask(__name__)

# Database configuration from environment variables
DB_HOST = os.getenv('DB_HOST', 'db')
DB_USER = os.getenv('DB_USER', 'appuser')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'changeme')
DB_NAME = os.getenv('DB_NAME', 'appdb')

def get_db_connection():
    """Create and return a database connection."""
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'service': 'backend'}), 200

@app.route('/api', methods=['GET'])
def index():
    """Main API endpoint that greets from DB."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 'Hello from MySQL via Flask!'")
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'message': row[0]
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/time', methods=['GET'])
def get_time():
    """Fetch current server time from MySQL database."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get current timestamp from MySQL
        cur.execute("SELECT NOW() as server_time, DATABASE() as db_name, VERSION() as mysql_version")
        row = cur.fetchone()
        
        cur.close()
        conn.close()
        
        if row:
            return jsonify({
                'status': 'success',
                'server_time': str(row[0]),
                'database': row[1],
                'mysql_version': row[2],
                'message': 'Time fetched from MySQL database'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Could not fetch time from database'
            }), 500
            
    except mysql.connector.Error as err:
        return jsonify({
            'status': 'error',
            'message': f'Database error: {str(err)}'
        }), 500
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Server error: {str(e)}'
        }), 500

@app.route('/api/info', methods=['GET'])
def info():
    """Get application information."""
    return jsonify({
        'app_name': '3-Tier LEMP Application',
        'version': '1.0.0',
        'endpoints': {
            '/api': 'Main greeting endpoint',
            '/api/health': 'Health check',
            '/api/time': 'Get MySQL server time',
            '/api/info': 'Application information'
        }
    }), 200

if __name__ == '__main__':
    # Development server (not used in production with Gunicorn)
    app.run(host='0.0.0.0', port=8000, debug=True)