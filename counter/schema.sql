CREATE TABLE IF NOT EXISTS site_stats (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  pv INTEGER NOT NULL DEFAULT 0,
  uv INTEGER NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO site_stats (id, pv, uv) VALUES (1, 0, 0);

CREATE TABLE IF NOT EXISTS visitors (
  vid TEXT PRIMARY KEY,
  first_seen TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS views (
  view_id TEXT PRIMARY KEY,
  vid TEXT NOT NULL,
  path TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_views_vid ON views(vid);
CREATE INDEX IF NOT EXISTS idx_views_created ON views(created_at);
-- 覆盖 (path, vid)：readPageStats 的 COUNT(*) / COUNT(DISTINCT vid) 避免全表扫描
CREATE INDEX IF NOT EXISTS idx_views_path_vid ON views(path, vid);
