from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove

from keybaords.default.user import share_contact, share_location, user_main_menu, admin_main_menu
from keybaords.inline.user import languages, contact_links_kb
from states.user import RegisterState
from utils.queries.users import get_user, add_user, update_user, delete_user
from core.config import DEVELOPER_ID

router = Router()


def _norm_gettext(fn):
    if callable(fn):
        return fn
    return lambda text, locale=None: text


@router.message(Command('start'))
async def start_handler(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    user = await get_user(chat_id=message.from_user.id)
    if user is None:
        text = _("🌏 Please select the language that you want")
        await message.answer(text=text, reply_markup=languages)
        await state.set_state(RegisterState.language)
    else:
        text = _(f"Hello welcome back, ") + message.from_user.full_name
        is_admin = str(message.from_user.id) == str(DEVELOPER_ID)
        menu = await admin_main_menu(_) if is_admin else await user_main_menu(_)
        await message.answer(text=text, reply_markup=menu)


@router.callback_query(RegisterState.language)
async def get_language_handler(call: types.CallbackQuery, state: FSMContext, _):
    _ = _norm_gettext(_)
    await state.update_data(language=call.data, chat_id=call.from_user.id,
                            username=call.from_user.username)
    data = await state.get_data()
    await add_user(data=data)

    text = _("Please enter your full name", locale=call.data)
    await call.message.answer(text=text)
    await state.set_state(RegisterState.full_name)


@router.message(RegisterState.full_name)
async def get_full_name_handler(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await state.update_data(full_name=message.text)

    text = _("👇 Please enter your phone number by button on the below")
    await message.answer(text=text, reply_markup=await share_contact(_))
    await state.set_state(RegisterState.phone_number)


@router.message(RegisterState.phone_number, F.contact)
async def get_phone_number_handler(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await state.update_data(phone_number=message.contact.phone_number)

    text = _("👇 Please enter your location by button on the below")
    await message.answer(text=text, reply_markup=await share_location(_))
    await state.set_state(RegisterState.location)


@router.message(RegisterState.location, F.location)
async def get_location_handler(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await state.update_data(
        longitude=message.location.longitude,
        latitude=message.location.latitude
    )
    data = await state.get_data()
    new_user = await update_user(data=data, message=message)
    if new_user:
        text = _("✅ Successfully registered")
        await message.answer(text=text, reply_markup=await user_main_menu(_))
    else:
        text = _("❌ Something went wrong, please try again later")
        await message.answer(text=text, reply_markup=ReplyKeyboardRemove())
    await state.clear()


# Menu buttons behaviour
EVENTS_BUTTON_TEXTS = ["🎉 Events", "🎉 Tadbirlar", "🎉 События"]
CONTACTS_BUTTON_TEXTS = ["☎️ Contacts", "☎️ Kontaktlar", "☎️ Контакты"]
SETTINGS_BUTTON_TEXTS = ["⚙️ Settings", "⚙️ Sozlamalar", "⚙️ Настройки"]
ADMIN_ADD_COURSE_TEXTS = ["➕ Add course"]
ADMIN_USERS_TEXTS = ["👥 Users"]
ADMIN_LOGOUT_TEXTS = ["🚪 Logout"]


@router.message(F.text.in_(EVENTS_BUTTON_TEXTS))
async def events_handler(message: types.Message, _):
    _ = _norm_gettext(_)
    await message.answer(
        "📅 " + _("Yaqinlashayotgan tadbirlar:")
        + "\n• Tech meetup — 12/02"
        + "\n• Workshop — 20/02"
        + "\n• Demo day — 27/02"
    )


@router.message(F.text.in_(CONTACTS_BUTTON_TEXTS))
async def contacts_handler(message: types.Message, _):
    _ = _norm_gettext(_)
    user = await get_user(chat_id=message.from_user.id)
    saved_phone = user["phone_number"] if user else None
    saved_loc = None
    if user and user.get("latitude") and user.get("longitude"):
        saved_loc = f"https://maps.google.com/?q={user['latitude']},{user['longitude']}"
    text = _("Bog'lanish: +998 (90) 000-00-00\nTelegram: @your_contact")
    if saved_phone:
        text += f"\n\n{_('Sizning telefon raqamingiz: ')}{saved_phone}"
    if saved_loc:
        text += f"\n{_('Sizning lokatsiyangiz: ')}{saved_loc}"
    await message.answer(text, reply_markup=contact_links_kb(_, phone="+998900000000", tg="@your_contact", web="https://example.com"))


@router.message(F.text.in_(SETTINGS_BUTTON_TEXTS))
async def settings_handler(message: types.Message, _):
    _ = _norm_gettext(_)
    await message.answer(_("Sozlamalar: /logout orqali hisobdan chiqish mumkin."))


@router.message(F.text.in_(ADMIN_LOGOUT_TEXTS))
async def settings_logout_button(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await logout_handler(message, state, _)


@router.message(Command("logout"))
async def logout_handler(message: types.Message, state: FSMContext, _):
    _ = _norm_gettext(_)
    await delete_user(chat_id=message.from_user.id)
    await state.clear()
    await message.answer(_("Hisob o'chirildi. /start orqali qayta ro'yxatdan o'ting."),
                         reply_markup=ReplyKeyboardRemove())
