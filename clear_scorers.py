import sqlite3
import os

DB_PATH = 'data/epl.db'

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Clear scorers table
    cursor.execute('DELETE FROM scorers')
    
    # Reset auto-increment counter
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='scorers'")
    
    conn.commit()
    conn.close()
    
    print('✅ Scorers table cleared successfully!')
    
    # Verify it's empty
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM scorers')
    count = cursor.fetchone()[0]
    conn.close()
    print(f'📊 Scorers now has {count} entries.')
    
except Exception as e:
    print(f'❌ Error: {e}')
    