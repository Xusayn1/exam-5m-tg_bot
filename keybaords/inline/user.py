from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

languages = InlineKeyboardMarkup(
    inline_keyboard=[[
        InlineKeyboardButton(text="🇺🇸 English", callback_data="en"),
        InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="uz"),
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="ru"),
    ]]
)


def course_list_kb(courses: list, _) -> InlineKeyboardMarkup:
    """
    Build inline keyboard with available courses.
    Each button callback data: course_view:{id}:{title}
    """
    buttons = []
    for course in courses:
        title = course.get("title") if hasattr(course, "get") else course["title"]
        cid = course.get("id") if hasattr(course, "get") else course["id"]
        buttons.append([InlineKeyboardButton(text=title, callback_data=f"course_view:{cid}:{title}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def course_manage_kb(course_id: int, is_active: bool, is_admin: bool, _, enrolled: bool = False) -> InlineKeyboardMarkup:
    """
    Inline keyboard for a single course view.
    Always shows enroll button; admin sees toggle/delete buttons.
    """
    tr = _ if callable(_) else (lambda text, locale=None: text)
    enroll_text = tr("❌ Kursdan chiqish") if enrolled else tr("📥 Ro'yxatdan o'tish")
    rows = [
        [
            InlineKeyboardButton(text=enroll_text, callback_data=f"course_enroll:{course_id}"),
            InlineKeyboardButton(text=tr("📂 Media"), callback_data=f"course_media:{course_id}")
        ]
    ]
    if is_admin:
        toggle_text = tr("🟢 Faol qilish") if not is_active else tr("⏸ Faolsizlantirish")
        toggle_flag = "on" if not is_active else "off"
        rows.append([
            InlineKeyboardButton(text=toggle_text, callback_data=f"course_toggle:{course_id}:{toggle_flag}")
        ])
        rows.append([
            InlineKeyboardButton(text=tr("🗑 O'chirish"), callback_data=f"course_delete:{course_id}")
        ])
        rows.append([
            InlineKeyboardButton(text=tr("➕ Media qo'shish"), callback_data=f"course_add_media:{course_id}")
        ])
        rows.append([
            InlineKeyboardButton(text=tr("➕ Talaba qo'shish"), callback_data=f"course_add_student:{course_id}")
        ])
        rows.append([
            InlineKeyboardButton(text=tr("👥 Talabalar"), callback_data=f"course_students:{course_id}")
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def contact_links_kb(_, phone: str, tg: str, web: str | None = None) -> InlineKeyboardMarkup:
    tr = _ if callable(_) else (lambda text, locale=None: text)
    rows = [
        [InlineKeyboardButton(text=tr("📞 Qo'ng'iroq qilish"), url=f"https://wa.me/{phone.lstrip('+')}")],
        [InlineKeyboardButton(text=tr("✉️ Telegram"), url=f"https://t.me/{tg.lstrip('@')}")]
    ]
    if web:
        rows.append([InlineKeyboardButton(text=tr("🌐 Veb-sayt"), url=web)])
    return InlineKeyboardMarkup(inline_keyboard=rows)
