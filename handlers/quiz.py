import importlib
from datetime import datetime

from aiogram import Router, F
from aiogram.types import Message, FSInputFile

router = Router()

user_data = {}


def load_test(code):
    try:
        module = importlib.import_module(f"tests.{code}")
        return module.TEST
    except Exception as e:
        print("LOAD TEST ERROR:", e)
        return None


@router.message(F.text == "/start")
async def start_command(message: Message):
    await message.answer(
        "Assalomu alaykum 🌷\n\n"
        "Menga test kodini yuboring.\n"
        "Masalan: A0101"
    )


@router.message(F.text)
async def handle_message(message: Message):
    user_id = message.from_user.id
    text = message.text.strip()

    # Test hali boshlanmagan bo‘lsa
    if user_id not in user_data:
        test = load_test(text)

        if not test:
            await message.answer(
                "❌ Test topilmadi.\n"
                "Iltimos, kodni qayta tekshirib yuboring."
            )
            return

        user_data[user_id] = {
            "test": test,
            "test_code": text,
            "current_question": 0,
            "score": 0,
            "answers": [],
            "started_at": str(datetime.now())
        }

        await message.answer(
            f"📘 Test boshlandi!\n\n"
            f"🆔 Kod: {test['code']}\n"
            f"📚 Nomi: {test['title']}\n\n"
            f"Omad tilayman ✨"
        )

        await ask_question(message, user_id)
        return

    # Test ichida bo‘lsa
    current_test_data = user_data[user_id]
    test = current_test_data["test"]
    q_index = current_test_data["current_question"]
    question = test["questions"][q_index]

    user_answer = text.strip()
    correct_answer = str(question["answer"]).strip()

    is_correct = user_answer.lower() == correct_answer.lower()

    if is_correct:
        current_test_data["score"] += 1
        await message.answer("✅ To'g'ri javob! Barakalla 🌟")
    else:
        await send_wrong_answer_feedback(message, question, correct_answer)

    current_test_data["answers"].append({
        "question_number": q_index + 1,
        "user_answer": user_answer,
        "correct_answer": correct_answer,
        "is_correct": is_correct
    })

    current_test_data["current_question"] += 1

    if current_test_data["current_question"] < len(test["questions"]):
        await ask_question(message, user_id)
    else:
        await finish_test(message, user_id)


async def ask_question(message: Message, user_id: int):
    current_test_data = user_data[user_id]
    test = current_test_data["test"]
    q_index = current_test_data["current_question"]
    question = test["questions"][q_index]

    question_image = question.get("question_image")
    instruction = test.get("instruction", "Javobni matn ko'rinishida yuboring.")

    caption = f"📘 Savol {q_index + 1}/{len(test['questions'])}"

    if q_index == 0:
        caption += f"\n\n✏️ {instruction}"

    if question_image:
        try:
            photo = FSInputFile(question_image)
            await message.answer_photo(photo=photo, caption=caption)
        except Exception as e:
            print("QUESTION IMAGE ERROR:", e)
            await message.answer(
                f"{caption}\n\n⚠️ Savol rasmi yuborilmadi."
            )
    else:
        await message.answer(
            f"{caption}\n\n⚠️ Savol rasmi topilmadi."
        )


async def send_wrong_answer_feedback(message: Message, question, correct_answer):
    explanation_image = question.get("explanation_image")

    if explanation_image:
        try:
            photo = FSInputFile(explanation_image)
            await message.answer_photo(
                photo=photo,
                caption=(
                    f"❌ Javob noto'g'ri.\n\n"
                    f"✅ To'g'ri javob: {correct_answer}"
                )
            )
            return
        except Exception as e:
            print("EXPLANATION IMAGE ERROR:", e)

    await message.answer(
        f"❌ Javob noto'g'ri.\n"
        f"✅ To'g'ri javob: {correct_answer}"
    )


async def finish_test(message: Message, user_id: int):
    data = user_data[user_id]
    user = message.from_user
    finished_at = str(datetime.now())

    total_questions = len(data["test"]["questions"])
    score = data["score"]
    percentage = round(score / total_questions * 100)

    result_text = (
        f"🎉 Test yakunlandi!\n\n"
        f"📚 Test: {data['test']['title']}\n"
        f"🆔 Kod: {data['test_code']}\n"
        f"✅ Natija: {score}/{total_questions}\n"
        f"📊 Foiz: {percentage}%\n\n"
        f"Rahmat 🌷"
    )
    await message.answer(result_text)

    username_text = f"@{user.username}" if user.username else "Username yo'q"

    answers_text = ""
    for ans in data["answers"]:
        status = "✅" if ans["is_correct"] else "❌"
        answers_text += (
            f"{ans['question_number']}) {status}\n"
            f"Foydalanuvchi javobi: {ans['user_answer']}\n"
            f"To'g'ri javob: {ans['correct_answer']}\n\n"
        )

    admin_text = (
        f"📥 Yangi test natijasi\n\n"
        f"👤 Foydalanuvchi ID: {user.id}\n"
        f"🔹 Username: {username_text}\n"
        f"📝 Ism: {user.full_name}\n"
        f"🆔 Test kodi: {data['test_code']}\n"
        f"📚 Test nomi: {data['test']['title']}\n"
        f"📅 Sana: {finished_at}\n"
        f"✅ Natija: {score}/{total_questions}\n"
        f"📊 Foiz: {percentage}%\n\n"
        f"📌 Batafsil javoblar:\n\n{answers_text}"
    )

    try:
        await message.bot.send_message(chat_id=message.bot.admin_id, text=admin_text)
    except Exception as e:
        print("ADMIN MESSAGE ERROR:", e)

    del user_data[user_id]