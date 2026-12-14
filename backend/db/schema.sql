PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS exams (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    subtitle TEXT DEFAULT '',
    exam_type TEXT NOT NULL, -- full_test | mini_test | part_practice | grammar_drill | audio_word_pick
    target_score INTEGER DEFAULT 650,
    duration_minutes INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    source_tag TEXT DEFAULT 'ETS-Aligned Authentic',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS questions (
    id TEXT PRIMARY KEY,
    exam_id TEXT NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
    question_number INTEGER NOT NULL,
    part INTEGER NOT NULL, -- 1..7 for TOEIC L&R, 0 for Audio Word-Pick
    group_id TEXT DEFAULT '',
    group_title TEXT DEFAULT '',
    group_passage TEXT DEFAULT '',
    group_passage_vi TEXT DEFAULT '',
    prompt TEXT NOT NULL,
    options_json TEXT NOT NULL, -- {"A": "...", "B": "...", "C": "...", "D": "..."}
    correct_option TEXT NOT NULL,
    audio_url TEXT DEFAULT '',
    image_url TEXT DEFAULT '',
    transcript TEXT DEFAULT '',
    transcript_vi TEXT DEFAULT '',
    speaker_accents TEXT DEFAULT 'US',
    grammar_topic TEXT DEFAULT '',
    grammar_formula TEXT DEFAULT '',
    explanation_vi TEXT NOT NULL,
    distractor_analysis_json TEXT NOT NULL, -- {"A": "...", "B": "...", "C": "...", "D": "..."}
    key_vocab_json TEXT DEFAULT '[]',
    difficulty TEXT DEFAULT '650+'
);

CREATE INDEX IF NOT EXISTS idx_questions_exam_part ON questions(exam_id, part, question_number);
CREATE INDEX IF NOT EXISTS idx_questions_grammar ON questions(grammar_topic);

CREATE TABLE IF NOT EXISTS test_attempts (
    id TEXT PRIMARY KEY,
    exam_id TEXT NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
    mode TEXT DEFAULT 'exam', -- exam | practice
    listening_correct INTEGER DEFAULT 0,
    reading_correct INTEGER DEFAULT 0,
    listening_total INTEGER DEFAULT 0,
    reading_total INTEGER DEFAULT 0,
    listening_score INTEGER DEFAULT 5,
    reading_score INTEGER DEFAULT 5,
    total_score INTEGER DEFAULT 10,
    elapsed_seconds INTEGER DEFAULT 0,
    part_breakdown_json TEXT DEFAULT '{}',
    completed_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attempt_answers (
    id TEXT PRIMARY KEY,
    attempt_id TEXT NOT NULL REFERENCES test_attempts(id) ON DELETE CASCADE,
    question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    selected_option TEXT DEFAULT '',
    is_correct INTEGER DEFAULT 0,
    flagged INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS vocab_items (
    id TEXT PRIMARY KEY,
    word TEXT NOT NULL UNIQUE,
    ipa TEXT DEFAULT '',
    pos TEXT DEFAULT 'n',
    meaning_vi TEXT NOT NULL,
    example_en TEXT DEFAULT '',
    example_vi TEXT DEFAULT '',
    topic TEXT DEFAULT 'Office',
    day_number INTEGER DEFAULT 1,
    toeic_part INTEGER DEFAULT 5,
    audio_us_url TEXT DEFAULT '',
    audio_uk_url TEXT DEFAULT '',
    is_saved INTEGER DEFAULT 0,
    source_question_id TEXT DEFAULT '',
    ease_factor REAL DEFAULT 2.5,
    interval_days INTEGER DEFAULT 0,
    repetitions INTEGER DEFAULT 0,
    lapses INTEGER DEFAULT 0,
    next_review_at TEXT DEFAULT CURRENT_TIMESTAMP,
    last_reviewed_at TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_vocab_saved_due ON vocab_items(is_saved, next_review_at);
CREATE INDEX IF NOT EXISTS idx_vocab_day ON vocab_items(day_number);

CREATE TABLE IF NOT EXISTS grammar_theories (
    topic TEXT PRIMARY KEY,
    order_index INTEGER DEFAULT 1,
    summary_vi TEXT NOT NULL,
    formulas_json TEXT NOT NULL,
    signal_words_json TEXT NOT NULL,
    examples_json TEXT NOT NULL,
    traps_vi TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ipa_lessons (
    id TEXT PRIMARY KEY,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL, -- vowel | diphthong | consonant | minimal_pair
    title_vi TEXT NOT NULL,
    mouth_guide_vi TEXT NOT NULL,
    examples_json TEXT NOT NULL, -- [{"word": "...", "ipa": "...", "meaning_vi": "..."}]
    audio_us_url TEXT DEFAULT '',
    audio_uk_url TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS speaking_prompts (
    id TEXT PRIMARY KEY,
    task_type TEXT NOT NULL, -- read_aloud | describe_picture | respond_questions | respond_info | express_opinion | shadowing
    question_range TEXT NOT NULL,
    title TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    info_card_json TEXT DEFAULT '{}',
    image_url TEXT DEFAULT '',
    prep_seconds INTEGER DEFAULT 45,
    speak_seconds INTEGER DEFAULT 45,
    sample_answer TEXT NOT NULL,
    sample_audio_url TEXT DEFAULT '',
    key_phrases_json TEXT DEFAULT '[]',
    grammar_notes_vi TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS speaking_attempts (
    id TEXT PRIMARY KEY,
    prompt_id TEXT NOT NULL REFERENCES speaking_prompts(id) ON DELETE CASCADE,
    transcript_spoken TEXT DEFAULT '',
    word_accuracy REAL DEFAULT 0.0,
    wpm REAL DEFAULT 0.0,
    estimated_ets_score INTEGER DEFAULT 0,
    word_diff_json TEXT DEFAULT '[]',
    feedback_vi TEXT DEFAULT '',
    audio_recording_path TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS roadmap_items (
    id TEXT PRIMARY KEY,
    week_number INTEGER NOT NULL,
    day_number INTEGER NOT NULL,
    phase_name TEXT NOT NULL,
    title TEXT NOT NULL,
    focus_skill TEXT NOT NULL, -- listening | grammar | reading | speaking | vocab | mock_test
    description_vi TEXT NOT NULL,
    target_link TEXT NOT NULL,
    est_minutes INTEGER DEFAULT 35,
    is_completed INTEGER DEFAULT 0,
    completed_at TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS agent_reach_sources (
    id TEXT PRIMARY KEY,
    channel TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    topic TEXT DEFAULT 'TOEIC 650+',
    summary_vi TEXT DEFAULT '',
    extracted_notes_json TEXT DEFAULT '[]',
    harvested_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reminder_settings (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    enabled INTEGER DEFAULT 0,
    recipient_email TEXT DEFAULT '',
    smtp_host TEXT DEFAULT 'smtp.gmail.com',
    smtp_port INTEGER DEFAULT 587,
    smtp_user TEXT DEFAULT '',
    smtp_password TEXT DEFAULT '',
    public_app_url TEXT DEFAULT 'http://127.0.0.1:3020',
    start_date TEXT NOT NULL,
    morning_time TEXT DEFAULT '07:00',
    morning_enabled INTEGER DEFAULT 1,
    noon_time TEXT DEFAULT '12:00',
    noon_enabled INTEGER DEFAULT 1,
    afternoon_time TEXT DEFAULT '15:00',
    afternoon_enabled INTEGER DEFAULT 1,
    evening_time TEXT DEFAULT '22:00',
    evening_enabled INTEGER DEFAULT 1,
    attach_audio INTEGER DEFAULT 1,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reminder_logs (
    id TEXT PRIMARY KEY,
    sent_date TEXT NOT NULL,
    slot TEXT NOT NULL,
    study_day INTEGER DEFAULT 1,
    focus_type TEXT DEFAULT '',
    recipient_email TEXT DEFAULT '',
    subject TEXT DEFAULT '',
    status TEXT DEFAULT 'sent',
    error_message TEXT DEFAULT '',
    audio_attached INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_reminder_logs_date_slot ON reminder_logs(sent_date, slot, status);

CREATE TABLE IF NOT EXISTS writing_prompts (
    id TEXT PRIMARY KEY,
    part INTEGER NOT NULL, -- 1 (Q1-5 Picture Sentence), 2 (Q6-7 Email Response), 3 (Q8 Opinion Essay)
    question_range TEXT NOT NULL,
    title TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    keywords_json TEXT DEFAULT '[]',
    image_url TEXT DEFAULT '',
    email_context_json TEXT DEFAULT '{}',
    prep_seconds INTEGER DEFAULT 60,
    write_seconds INTEGER DEFAULT 600,
    min_words INTEGER DEFAULT 12,
    sample_answer TEXT NOT NULL,
    scoring_criteria_vi TEXT DEFAULT '',
    key_phrases_json TEXT DEFAULT '[]',
    difficulty TEXT DEFAULT '750+'
);

CREATE TABLE IF NOT EXISTS writing_attempts (
    id TEXT PRIMARY KEY,
    prompt_id TEXT NOT NULL REFERENCES writing_prompts(id) ON DELETE CASCADE,
    submitted_text TEXT NOT NULL,
    word_count INTEGER DEFAULT 0,
    keyword_hits_json TEXT DEFAULT '[]',
    grammar_score INTEGER DEFAULT 0,
    vocab_score INTEGER DEFAULT 0,
    task_score INTEGER DEFAULT 0,
    estimated_raw_score INTEGER DEFAULT 0,
    max_raw_score INTEGER DEFAULT 5,
    estimated_ets_score INTEGER DEFAULT 120,
    feedback_vi TEXT DEFAULT '',
    suggestions_json TEXT DEFAULT '[]',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_exams_type ON exams(exam_type, created_at);
CREATE INDEX IF NOT EXISTS idx_writing_part ON writing_prompts(part);

CREATE TABLE IF NOT EXISTS communication_topics (
    slug TEXT PRIMARY KEY,
    category TEXT NOT NULL, -- life | it
    order_index INTEGER DEFAULT 1,
    title_vi TEXT NOT NULL,
    title_en TEXT NOT NULL,
    level TEXT DEFAULT 'B1-B2',
    summary_vi TEXT NOT NULL,
    situation_vi TEXT NOT NULL,
    dialogue_json TEXT NOT NULL,
    speaking_tips_vi TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS communication_phrases (
    id TEXT PRIMARY KEY,
    topic_slug TEXT NOT NULL REFERENCES communication_topics(slug) ON DELETE CASCADE,
    order_index INTEGER DEFAULT 1,
    keyword TEXT NOT NULL,
    ipa TEXT DEFAULT '',
    pos TEXT DEFAULT 'phrase',
    meaning_vi TEXT NOT NULL,
    patterns_json TEXT NOT NULL,
    reflex_prompt_vi TEXT NOT NULL,
    reflex_answer_en TEXT NOT NULL,
    follow_up_en TEXT DEFAULT '',
    follow_up_vi TEXT DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_comm_topics_cat ON communication_topics(category, order_index);
CREATE INDEX IF NOT EXISTS idx_comm_phrases_topic ON communication_phrases(topic_slug, order_index);
