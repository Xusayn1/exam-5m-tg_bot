from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from core.config import DEVELOPER_ID
from keybaords.inline.user import course_list_kb, course_manage_kb
from states.user import AdminCourseState
from utils.queries.courses import (
    list_courses,
    add_course,
    delete_course,
    toggle_course,
    enroll,
    unenroll,
    is_enrolled,
    get_course,
    add_media,
    get_media,
    list_enrolled_users,
    list_user_enrollments,
)
from utils.queries.users import get_user, list_users

router = Router()


def _is_admin(user_id: int) -> bool:
    return str(user_id) == str(DEVELOPER_ID)


def _norm_gettext(fn):
    """Guard: sometimes _ may come as str; ensure callable."""
    if callable(fn):
        return fn
    return lambda text, locale=None: text


def _tr(_, text: str) -> str:
    """Safe translate."""
    return _norm_gettext(_)(text)


@router.message(Command("courses"))
async def courses_entry(message: types.Message, _):
    _ = _norm_gettext(_)
    courses = list_courses()
    if not courses:
        await message.answer(_("Kurslar hozircha yo'q"))
        return
    await message.answer(_("Mavjud kurslar"), reply_markup=course_list_kb(courses, _))


@router.callback_query(lambda c: c.data.startswith("course_view:"))
async def course_view(call: types.CallbackQuery, _):
    _ = _norm_gettext(_)
    _prefix, course_id, _title = call.data.split(":", 2)
    course = get_course(int(course_id))
    if not course:
        await call.answer(_("Topilmadi"), show_alert=True)
        return
    is_admin = _is_admin(call.from_user.id)
    enrolled = False
    user = await get_user(chat_id=call.from_user.id)
    if user:
        enrolled = is_enrolled(user_db_id=user["id"], course_id=course["id"])
    text = f"🎓 <b>{course['title']}</b>"
    if course.get("description"):
        text += f"\n\n{course['description']}"
    status = _tr(_, "Aktiv") if course.get("is_active") else _tr(_, "Nofaol")
    text += f"\n\n{_tr(_, 'Status')}: {status}"
    await call.message.edit_text(
        text,
        reply_markup=course_manage_kb(
            course["id"],
            course["is_active"],
            is_admin,
            _,
            enrolled=enrolled,
        ),
    )


@router.callback_query(lambda c: c.data.startswith("course_enroll:"))
async def course_enroll(call: types.CallbackQuery, _):
    _ = _norm_gettext(_)
    _prefix, course_id = call.data.split(":", 1)
    user = await get_user(chat_id=call.from_user.id)
    if not user:
        await call.answer(_("Avval ro'yxatdan o'ting"), show_alert=True)
        return
    cid = int(course_id)
    if is_enrolled(user_db_id=user["id"], course_id=cid):
        unenroll(user_db_id=user["id"], course_id=cid)
        await call.answer(_("Siz kursdan chiqdingiz"), show_alert=True)
    else:
        enroll(user_db_id=user["id"], course_id=cid)
        await call.answer(_("Ariza qabul qilindi"), show_alert=True)


