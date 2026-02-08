from core import models
from core.db_settings import execute_query


async def create_tables():
    execute_query(query=models.users)
    execute_query(query=models.courses)
    execute_query(query=models.enrollments)
    execute_query(query=models.course_media)
