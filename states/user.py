from aiogram.fsm.state import StatesGroup, State


class RegisterState(StatesGroup):
    language = State()
    full_name = State()
    phone_number = State()
    location = State()


class AdminCourseState(StatesGroup):
    title = State()
    description = State()
    add_media_course = State()
    add_media_wait = State()
    add_student_course = State()
    add_student_wait = State()
