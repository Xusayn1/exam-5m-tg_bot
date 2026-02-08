users = """
        CREATE TABLE IF NOT EXISTS users
        (
            id           BIGSERIAL PRIMARY KEY,
            chat_id      BIGINT UNIQUE NOT NULL,
            username     VARCHAR(255),
            full_name    VARCHAR(255),
            language     VARCHAR(2) DEFAULT 'uz',
            phone_number VARCHAR(13) UNIQUE,
            longitude    VARCHAR(64),
            latitude     VARCHAR(64),
            created_at   TIMESTAMP  DEFAULT CURRENT_TIMESTAMP,
            student_id   BIGINT

        ) \
        """


courses = """
        CREATE TABLE IF NOT EXISTS courses
        (
            id          BIGSERIAL PRIMARY KEY,
            title       VARCHAR(255) NOT NULL,
            description TEXT,
            is_active   BOOLEAN DEFAULT TRUE,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) \
        """


enrollments = """
        CREATE TABLE IF NOT EXISTS enrollments
        (
            id         BIGSERIAL PRIMARY KEY,
            user_id    BIGINT REFERENCES users(id) ON DELETE CASCADE,
            course_id  BIGINT REFERENCES courses(id) ON DELETE CASCADE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (user_id, course_id)
        ) \
        """


course_media = """
        CREATE TABLE IF NOT EXISTS course_media
        (
            id         BIGSERIAL PRIMARY KEY,
            course_id  BIGINT REFERENCES courses(id) ON DELETE CASCADE,
            media_type VARCHAR(20) NOT NULL, -- photo, video, document, audio, etc.
            file_id    TEXT NOT NULL,
            caption    TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) \
        """
