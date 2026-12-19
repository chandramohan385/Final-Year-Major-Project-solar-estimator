import os
import sys
import tempfile

# Must be set before the app is imported, so tests never write to the real scan history
os.environ["SOLAR_DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ.pop("SUPABASE_URL", None)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
