-- Sermons table
CREATE TABLE IF NOT EXISTS sermons (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  youtube_video_id TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  upload_date TIMESTAMPTZ NOT NULL,
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'review', 'approved', 'compiled')),
  transcript TEXT,
  theme TEXT,
  summary TEXT,
  quotes JSONB,
  art_source_url TEXT,
  pastor_name TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Compilations table
CREATE TABLE IF NOT EXISTS compilations (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  type TEXT NOT NULL CHECK (type IN ('quarterly', 'annual')),
  quarter INTEGER CHECK (quarter BETWEEN 1 AND 4),
  year INTEGER NOT NULL,
  status TEXT DEFAULT 'draft' CHECK (status IN ('draft', 'ready', 'printed')),
  pdf_url TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Compilation sermons junction
CREATE TABLE IF NOT EXISTS compilation_sermons (
  compilation_id UUID REFERENCES compilations(id) ON DELETE CASCADE,
  sermon_id UUID REFERENCES sermons(id) ON DELETE CASCADE,
  order_index INTEGER NOT NULL,
  PRIMARY KEY (compilation_id, sermon_id)
);

-- Style keeper
CREATE TABLE IF NOT EXISTS style_keeper (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  quarter INTEGER NOT NULL,
  year INTEGER NOT NULL,
  style_prompt_text TEXT NOT NULL DEFAULT 'BibleProject illustration style, warm earth tones, stylized figures, symbolic imagery, minimalist background, artbook quality',
  evaluation_notes TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  UNIQUE(quarter, year)
);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = now(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER sermons_updated_at BEFORE UPDATE ON sermons
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER style_keeper_updated_at BEFORE UPDATE ON style_keeper
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- Indexes
CREATE INDEX IF NOT EXISTS sermons_status ON sermons(status);
CREATE INDEX IF NOT EXISTS sermons_upload_date ON sermons(upload_date DESC);
CREATE INDEX IF NOT EXISTS compilations_year_type ON compilations(year, type);
CREATE INDEX IF NOT EXISTS compilation_sermons_sermon_id ON compilation_sermons(sermon_id);
CREATE INDEX IF NOT EXISTS style_keeper_year ON style_keeper(year);