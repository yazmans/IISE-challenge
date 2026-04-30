"""Initialize database"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from database import Database

if __name__ == "__main__":
    db = Database()
    db.init_db()
    db.seed_data()
    print("\n✓ Database initialized successfully!")
