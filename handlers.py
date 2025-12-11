from aiogram import Router, F
from aiogram.types import Message, FSInputFile
from aiogram.filters import Command
from gemini import generate_image, edit_image
import os
import logging
import random
import aiohttp
logging.basicConfig(filename="generations.log", level=logging.INFO, format="%(asctime)s - %(user_id)s - %(prompt)s")

router = Router()

@router.message(Command("start"))
async def start_cmd(message: Message):
    await message.answer("Йоу! 😎 Отправь мне, что хочешь сгенерить, и я сделаю картинку 🔥\n\nМожешь также отправить фото с описанием, и я его отредактирую!")

@router.message(F.photo)
async def edit_photo_handler(message: Message):
    """Handle photos with descriptions for editing"""
    if not message.caption:
        await message.answer("Пожалуйста, отправь фото с описанием (в подписи) того, как его отредактировать")
        return
    
    user_id = message.from_user.id
    prompt = message.caption
    photo = message.photo[-1]  # Get the highest quality photo
    
    await message.answer("Редактирую фото, подожди пару секунд... ⚙️")
    
    try:
        # Download photo from Telegram
        file_info = await message.bot.get_file(photo.file_id)
        file_path = file_info.file_path
        
        # Create temporary directory for downloads
        os.makedirs("temp_photos", exist_ok=True)
        temp_photo_path = f"temp_photos/{user_id}_{random.randint(1, 100000000)}_original.png"
        
        # Download the file
        async with aiohttp.ClientSession() as session:
            url = f"https://api.telegram.org/file/bot{message.bot.token}/{file_path}"
            async with session.get(url) as resp:
                with open(temp_photo_path, 'wb') as f:
                    f.write(await resp.read())
        
        # Edit the image using Gemini Vision
        edited_img = edit_image(temp_photo_path, prompt)
        
        if edited_img is None:
            await message.answer("❌ Ошибка при редактировании фото. Попробуй еще раз.")
            return
        
        logging.info("", extra={"user_id": user_id, "prompt": f"edit: {prompt}"})
        os.makedirs("generates", exist_ok=True)
        
        path = f"generates/{random.randint(1, 100000000)}.png"
        edited_img.save(path)
        
        # Clean up temp file
        os.remove(temp_photo_path)
        
        await message.answer_photo(FSInputFile(path))
    except Exception as e:
        print(f"Error editing photo: {e}")
        import traceback
        traceback.print_exc()
        await message.answer(f"❌ Ошибка: {str(e)}")

@router.message()
async def gen_img(message: Message):
    user_id = message.from_user.id
    prompt = message.text
    await message.answer("Генерю картинку, подожди пару секунд... ⚙️")

    img = generate_image(prompt)
    
    if img is None:
        await message.answer("❌ Ошибка при генерации картинки. Попробуй еще раз.")
        return
    
    logging.info("", extra={"user_id": user_id, "prompt": prompt})
    os.makedirs("generates", exist_ok=True)

    path = f"generates/{random.randint(1 , 100000000)}.png"
    img.save(path)

    await message.answer_photo(FSInputFile(path))