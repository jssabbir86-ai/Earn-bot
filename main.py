import os
import random
import string
from telebot import TeleBot, types
from PIL import Image, ImageDraw

# ⚙️ বটের সব সেটিংস ও লিংক সরাসরি এখানেই দেওয়া হলো
BOT_TOKEN = "8899368862:AAF_I7ts5smVpFOmatSeQjUpsertk-IHfgY"
ADMIN_ID = 8033849812

GROUP_LINK = "https://t.me/+6jLx2IWQxzswM2Vl"
CHANNEL_LINK = "https://t.me/captchaearn3"
VIDEO_LINK = "https://t.me/captchaearn3/29"

ADMIN_NUMBER = "01639308594"  # বিকাশ ও নগদ উভয় অ্যাকাউন্ট সচল

# ----------------------------------------------------

bot = TeleBot(BOT_TOKEN)
users_db = {}

def generate_captcha(user_id):
    captcha_text = ''.join(random.choices(string.digits, k=4))
    img = Image.new('RGB', (150, 60), color=(240, 240, 240))
    d = ImageDraw.Draw(img)
    d.text((55, 20), captcha_text, fill=(0, 0, 0))
    for _ in range(3):
        d.line([(random.randint(0, 150), random.randint(0, 60)), (random.randint(0, 150), random.randint(0, 60))], fill=(128, 128, 128), width=2)
    image_path = f"captcha_{user_id}.png"
    img.save(image_path)
    return captcha_text, image_path

def init_user(user_id, first_name="User", username=None):
    if user_id not in users_db:
        initial_balance = 500.0 if user_id == ADMIN_ID else 0.0
        users_db[user_id] = {
            "balance": initial_balance,
            "correct_captchas": 0,
            "wrong_captchas": 0,
            "referrals": 0,
            "referral_earnings": 0.0,
            "language": "bn",
            "state": "idle",
            "current_captcha": "",
            "first_name": first_name,
            "username": username
        }
    else:
        users_db[user_id]["first_name"] = first_name
        users_db[user_id]["username"] = username

