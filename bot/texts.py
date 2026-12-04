"""Все тексты бота на двух языках. Здесь их удобно править."""

T = {
    "ru": {
        "welcome": (
            "✨ Привет! Я сочиняю волшебные сказки, где главный герой — ваш ребёнок.\n\n"
            "Расскажите про малыша, и через пару минут получите сказку с картинками и озвучкой "
            "тёплым голосом. Можно выбрать тему, например «не хочет чистить зубы» или «боится темноты».\n\n"
            "🎁 Первая сказка бесплатно!"
        ),
        "btn_make": "✨ Создать сказку",
        "btn_shop": "⭐ Купить сказки",
        "btn_again": "🔁 Новая сказка про того же героя",
        "btn_new": "👶 Другой ребёнок",
        "ask_name": "Как зовут ребёнка?",
        "ask_age": "Сколько лет ребёнку? 🎂",
        "ask_gender": "{name} — это…",
        "boy": "👦 Мальчик",
        "girl": "👧 Девочка",
        "ask_favorite": "Кто любимый герой или игрушка у ребёнка? Например: плюшевый мишка, динозаврик, кошка Мурка.",
        "ask_theme": "О чём будет сказка? Выберите тему или напишите свою.",
        "themes": [
            "🪥 Не хочет чистить зубы",
            "😴 Не хочет ложиться спать",
            "🌙 Боится темноты",
            "🏫 Не хочет в садик",
            "🤝 Не делится игрушками",
            "🥦 Не ест полезную еду",
            "🚀 Просто волшебное приключение",
        ],
        "theme_own": "✍️ Своя тема",
        "ask_theme_own": "Напишите тему своими словами.",
        "ask_looks": (
            "Последний вопрос (по желанию): как выглядит ребёнок? Например: светлые кудряшки, очки, "
            "любимое жёлтое платье. Так картинки будут больше похожи на ребёнка."
        ),
        "skip": "Пропустить",
        "bad_age": "Выберите возраст кнопкой 🙂",
        "working": "🪄 Сочиняю сказку… Это займёт 1–3 минуты.",
        "drawing": "🎨 Сказка готова, рисую картинки и записываю озвучку…",
        "audio_caption": "🎧 Сказка «{title}» — слушать перед сном",
        "done": "Спокойной ночи! 🌙 Хотите ещё сказку?",
        "error": "😔 Что-то пошло не так, сказку не удалось сделать. Сказка вам возвращена, попробуйте ещё раз чуть позже.",
        "refused": "😔 С такой темой сказку сделать не получилось. Попробуйте другую тему.",
        "no_tales": "Бесплатная сказка уже использована. Выберите, сколько сказок купить:",
        "shop": "Выберите вариант оплаты (Telegram Stars ⭐):",
        "buy_1": "1 сказка — {p} ⭐",
        "buy_5": "5 сказок — {p} ⭐",
        "buy_sub": "Подписка на месяц, {n} сказок — {p} ⭐",
        "inv_1_title": "1 сказка",
        "inv_1_desc": "Персональная сказка с картинками и озвучкой",
        "inv_5_title": "5 сказок",
        "inv_5_desc": "Пять персональных сказок с картинками и озвучкой",
        "inv_sub_title": "Подписка на сказки",
        "inv_sub_desc": "До {n} сказок в месяц с картинками и озвучкой",
        "paid": "Спасибо! 💛 Оплата прошла. Нажмите «Создать сказку».",
        "balance": "У вас: купленных сказок {credits}{sub}.",
        "balance_sub": ", по подписке осталось {left} (до {until})",
        "paysupport": (
            "По вопросам оплаты напишите нам: {contact}. Если сказка не пришла, мы вернём звёзды."
        ),
        "busy": "Я ещё сочиняю предыдущую сказку, подождите немного 🙂",
    },
    "en": {
        "welcome": (
            "✨ Hi! I write magical fairy tales where your child is the hero.\n\n"
            "Tell me about your little one and in a couple of minutes you'll get a tale with pictures "
            "and warm voice narration. You can pick a theme like “won't brush teeth” or “afraid of the dark”.\n\n"
            "🎁 Your first tale is free!"
        ),
        "btn_make": "✨ Create a tale",
        "btn_shop": "⭐ Buy tales",
        "btn_again": "🔁 New tale, same hero",
        "btn_new": "👶 Another child",
        "ask_name": "What's your child's name?",
        "ask_age": "How old is {name}?",
        "ask_gender": "{name} is a…",
        "boy": "👦 Boy",
        "girl": "👧 Girl",
        "ask_favorite": "Who is {name}'s favourite hero or toy? For example: a teddy bear, a little dinosaur, a cat.",
        "ask_theme": "What should the tale be about? Pick a theme or write your own.",
        "themes": [
            "🪥 Won't brush teeth",
            "😴 Won't go to bed",
            "🌙 Afraid of the dark",
            "🏫 Doesn't want to go to kindergarten",
            "🤝 Won't share toys",
            "🥦 Won't eat healthy food",
            "🚀 Just a magical adventure",
        ],
        "theme_own": "✍️ My own theme",
        "ask_theme_own": "Write the theme in your own words.",
        "ask_looks": (
            "Last question (optional): what does {name} look like? E.g. blond curls, glasses, a favourite "
            "yellow dress. This makes the pictures look more like your child."
        ),
        "skip": "Skip",
        "bad_age": "Please pick the age with a button 🙂",
        "working": "🪄 Writing a tale for {name}… This takes 1–3 minutes.",
        "drawing": "🎨 The tale is ready, now drawing pictures and recording the narration…",
        "audio_caption": "🎧 “{title}” — listen at bedtime",
        "done": "Good night! 🌙 Want another tale?",
        "error": "😔 Something went wrong and the tale couldn't be made. Your tale is returned, please try again a bit later.",
        "refused": "😔 I couldn't write a tale on that theme. Please try another one.",
        "no_tales": "Your free tale is used. Choose how many tales to buy:",
        "shop": "Choose a payment option (Telegram Stars ⭐):",
        "buy_1": "1 tale — {p} ⭐",
        "buy_5": "5 tales — {p} ⭐",
        "buy_sub": "Monthly subscription, {n} tales — {p} ⭐",
        "inv_1_title": "1 tale",
        "inv_1_desc": "A personalised tale with pictures and narration",
        "inv_5_title": "5 tales",
        "inv_5_desc": "Five personalised tales with pictures and narration",
        "inv_sub_title": "Tales subscription",
        "inv_sub_desc": "Up to {n} tales a month with pictures and narration",
        "paid": "Thank you! 💛 Payment received. Tap “Create a tale”.",
        "balance": "You have: {credits} purchased tales{sub}.",
        "balance_sub": ", {left} left on subscription (until {until})",
        "paysupport": "For payment questions contact us: {contact}. If a tale didn't arrive, we'll refund your stars.",
        "busy": "I'm still writing the previous tale, please wait a moment 🙂",
    },
}


def t(lang: str, key: str, **kw):
    value = T.get(lang, T["ru"]).get(key) or T["ru"][key]
    return value.format(**kw) if isinstance(value, str) and kw else value
