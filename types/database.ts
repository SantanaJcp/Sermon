export type SermonStatus = 'pending' | 'processing' | 'review' | 'approved' | 'compiled'
export type CompilationType = 'quarterly' | 'annual'
export type CompilationStatus = 'draft' | 'ready' | 'printed'

export interface Sermon {
  id: string
  youtube_video_id: string
  title: string
  upload_date: string
  status: SermonStatus
  transcript: string | null
  theme: string | null
  summary: string | null
  quotes: string[] | null
  art_source_url: string | null
  pastor_name: string | null
  created_at: string
  updated_at: string
}

export interface Compilation {
  id: string
  type: CompilationType
  quarter: number | null
  year: number
  status: CompilationStatus
  pdf_url: string | null
  created_at: string
}

export interface CompilationSermon {
  compilation_id: string
  sermon_id: string
  order_index: number
}

export interface StyleKeeper {
  id: string
  quarter: number
  year: number
  style_prompt_text: string
  evaluation_notes: string | null
  created_at: string
  updated_at: string
}