# Admin actions (simple, assumes developer is admin)
@router.message(Command("add_course"))
async def admin_add_course(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    if not _is_admin(message.from_user.id):
        await message.answer(_("Bu buyruq faqat administrator uchun"))
        return
    await message.answer(_("Kurs nomini yuboring"))
    await state.set_state(AdminCourseState.title)


@router.message(AdminCourseState.title)
async def admin_save_course_title(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await state.update_data(title=message.text)
    await message.answer(_("Tavsif yuboring (ixtiyoriy), yoki 'skip' deb yozing"))
    await state.set_state(AdminCourseState.description)


@router.message(AdminCourseState.description)
async def admin_save_course_desc(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    data = await state.get_data()
    description = None if message.text.lower() == "skip" else message.text
    add_course(title=data["title"], description=description)
    await message.answer(_("Kurs qo'shildi"))
    await state.clear()


@router.callback_query(lambda c: c.data.startswith("course_delete:"))
async def admin_delete(call: types.CallbackQuery, _):
    _ = _norm_gettext(_)
    prefix, course_id = call.data.split(":", 1)
    delete_course(int(course_id))
    await call.answer(_("O'chirildi"), show_alert=True)
    await call.message.delete()


@router.callback_query(lambda c: c.data.startswith("course_toggle:"))
async def admin_toggle(call: types.CallbackQuery, _):
    _ = _norm_gettext(_)
    prefix, course_id, flag = call.data.split(":")
    toggle_course(int(course_id), active=flag == "on")
    await call.answer(_("Status yangilandi"), show_alert=True)


@router.callback_query(lambda c: c.data.startswith("course_media:"))
async def course_media(call: types.CallbackQuery, _):
    _ = _norm_gettext(_)
    _prefix, course_id = call.data.split(":")
    media = get_media(int(course_id))
    if not media:
        await call.answer(_("Media topilmadi"), show_alert=True)
        return
    # send each media item; include caption if present
    for item in media:
        mtype = item["media_type"]
        file_id = item["file_id"]
        caption = item.get("caption")
        if mtype == "photo":
            await call.message.answer_photo(photo=file_id, caption=caption)
        elif mtype == "video":
            await call.message.answer_video(video=file_id, caption=caption)
        else:
            await call.message.answer_document(document=file_id, caption=caption)
    await call.answer()


@router.callback_query(lambda c: c.data.startswith("course_add_media:"))
async def course_add_media(call: types.CallbackQuery, state: FSMContext, _):
    _ = _norm_gettext(_)
    if not _is_admin(call.from_user.id):
        await call.answer(_("Ruxsat yo'q"), show_alert=True)
        return
    _prefix, course_id = call.data.split(":")
    await state.update_data(course_id=int(course_id))
    await call.message.answer(_("Media yuboring (photo/video/document)"))
    await state.set_state(AdminCourseState.add_media_wait)
    await call.answer()


@router.message(AdminCourseState.add_media_wait, F.content_type.in_({"photo", "video", "document"}))
async def save_course_media(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    data = await state.get_data()
    course_id = data.get("course_id")
    if not course_id:
        await message.answer(_("Kurs aniqlanmadi"))
        await state.clear()
        return
    # Determine type and file_id
    caption = message.caption
    if message.photo:
        media_type = "photo"
        file_id = message.photo[-1].file_id
    elif message.video:
        media_type = "video"
        file_id = message.video.file_id
    else:
        media_type = "document"
        file_id = message.document.file_id
    add_media(course_id=course_id, media_type=media_type, file_id=file_id, caption=caption)
    await message.answer(_("Saqlandi"))
    await state.clear()


@router.callback_query(lambda c: c.data.startswith("course_add_student:"))
async def course_add_student(call: types.CallbackQuery, state: FSMContext, _):
    _ = _norm_gettext(_)
    if not _is_admin(call.from_user.id):
        await call.answer(_("Ruxsat yo'q"), show_alert=True)
        return
    _prefix, course_id = call.data.split(":")
    await state.update_data(course_id=int(course_id))
    await call.message.answer(_("Talaba chat_id ni yuboring"))
    await state.set_state(AdminCourseState.add_student_wait)
    await call.answer()


@router.message(AdminCourseState.add_student_wait)
async def add_student_to_course(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    data = await state.get_data()
    course_id = data.get("course_id")
    try:
        chat_id = int(message.text.strip())
    except (TypeError, ValueError):
        await message.answer(_("Faqat raqam kiriting"))
        return
    user = await get_user(chat_id=chat_id)
    if not user:
        await message.answer(_("Foydalanuvchi topilmadi"))
        await state.clear()
        return
    enroll(user_db_id=user["id"], course_id=course_id)
    await message.answer(_("Talaba qo'shildi"))
    await state.clear()


@router.callback_query(lambda c: c.data.startswith("course_students:"))
async def course_students(call: types.CallbackQuery, _):
    _ = _norm_gettext(_)
    _prefix, course_id = call.data.split(":")
    if not _is_admin(call.from_user.id):
        await call.answer(_("Ruxsat yo'q"), show_alert=True)
        return
    students = list_enrolled_users(int(course_id)) or []
    if not students:
        await call.answer(_("Talabalar yo'q"), show_alert=True)
        return
    lines = []
    for user in students[:20]:
        lines.append(f"{user.get('full_name') or user.get('username') or user['chat_id']} — {user['chat_id']}")
    await call.message.answer("\n".join(lines))
    await call.answer()


# Fallback for menu button text in different languages (simple static list)
COURSE_BUTTON_TEXTS = ["🎓 Courses", "🎓 Kurslar", "🎓 Курсы"]
MY_COURSE_BUTTON_TEXTS = ["📚 My courses", "📚 Mening kurslarim", "📚 Мои курсы"]


@router.message(F.text.in_(COURSE_BUTTON_TEXTS))
async def courses_button(message: types.Message, _):
    _ = _norm_gettext(_)
    await courses_entry(message, _)


@router.message(Command("mycourses"))
@router.message(F.text.in_(MY_COURSE_BUTTON_TEXTS))
async def my_courses(message: types.Message, _):
    _ = _norm_gettext(_)
    user = await get_user(chat_id=message.from_user.id)
    if not user:
        await message.answer(_("Avval ro'yxatdan o'ting"))
        return
    courses = list_user_enrollments(user_db_id=user["id"]) or []
    if not courses:
        await message.answer(_("Sizda kurslar yo'q"))
        return
    await message.answer(_("Sizning kurslaringiz:"), reply_markup=course_list_kb(courses, _))


@router.message(Command("users"))
@router.message(F.text == "👥 Users")
async def admin_list_users(message: types.Message, _):
    _ = _norm_gettext(_)
    if not _is_admin(message.from_user.id):
        await message.answer(_("Ruxsat yo'q"))
        return
    users = await list_users(limit=50)  # type: ignore
    if not users:
        await message.answer(_("Foydalanuvchilar topilmadi"))
        return
    lines = []
    for u in users:
        lines.append(f"{u.get('full_name') or u.get('username') or u['chat_id']} — {u['chat_id']}")
    await message.answer("\n".join(lines))


@router.message(F.text == "➕ Add course")
async def admin_add_course_button(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await admin_add_course(message, state, _)
