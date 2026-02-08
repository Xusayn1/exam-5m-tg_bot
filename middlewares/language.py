from pathlib import Path
from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User
from babel.support import Translations

# Your config
I18N_DOMAIN = "messages"
LOCALES_DIR = Path("locales")


class I18nMiddleware(BaseMiddleware):
    def __init__(self, locales_dir: Path, domain: str = "messages"):
        self.locales_dir = locales_dir
        self.domain = domain
        self.translations = {}
        # lightweight inline dictionary translations to ensure 3 languages work
        self.dict_translations: dict[str, dict[str, str]] = self._build_dict_translations()
        self._load_translations()
        super().__init__()

    def _load_translations(self):
        """Load all translations"""
        for locale_dir in self.locales_dir.iterdir():
            if locale_dir.is_dir():
                locale = locale_dir.name
                try:
                    self.translations[locale] = Translations.load(
                        dirname=str(self.locales_dir),
                        locales=[locale],
                        domain=self.domain
                    )
                except Exception as e:
                    print(f"Failed to load {locale}: {e}")

    @staticmethod
    def _build_dict_translations() -> dict[str, dict[str, str]]:
        """
        Minimal inline translations so that even without compiled .mo
        three languages (uz/ru/en) work for all UI strings we use.
        """
        return {
            "ru": {
                "🌏 Please select the language that you want": "🌏 Выберите язык",
                "Hello welcome back, ": "С возвращением, ",
                "Please enter your full name": "Введите ваше полное имя",
                "👇 Please enter your phone number by button on the below": "👇 Отправьте номер телефона кнопкой ниже",
                "👇 Please enter your location by button on the below": "👇 Отправьте локацию кнопкой ниже",
                "✅ Successfully registered": "✅ Успешно зарегистрированы",
                "❌ Something went wrong, please try again later": "❌ Что-то пошло не так, попробуйте позже",
                "☎️ Share phone number": "☎️ Поделиться номером",
                "📍 Share my location": "📍 Отправить геопозицию",
                "🎓 Courses": "🎓 Курсы",
                "🎉 Events": "🎉 События",
                "☎️ Contacts": "☎️ Контакты",
                "⚙️ Settings": "⚙️ Настройки",
                "Hozircha tadbirlar yo'q, yangiliklar uchun kuzatib boring.": "Пока нет событий, следите за новостями.",
                "Bog'lanish: +998 (90) 000-00-00\nTelegram: @your_contact": "Связь: +998 (90) 000-00-00\nTelegram: @your_contact",
                "Sozlamalar: /logout orqali hisobdan chiqish mumkin.": "Настройки: выйти можно через /logout.",
                "Yaqinlashayotgan tadbirlar:": "Ближайшие события:",
                "Sizning telefon raqamingiz: ": "Ваш номер: ",
                "Sizning lokatsiyangiz: ": "Ваша локация: ",
                "Status": "Статус",
                "Aktiv": "Активен",
                "Nofaol": "Неактивен",
                "📞 Qo'ng'iroq qilish": "📞 Позвонить",
                "✉️ Telegram": "✉️ Telegram",
                "🌐 Veb-sayt": "🌐 Сайт",
                "Hisob o'chirildi. /start orqali qayta ro'yxatdan o'ting.": "Аккаунт удалён. Повторная регистрация через /start.",
                "Kurslar hozircha yo'q": "Пока нет курсов",
                "Sizda kurslar yo'q": "У вас нет курсов",
                "Sizning kurslaringiz:": "Ваши курсы:",
                "Mavjud kurslar": "Доступные курсы",
                "Topilmadi": "Не найдено",
                "Kurs: ": "Курс: ",
                "Avval ro'yxatdan o'ting": "Сначала пройдите регистрацию",
                "Ariza qabul qilindi": "Заявка принята",
                "Siz kursdan chiqdingiz": "Вы вышли из курса",
                "Bu buyruq faqat administrator uchun": "Команда только для администратора",
                "Kurs nomini yuboring": "Отправьте название курса",
                "Tavsif yuboring (ixtiyoriy), yoki 'skip' deb yozing": "Отправьте описание (необязательно) или напишите 'skip'",
                "Kurs qo'shildi": "Курс добавлен",
                "O'chirildi": "Удалено",
                "Status yangilandi": "Статус обновлён",
                "Media yuboring (photo/video/document)": "Отправьте медиа (фото/видео/документ)",
                "Kurs aniqlanmadi": "Курс не найден",
                "Saqlandi": "Сохранено",
                "Talaba chat_id ni yuboring": "Отправьте chat_id студента",
                "Faqat raqam kiriting": "Введите только число",
                "Foydalanuvchi topilmadi": "Пользователь не найден",
                "Talaba qo'shildi": "Студент добавлен",
                "Ruxsat yo'q": "Нет доступа",
                "Media topilmadi": "Медиа не найдена",
                "Talabalar yo'q": "Студентов нет",
                "📥 Ro'yxatdan o'tish": "📥 Записаться",
                "📚 My courses": "📚 Мои курсы",
                "📂 Media": "📂 Медиа",
                "🟢 Faol qilish": "🟢 Активировать",
                "⏸ Faolsizlantirish": "⏸ Деактивировать",
                "🗑 O'chirish": "🗑 Удалить",
                "➕ Media qo'shish": "➕ Добавить медиа",
                "➕ Talaba qo'shish": "➕ Добавить студента",
                "👥 Talabalar": "👥 Студенты",
                "Kurs aniqlanmadi": "Курс не найден",
                "Foydalanuvchilar topilmadi": "Пользователи не найдены",
                "Ruxsat yo'q": "Нет доступа",
            },
            "en": {
                "🌏 Please select the language that you want": "🌏 Please select your language",
                "Hello welcome back, ": "Welcome back, ",
                "Please enter your full name": "Please enter your full name",
                "👇 Please enter your phone number by button on the below": "👇 Send your phone number with the button below",
                "👇 Please enter your location by button on the below": "👇 Send your location with the button below",
                "✅ Successfully registered": "✅ Registration complete",
                "❌ Something went wrong, please try again later": "❌ Something went wrong, please try again later",
                "☎️ Share phone number": "☎️ Share phone number",
                "📍 Share my location": "📍 Share my location",
                "🎓 Courses": "🎓 Courses",
                "🎉 Events": "🎉 Events",
                "☎️ Contacts": "☎️ Contacts",
                "⚙️ Settings": "⚙️ Settings",
                "Hozircha tadbirlar yo'q, yangiliklar uchun kuzatib boring.": "No events yet, stay tuned for updates.",
                "Bog'lanish: +998 (90) 000-00-00\nTelegram: @your_contact": "Contact: +998 (90) 000-00-00\nTelegram: @your_contact",
                "Sozlamalar: /logout orqali hisobdan chiqish mumkin.": "Settings: use /logout to sign out.",
                "Yaqinlashayotgan tadbirlar:": "Upcoming events:",
                "Sizning telefon raqamingiz: ": "Your phone: ",
                "Sizning lokatsiyangiz: ": "Your location: ",
                "Status": "Status",
                "Aktiv": "Active",
                "Nofaol": "Inactive",
                "📞 Qo'ng'iroq qilish": "📞 Call",
                "✉️ Telegram": "✉️ Telegram",
                "🌐 Veb-sayt": "🌐 Website",
                "Hisob o'chirildi. /start orqali qayta ro'yxatdan o'ting.": "Account removed. Use /start to register again.",
                "Kurslar hozircha yo'q": "No courses yet",
                "Sizda kurslar yo'q": "You are not enrolled in any course",
                "Sizning kurslaringiz:": "Your courses:",
                "Mavjud kurslar": "Available courses",
                "Topilmadi": "Not found",
                "Kurs: ": "Course: ",
                "Avval ro'yxatdan o'ting": "Please register first",
                "Ariza qabul qilindi": "Request received",
                "Siz kursdan chiqdingiz": "You have left the course",
                "Bu buyruq faqat administrator uchun": "This command is admin-only",
                "Kurs nomini yuboring": "Send course title",
                "Tavsif yuboring (ixtiyoriy), yoki 'skip' deb yozing": "Send description (optional) or type 'skip'",
                "Kurs qo'shildi": "Course added",
                "O'chirildi": "Deleted",
                "Status yangilandi": "Status updated",
                "Media yuboring (photo/video/document)": "Send media (photo/video/document)",
                "Kurs aniqlanmadi": "Course not found",
                "Saqlandi": "Saved",
                "Talaba chat_id ni yuboring": "Send student's chat_id",
                "Faqat raqam kiriting": "Numbers only",
                "Foydalanuvchi topilmadi": "User not found",
                "Talaba qo'shildi": "Student added",
                "Ruxsat yo'q": "No permission",
                "Media topilmadi": "No media found",
                "Talabalar yo'q": "No students yet",
                "📥 Ro'yxatdan o'tish": "📥 Enroll",
                "📚 My courses": "📚 My courses",
                "📂 Media": "📂 Media",
                "❌ Kursdan chiqish": "❌ Выйти из курса",
                "❌ Kursdan chiqish": "❌ Leave course",
                "🟢 Faol qilish": "🟢 Activate",
                "⏸ Faolsizlantirish": "⏸ Deactivate",
                "🗑 O'chirish": "🗑 Delete",
                "➕ Media qo'shish": "➕ Add media",
                "➕ Talaba qo'shish": "➕ Add student",
                "👥 Talabalar": "👥 Students",
                "Foydalanuvchilar topilmadi": "No users found",
            },
            "uz": {
                # Uzbek texts mostly left as-is
            }
        }

    def gettext(self, message: str, locale: str = None):
        """
        Get translation for a specific locale
        If locale is None, returns the message as-is
        """
        if locale:
            # First try inline dict
            if locale in self.dict_translations and message in self.dict_translations[locale]:
                return self.dict_translations[locale][message]
            # Then try compiled translations if available
            if locale in self.translations:
                return self.translations[locale].gettext(message)
        return message

    async def __call__(
            self,
            handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
            event: TelegramObject,
            data: Dict[str, Any]
    ) -> Any:
        user: User = data.get("event_from_user")

        if user:
            # Get user language from database
            from utils.queries.users import get_user
            user_data = await get_user(user.id)

            if user_data and "language" in user_data:
                user_locale = user_data["language"]
            else:
                user_locale = "uz"  # default

            # Get translation function for this locale
            trans = self.translations.get(user_locale)
            if trans:
                data["i18n"] = trans

                # Create a flexible _ function that accepts locale parameter
                def _(text: str, locale: str = None):
                    if locale:
                        return self.gettext(text, locale)
                    return trans.gettext(text)

                data["_"] = _
            else:
                # Fallback
                data["_"] = lambda text, locale=None: self.gettext(text, locale) if locale else text

            data["locale"] = user_locale
            data["i18n_middleware"] = self  # Give access to middleware

        return await handler(event, data)


def setup_middleware(dp):
    """Setup i18n middleware"""
    i18n = I18nMiddleware(LOCALES_DIR, I18N_DOMAIN)

    # Register for both messages and callback queries
    dp.message.middleware(i18n)
    dp.callback_query.middleware(i18n)

    return i18n
