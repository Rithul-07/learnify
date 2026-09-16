-- Learnify Database Schema (PostgreSQL)

-- ============================================
-- USERS
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- ============================================
-- CATEGORIES
-- ============================================
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE,
    slug VARCHAR(80) NOT NULL UNIQUE,
    icon VARCHAR(50) DEFAULT '📚'
);

-- ============================================
-- COURSES
-- ============================================
CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    thumbnail VARCHAR(500) DEFAULT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    level VARCHAR(20) NOT NULL DEFAULT 'beginner' CHECK (level IN ('beginner', 'intermediate', 'advanced')),
    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published')),
    admin_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_courses_category ON courses(category_id);
CREATE INDEX IF NOT EXISTS idx_courses_status ON courses(status);
CREATE INDEX IF NOT EXISTS idx_courses_level ON courses(level);

-- ============================================
-- SECTIONS
-- ============================================
CREATE TABLE IF NOT EXISTS sections (
    id SERIAL PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    position INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_sections_course ON sections(course_id);

-- ============================================
-- LESSONS
-- ============================================
CREATE TABLE IF NOT EXISTS lessons (
    id SERIAL PRIMARY KEY,
    section_id INTEGER NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    video_url VARCHAR(500) DEFAULT NULL,
    duration INTEGER DEFAULT 0,
    position INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_lessons_section ON lessons(section_id);
CREATE INDEX IF NOT EXISTS idx_lessons_course ON lessons(course_id);

-- ============================================
-- ENROLLMENTS
-- ============================================
CREATE TABLE IF NOT EXISTS enrollments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    enrolled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP DEFAULT NULL,
    UNIQUE (user_id, course_id)
);
CREATE INDEX IF NOT EXISTS idx_enrollments_user ON enrollments(user_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_course ON enrollments(course_id);

-- ============================================
-- LESSON PROGRESS
-- ============================================
CREATE TABLE IF NOT EXISTS lesson_progress (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    completed_at TIMESTAMP DEFAULT NULL,
    UNIQUE (user_id, lesson_id)
);
CREATE INDEX IF NOT EXISTS idx_progress_user_course ON lesson_progress(user_id, course_id);

-- ============================================
-- CERTIFICATES
-- ============================================
CREATE TABLE IF NOT EXISTS certificates (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cert_code VARCHAR(50) NOT NULL UNIQUE,
    UNIQUE (user_id, course_id)
);
CREATE INDEX IF NOT EXISTS idx_cert_code ON certificates(cert_code);

-- ============================================
-- SEED CATEGORIES
-- ============================================
INSERT INTO categories (name, slug, icon) VALUES
('Web Development',  'web-development',  '🌐'),
('Python',           'python',           '🐍'),
('JavaScript',       'javascript',       '⚡'),
('Data Science',     'data-science',     '📊'),
('Mobile Dev',       'mobile-dev',       '📱'),
('DevOps',           'devops',           '🔧'),
('Databases',        'databases',        '🗄️'),
('UI/UX Design',     'ui-ux-design',     '🎨')
ON CONFLICT (slug) DO NOTHING;

-- ============================================
-- DATABASE TRIGGERS
-- ============================================

-- 1) Trigger function to auto-generate certificate code when a course is completed
CREATE OR REPLACE FUNCTION after_enrollment_update_func()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.completed_at IS NOT NULL AND OLD.completed_at IS NULL THEN
        INSERT INTO certificates (user_id, course_id, cert_code)
        VALUES (
            NEW.user_id, 
            NEW.course_id, 
            'CERT-' || NEW.user_id || '-' || NEW.course_id || '-' || substr(md5(random()::text), 1, 8)
        )
        ON CONFLICT (user_id, course_id) DO NOTHING;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER after_enrollment_update
AFTER UPDATE ON enrollments
FOR EACH ROW
EXECUTE FUNCTION after_enrollment_update_func();

-- 2) Update enrollment completion when all lessons are finished
CREATE OR REPLACE FUNCTION after_lesson_progress_update_func()
RETURNS TRIGGER AS $$
DECLARE
    total_lessons INTEGER := 0;
    completed_lessons INTEGER := 0;
BEGIN
    IF NEW.completed = TRUE AND OLD.completed = FALSE THEN
        SELECT COUNT(*) INTO total_lessons 
        FROM lessons 
        WHERE course_id = NEW.course_id;
        
        SELECT COUNT(*) INTO completed_lessons 
        FROM lesson_progress 
        WHERE course_id = NEW.course_id 
          AND user_id = NEW.user_id 
          AND completed = TRUE;
          
        IF total_lessons > 0 AND total_lessons = completed_lessons THEN
            UPDATE enrollments 
            SET completed_at = CURRENT_TIMESTAMP 
            WHERE course_id = NEW.course_id 
              AND user_id = NEW.user_id 
              AND completed_at IS NULL;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER after_lesson_progress_update
AFTER UPDATE ON lesson_progress
FOR EACH ROW
EXECUTE FUNCTION after_lesson_progress_update_func();
