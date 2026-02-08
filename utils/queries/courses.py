import logging

from core.db_settings import execute_query

logger = logging.getLogger(__name__)


def list_courses(active_only: bool = True):
    try:
        if active_only:
            query = "SELECT * FROM courses WHERE is_active = TRUE ORDER BY created_at DESC"
            return execute_query(query=query, fetch="all")
        query = "SELECT * FROM courses ORDER BY created_at DESC"
        return execute_query(query=query, fetch="all")
    except Exception as e:
        logger.error(msg=e)
        return None


def get_course(course_id: int):
    try:
        query = "SELECT * FROM courses WHERE id = %s"
        params = (course_id,)
        return execute_query(query=query, params=params, fetch="one")
    except Exception as e:
        logger.error(msg=e)
        return None


def add_course(title: str, description: str | None = None):
    try:
        query = "INSERT INTO courses (title, description) VALUES (%s, %s) RETURNING id"
        params = (title, description)
        return execute_query(query=query, params=params, fetch="one")
    except Exception as e:
        logger.error(msg=e)
        return None


def toggle_course(course_id: int, active: bool):
    try:
        query = "UPDATE courses SET is_active=%s WHERE id=%s"
        params = (active, course_id)
        return execute_query(query=query, params=params)
    except Exception as e:
        logger.error(msg=e)
        return None


def delete_course(course_id: int):
    try:
        query = "DELETE FROM courses WHERE id=%s"
        params = (course_id,)
        return execute_query(query=query, params=params)
    except Exception as e:
        logger.error(msg=e)
        return None


def enroll(user_db_id: int, course_id: int):
    try:
        query = "INSERT INTO enrollments (user_id, course_id) VALUES (%s, %s) ON CONFLICT DO NOTHING"
        params = (user_db_id, course_id)
        return execute_query(query=query, params=params)
    except Exception as e:
        logger.error(msg=e)
        return None


def list_user_enrollments(user_db_id: int):
    try:
        query = (
            "SELECT c.* FROM enrollments e "
            "JOIN courses c ON c.id = e.course_id "
            "WHERE e.user_id = %s"
        )
        params = (user_db_id,)
        return execute_query(query=query, params=params, fetch="all")
    except Exception as e:
        logger.error(msg=e)
        return None


def add_media(course_id: int, media_type: str, file_id: str, caption: str | None = None):
    try:
        query = "INSERT INTO course_media (course_id, media_type, file_id, caption) VALUES (%s, %s, %s, %s)"
        params = (course_id, media_type, file_id, caption)
        return execute_query(query=query, params=params)
    except Exception as e:
        logger.error(msg=e)
        return None


def get_media(course_id: int):
    try:
        query = "SELECT * FROM course_media WHERE course_id = %s ORDER BY created_at DESC"
        params = (course_id,)
        return execute_query(query=query, params=params, fetch="all")
    except Exception as e:
        logger.error(msg=e)
        return None


def is_enrolled(user_db_id: int, course_id: int) -> bool:
    try:
        query = "SELECT 1 FROM enrollments WHERE user_id = %s AND course_id = %s LIMIT 1"
        params = (user_db_id, course_id)
        row = execute_query(query=query, params=params, fetch="one")
        return bool(row)
    except Exception as e:
        logger.error(msg=e)
        return False


def unenroll(user_db_id: int, course_id: int):
    try:
        query = "DELETE FROM enrollments WHERE user_id = %s AND course_id = %s"
        params = (user_db_id, course_id)
        return execute_query(query=query, params=params)
    except Exception as e:
        logger.error(msg=e)
        return None


def list_enrolled_users(course_id: int):
    try:
        query = (
            "SELECT u.* FROM enrollments e "
            "JOIN users u ON u.id = e.user_id "
            "WHERE e.course_id = %s ORDER BY e.created_at DESC"
        )
        params = (course_id,)
        return execute_query(query=query, params=params, fetch="all")
    except Exception as e:
        logger.error(msg=e)
        return None
