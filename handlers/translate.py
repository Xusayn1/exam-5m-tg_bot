from aiogram import Router, types
from googletrans import Translator
from handlers.start import user_lang

router = Router()
translator = Translator()

@router.message()
async def translate_handler(message: types.Message):
    lang = user_lang.get(message.from_user.id, "en")
    result = await translator.translate(message.text, dest=lang)
    await message.answer(result.text)
