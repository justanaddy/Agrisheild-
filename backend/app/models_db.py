# Foreign keys let SQLite remove dependent records when a field is deleted.
schema = """
CREATE TABLE IF NOT EXISTS fields(
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, owner_name TEXT,
 crop TEXT, latitude REAL, longitude REAL, area_hectares REAL,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS risk_predictions(
 id INTEGER PRIMARY KEY AUTOINCREMENT, field_id INTEGER REFERENCES fields(id) ON DELETE CASCADE,
 rainfall REAL, temperature REAL, humidity REAL, soil_moisture REAL, ndvi REAL,
 predicted_yield REAL, risk_level TEXT, risk_score REAL, model_name TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS alerts(
 id INTEGER PRIMARY KEY AUTOINCREMENT, field_id INTEGER REFERENCES fields(id) ON DELETE CASCADE,
 severity TEXT, risk_level TEXT, risk_score REAL, message TEXT, channels TEXT,
 acknowledged INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""