def get_main_keyboard(user_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("💵 Earn"), types.KeyboardButton("👤 Account"))
    markup.row(types.KeyboardButton("💳 Withdraw"), types.KeyboardButton("🔗 Refer"))
    markup.row(types.KeyboardButton("🤝 Support"), types.KeyboardButton("🌐 Language"))
    return markup

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    first_name = message.from_user.first_name.replace("<", "&lt;").replace(">", "&gt;")
    username = message.from_user.username
    
    is_new_user = user_id not in users_db
    init_user(user_id, first_name, username)
        
    command_args = message.text.split()
    if len(command_args) > 1 and is_new_user:
        referrer_id_str = command_args[1]
        if referrer_id_str.isdigit():
            referrer_id = int(referrer_id_str)
            if referrer_id in users_db and referrer_id != user_id:
                users_db[referrer_id]["balance"] += 30.0
                users_db[referrer_id]["referrals"] += 1
                users_db[referrer_id]["referral_earnings"] += 30.0
                
                if username:
                    user_display = f"@{username}"
                else:
                    user_display = f"<a href='tg://user?id={user_id}'>{first_name}</a>"
                
                try:
                    ref_lang = users_db[referrer_id]["language"]
                    if ref_lang == "bn":
                        notification_text = f"🎉 <b>অভিনন্দন!</b> আপনি সফলভাবে রেফারেল কমিশন <b>৩০ টাকা</b> পেয়েছেন।\n\n👤 <b>নতুন ইউজার:</b> {user_display}"
                    else:
                        notification_text = f"🎉 <b>Congratulations!</b> You have successfully received a referral commission of <b>30 TK</b>\n\n👤 <b>New User:</b> {user_display}"
                    bot.send_message(referrer_id, notification_text, parse_mode="HTML")
                except:
                    pass

    welcome_text = (
        "👋 <b>স্বাগতম আমাদের প্রিমিয়াম ক্যাপচা আর্নিং বটের নতুন সংস্করণে!</b>\n\n"
        "🚀 এটি বর্তমান সময়ের সবচেয়ে বিশ্বস্ত ও দ্রুত পেমেন্টকারী ক্যাপচা আর্নিং প্ল্যাটফর্ম। "
        "এখানে আপনি ঘরে বসেই প্রতিদিন পার্ট-টাইম কাজ করে হাজার টাকা পর্যন্ত ইনকাম করতে পারবেন।\n\n"
        "✨ শুরু করতে নিচের মেনু থেকে আপনার কাঙ্ক্ষিত বাটনটি নির্বাচন করুন।"
    )
    bot.send_message(user_id, welcome_text, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")

@bot.message_handler(func=lambda msg: msg.text == "💵 Earn")
def earn_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    lang = users_db[user_id]["language"]
    captcha_code, img_path = generate_captcha(user_id)
    users_db[user_id]["state"] = "solving_captcha"
    users_db[user_id]["current_captcha"] = captcha_code
    
    cancel_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    cancel_markup.add(types.KeyboardButton("🚫Cancel🚫"))
    
    caption_text = "🖼️ <b>নিচের ছবিতে দেখানো ৪ ডিজিটের সংখ্যাটি সঠিকভাবে দেখে টাইপ করে পাঠান:</b>" if lang == "bn" else "🖼️ <b>Please type the 4-digit numbers shown in the image below correctly:</b>"
    with open(img_path, 'rb') as photo:
        bot.send_photo(user_id, photo, caption=caption_text, reply_markup=cancel_markup, parse_mode="HTML")
    if os.path.exists(img_path):
        os.remove(img_path)

@bot.message_handler(func=lambda msg: msg.text == "🚫Cancel🚫")
def cancel_captcha_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    lang = users_db[user_id]["language"]
    users_db[user_id]["state"] = "idle"
    users_db[user_id]["current_captcha"] = ""
    
    reply_text = "❌ ক্যাপচা টাস্কটি বাতিল করা হয়েছে!" if lang == "bn" else "❌ Captcha task has been cancelled!"
    bot.send_message(user_id, reply_text, reply_markup=get_main_keyboard(user_id))

@bot.message_handler(func=lambda msg: msg.text == "👤 Account")
def account_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    u = users_db[user_id]
    
    if u["username"]:
        username_text = f"@{u['username']}"
    else:
        username_text = f"<a href='tg://user?id={user_id}'>{u['first_name']}</a> (No Username)"
    
    if u["language"] == "bn":
        account_text = (
            f"👤 <b>আপনার প্রোফাইল এবং অ্যাকাউন্ট ইনফো</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 <b>ইউজার আইডি:</b> <code>{user_id}</code>\n"
            f"👤 <b>ইউজারনেম / নাম:</b> {username_text}\n\n"
            f"💰 <b>চলতি ব্যালেন্স:</b> <code>{u['balance']:.2f} টাকা</code>\n"
            f"✅ <b>সঠিক ক্যাপচা:</b> {u['correct_captchas']} টি\n"
            f"❌ <b>ভুল ক্যাপচা:</b> {u['wrong_captchas']} টি\n"
            f"👥 <b>মোট রেফারেল:</b> {u['referrals']} জন\n"
            f"🎁 <b>রেফারেল বোনাস:</b> <code>{u['referral_earnings']:.2f} টাকা</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━"
        )
    else:
        account_text = (
            f"👤 <b>Your Profile & Account Info</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 <b>User ID:</b> <code>{user_id}</code>\n"
            f"👤 <b>Username / Name:</b> {username_text}\n\n"
            f"💰 <b>Current Balance:</b> <code>{u['balance']:.2f} TK</code>\n"
            f"✅ <b>Correct Captcha:</b> {u['correct_captchas']}\n"
            f"❌ <b>Wrong Captcha:</b> {u['wrong_captchas']}\n"
            f"👥 <b>Total Referrals:</b> {u['referrals']}\n"
            f"🎁 <b>Referral Earnings:</b> <code>{u['referral_earnings']:.2f} TK</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━"
        )
    bot.send_message(user_id, account_text, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")

@bot.message_handler(func=lambda msg: msg.text == "💳 Withdraw")
def withdraw_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    lang = users_db[user_id]["language"]
    text = "⚡️ <b>আপনার কাঙ্জ্জিত পেমেন্ট মেথডটি নির্বাচন করুন:</b>" if lang == "bn" else "⚡️ <b>Please select your preferred payment method:</b>"
    markup = types.InlineKeyboardMarkup()
    markup.row(types.InlineKeyboardButton("bKash 📱", callback_data="method_Bkas"), types.InlineKeyboardButton("Nagad 📱", callback_data="method_Nogod"))
    bot.send_message(user_id, text, reply_markup=markup, parse_mode="HTML")

@bot.message_handler(func=lambda msg: msg.text == "🔗 Refer")
def refer_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    lang = users_db[user_id]["language"]
    try:
        bot_info = bot.get_me()
        refer_link = f"https://t.me/{bot_info.username}?start={user_id}"
    except:
        refer_link = f"https://t.me/YourBotUsername?start={user_id}"
        
    if lang == "bn":
        refer_text = (
            f"🤝 <b>রেফার করে আনলিমিটেড আয় করুন!</b>\n\n"
            f"📢 প্রতিটি সফল রেফারের জন্য আপনি সাথে সাথে পাবেন <b>৩০ টাকা</b>!\n"
            f"আপনার বন্ধু বা পরিচিতদের মাঝে নিজের রেফারেল লিংকটি শেয়ার করে এখনই ইনকাম দ্বিগুণ করুন।\n\n"
            f"🔗 <b>আপনার ইউনিক রেফার লিংক:</b>\n{refer_link}"
        )
    else:
        refer_text = (
            f"🤝 <b>Earn Unlimited via Referrals!</b>\n\n"
            f"📢 Get instant <b>30 TK</b> for every successful referral!\n"
            f"Share your referral link with friends and maximize your earnings today.\n\n"
            f"🔗 <b>Your Unique Referral Link:</b>\n{refer_link}"
        )
    bot.send_message(user_id, refer_text, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")

@bot.message_handler(func=lambda msg: msg.text == "🤝 Support")
def support_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    lang = users_db[user_id]["language"]
    if lang == "bn":
        support_text = (
            "🤝 <b>আমাদের সাপোর্ট ও কমিউনিটি টিম</b>\n\n"
            "কাজের কোনো সমস্যা হলে বা পেমেন্ট সংক্রান্ত যেকোনো তথ্যের জন্য সরাসরি আমাদের গ্রুপে যুক্ত হয়ে অ্যাডমিনের সাথে কথা বলুন। শতভাগ সমাধানের নিশ্চয়তা!\n\n"
            "📢 বটের দৈনিক পেমেন্ট প্রুফ ও নতুন আপডেট পেতে অফিশিয়াল চ্যানেলে অবশ্যই জয়েন থাকুন।"
        )
    else:
        support_text = (
            "🤝 <b>Our Support & Community Team</b>\n\n"
            "If you face any issues or need information regarding payments, join our discussion group and talk directly to the admin. 100% solution guaranteed!\n\n"
            "📢 Make sure to stay joined in our official channel for proof of payments and new updates."
        )
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🤝 জয়েন সাপোর্ট গ্রুপ", url=GROUP_LINK))
    markup.add(types.InlineKeyboardButton("📢 জয়েন অফিশিয়াল চ্যানেল", url=CHANNEL_LINK))
    markup.add(types.InlineKeyboardButton("📺 কাজের ভিডিও গাইড", url=VIDEO_LINK))
    bot.send_message(user_id, support_text, reply_markup=markup, parse_mode="HTML")

@bot.message_handler(func=lambda msg: msg.text == "🌐 Language")
def language_handler(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
        
    markup = types.InlineKeyboardMarkup()
    markup.row(types.InlineKeyboardButton("🇧🇩 বাংলা", callback_data="lang_bn"), types.InlineKeyboardButton("🇺🇸 English", callback_data="lang_en"))
    bot.send_message(user_id, "🌐 বটের ভাষা পরিবর্তন করুন / Select Bot Language:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_listener(call):
    user_id = call.from_user.id
    init_user(user_id, call.from_user.first_name, call.from_user.username)
    lang = users_db[user_id]["language"]
    
    bot.answer_callback_query(call.id)
    
    if call.data.startswith("lang_"):
        new_lang = call.data.split("_")[1]
        users_db[user_id]["language"] = new_lang
        text = "✅ ভাষা সফলভাবে পরিবর্তন করা হয়েছে!" if new_lang == "bn" else "✅ Language changed successfully!"
        bot.send_message(user_id, text, reply_markup=get_main_keyboard(user_id))
        
    elif call.data.startswith("method_"):
        method = call.data.split("_")[1]
        users_db[user_id]["selected_method"] = method
        text = "💸 <b>আপনার উইথড্রাল অ্যামাউন্টটি নির্বাচন করুন:</b>" if lang == "bn" else "💸 <b>Choose your withdrawal amount:</b>"
        
        markup = types.InlineKeyboardMarkup()
        markup.row(types.InlineKeyboardButton("100 TK", callback_data="amt_100"), types.InlineKeyboardButton("200 TK", callback_data="amt_200"))
        markup.row(types.InlineKeyboardButton("300 TK", callback_data="amt_300"), types.InlineKeyboardButton("400 TK", callback_data="amt_400"))
        
        try:
            bot.edit_message_text(text, chat_id=user_id, message_id=call.message.message_id, reply_markup=markup, parse_mode="HTML")
        except:
            bot.send_message(user_id, text, reply_markup=markup, parse_mode="HTML")
        
    elif call.data.startswith("amt_"):
        amount = float(call.data.split("_")[1])
        current_balance = users_db[user_id]["balance"]
        
        if current_balance < amount:
            fail_text = "❌ <b>দুঃখিত!</b> আপনার অ্যাকাউন্টে পর্যাপ্ত ব্যালেন্স নেই। দয়া করে ক্যাপচা সলভ করে প্রথমে পর্যাপ্ত ব্যালেন্স তৈরি করুন। 🌹" if lang == "bn" else "❌ <b>Sorry!</b> You do not have enough balance. Please work more to earn sufficient balance. 🌹"
            bot.send_message(user_id, fail_text, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")
        else:
            users_db[user_id]["withdraw_amount"] = amount
            users_db[user_id]["state"] = "awaiting_screenshot"
            
            # 🔄 এখানে ফি ১৩০ টাকা থেকে পরিবর্তন করে ৮০ টাকা করা হয়েছে (বাংলা ও ইংরেজি উভয় টেক্সটে)
            if lang == "bn":
                success_text = (
                    f"🔴 <b>অ্যাকাউন্ট স্ট্যাটাস: ইন-অ্যাক্টিভ</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"টাকা তুলতে আপনার অ্যাকাউন্টটি <b>অ্যাক্টিভ (Verified)</b> করা আবশ্যক।\n\n"
                    f"💵 <b>অ্যাক্টিভেশন ফি:</b> ৮০ টাকা\n"
                    f"📱 <b>বিকাশ / নগদ (পার্সোনাল):</b> <code>{ADMIN_NUMBER}</code>\n\n"
                    f"⚠️ <b>করণীয়:</b> উপরের নম্বরে ৮০ টাকা পাঠানোর পর, সফল ট্রানজেকশনের একটি পরিষ্কার <b>স্ক্রিনশট (Screenshot)</b> এখানে পাঠান। ৫ মিনিটের মধ্যে অ্যাকাউন্ট অ্যাক্টিভ হয়ে যাবে।"
                )
            else:
                success_text = (
                    f"🔴 <b>Account Status: In-Active</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"To withdraw, you must make your account <b>Active (Verified)</b>.\n\n"
                    f"💵 <b>Activation Fee:</b> 80 TK\n"
                    f"📱 <b>bKash / Nagad (Personal):</b> <code>{ADMIN_NUMBER}</code>\n\n"
                    f"⚠️ <b>What to do:</b> After sending 80 TK to the above number, send a clear <b>Screenshot</b> of the transaction here. Your account will be activated within 5 minutes."
                )
            bot.send_message(user_id, success_text, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")

@bot.message_handler(content_types=['text', 'photo'])
def message_listener(message):
    user_id = message.from_user.id
    init_user(user_id, message.from_user.first_name, message.from_user.username)
    user_state = users_db[user_id].get("state", "idle")
    lang = users_db[user_id].get("language", "bn")
    
    if user_state == "solving_captcha" and message.content_type == 'text':
        user_input = message.text.strip()
        correct_code = users_db[user_id]["current_captcha"]
        users_db[user_id]["state"] = "idle"
        users_db[user_id]["current_captcha"] = ""
                    
        if user_input == correct_code:
            users_db[user_id]["balance"] += 3.0
            users_db[user_id]["correct_captchas"] += 1
            reply = "🎉 <b>কংগ্রাচুলেশন!</b> আপনি সঠিকভাবে ক্যাপচাটি সলভ করেছেন। আপনার অ্যাকাউন্টে <b>৩.০০ টাকা</b> যোগ করা হয়েছে।" if lang == "bn" else "🎉 <b>Congratulations!</b> You solved the captcha correctly. <b>3.00 TK</b> has been added to your account."
            bot.send_message(user_id, reply, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")
        else:
            users_db[user_id]["wrong_captchas"] += 1
            reply = "❌ <b>দুঃখিত!</b> আপনার দেওয়া উত্তরটি ভুল হয়েছে। আবার চেষ্টা করুন।" if lang == "bn" else "❌ <b>Sorry!</b> Your answer is incorrect. Please try again."
            bot.send_message(user_id, reply, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")
                
    elif user_state == "awaiting_screenshot" and message.content_type == 'photo':
        users_db[user_id]["state"] = "idle"
                    
        reply = "⏳ <b>আপনার দেওয়া স্ক্রিনশট ও তথ্যসমূহ যাচাই করা হচ্ছে...</b>\n\nঅনুগ্রহ করে ৫ থেকে ১০ মিনিট অপেক্ষা করুন। ভেরিফিকেশন সফল হলে আপনার অ্যাকাউন্টটি অ্যাক্টিভ করে দেওয়া হবে। ধন্যবাদ! 🌹" if lang == "bn" else "⏳ <b>Your details and screenshot are being verified...</b>\n\nPlease wait 5-10 minutes. Upon successful verification, your account will be activated. Thank you! 🌹"
        bot.send_message(user_id, reply, reply_markup=get_main_keyboard(user_id), parse_mode="HTML")
        
        photo_id = message.photo[-1].file_id
        
        if users_db[user_id]['username']:
            admin_user_display = f"@{users_db[user_id]['username']}"
        else:
            admin_user_display = f"<a href='tg://user?id={user_id}'>{users_db[user_id]['first_name']}</a>"
            
        # 🔄 এখানেও অ্যাডমিন অ্যালার্টে ফি ১৩০ এর জায়গায় ৮০ টাকা করা হয়েছে
        admin_alert = (
            f"🚨 <b>নতুন উইথড্রাল ও অ্যাকাউন্ট ভেরিফিকেশন রিকোয়েস্ট!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 <b>ইউজার আইডি:</b> <code>{user_id}</code>\n"
            f"👤 <b>ইউজারনেম/নাম:</b> {admin_user_display}\n"
            f"💰 <b>পেমেন্ট মেথড:</b> {users_db[user_id].get('selected_method', 'N/A')}\n"
            f"💵 <b>উইথড্র অ্যামাউন্ট:</b> {users_db[user_id].get('withdraw_amount', 0.0)} টাকা\n"
            f"💵 <b>প্রদেয় ফি:</b> ৮০ টাকা"
        )
        bot.send_photo(ADMIN_ID, photo_id, caption=admin_alert, parse_mode="HTML")

    elif user_id == ADMIN_ID:
        if message.content_type == 'text':
            if message.text == "/user":
                bot.send_message(ADMIN_ID, f"📊 <b>বটের মোট একটিভ ইউজার সংখ্যা:</b> {len(users_db)} জন", parse_mode="HTML")
            elif message.text == "/msg":
                users_db[ADMIN_ID]["state"] = "admin_broadcasting"
                bot.send_message(ADMIN_ID, "📢 আপনি আপনার যেই মেসেজ বা ফটো এখন আমাকে দিবেন, আমি সেটি সকল ইউজারকে পাঠিয়ে দিবো।")
            elif user_state == "admin_broadcasting":
                users_db[ADMIN_ID]["state"] = "idle"
                success_count = 0
                for u_id in list(users_db.keys()):
                    if u_id != ADMIN_ID:
                        try:
                            bot.send_message(u_id, message.text)
                            success_count += 1
                        except: pass
                bot.send_message(ADMIN_ID, f"✅ সকল ইউজারকে আপনার দেওয়া মেসেজটি পাঠানো হয়েছে। (মোট সফল: {success_count})")
        elif user_state == "admin_broadcasting" and message.content_type == 'photo':
            users_db[ADMIN_ID]["state"] = "idle"
            photo_id = message.photo[-1].file_id
            caption = message.caption if message.caption else ""
            success_count = 0
            for u_id in list(users_db.keys()):
                if u_id != ADMIN_ID:
                    try:
                        bot.send_photo(u_id, photo_id, caption=caption)
                        success_count += 1
                    except: pass
            bot.send_message(ADMIN_ID, f"✅ সকল ইউজারকে আপনার দেওয়া ফটোটি পাঠানো হয়েছে। (মোট সফল: {success_count})")

if __name__ == "__main__":
    print("🤖 Bot is running with clickable blue referral links...")
    bot.infinity_polling()
