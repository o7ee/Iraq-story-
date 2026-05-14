import telebot
from telebot import types
from datetime import datetime, timedelta
import io
import uuid
import time
import json
import os

TOKEN = "7951457318:AAHEpoad2IhYQfLmtfHpE0K6QjRJFw34MlA"
ADMIN_ID = 8553966221

# ========== الاشتراك الإجباري ==========
REQUIRED_CHANNEL = "@B7_BX"  # يوزر قناتك

bot = telebot.TeleBot(TOKEN)

# دالة التحقق من الاشتراك
def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(REQUIRED_CHANNEL, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

# ========== باقي المتغيرات ==========
users_points = {}
last_gift_time = {}
all_users = set()
gift_links = {}
admin_status = {}
temp_gift_data = {}
referral_used_global = set()

items_db = {}
tutorials_videos = {}

def load_items():
    global items_db
    if os.path.exists("items.json"):
        with open("items.json", "r", encoding='utf-8') as f:
            items_db = json.load(f)

def save_items():
    with open("items.json", "w", encoding='utf-8') as f:
        json.dump(items_db, f, ensure_ascii=False, indent=2)

def load_tutorials():
    global tutorials_videos
    if os.path.exists("tutorials.json"):
        with open("tutorials.json", "r", encoding='utf-8') as f:
            tutorials_videos = json.load(f)

def save_tutorials():
    with open("tutorials.json", "w", encoding='utf-8') as f:
        json.dump(tutorials_videos, f, ensure_ascii=False, indent=2)

load_items()
load_tutorials()

codes = {
    "🔥 Start captain 🔥": "1-7592-0858-6233-5657-443",
    "🟢 نور جيمر 🟢": "7368-3269-5035-9664-581",
    "❤️‍🔥 مليون روسيس ❤️‍🔥": "1-7592-0858-6233-5657-443",
    "🟢 نت ضعيف 🟢": "1-7545-6921-7973-6304-906",
    "🔥 Obito9x 🔥": "1-7545-6886-8542-6514-507",
    "🔥 Net Boss 🔥": "1-7478-5460-9219-6897-405",
    "🟢 جود شوحان 🟢": "1-7501-5414-6301-1362-023",
    "❤️‍🔥 ستار كابتن ❤️‍🔥": "1-7545-6921-7973-6304-906",
    "❤️‍🔥 الكود الذهبي ❤️‍🔥": "1-7545-6886-8542-6514-508",
    "🟢 جوكس 🟢": "1-7615-8509-9622-8432-663",
    "🔥 ZASSUO SENS 🔥": "1-7524-1946-4935-8468-653",
    "❤️‍🔥 حساسية برلين ❤️‍🔥": "1-7545-7108-1746-3773-975",
    "❤️‍🔥 حساسية عبس ❤️‍🔥": "1-7615-8287-1260-0634-166"
}

def get_welcome_text(name, uid):
    pts = users_points.get(uid, 0)
    return (
        f"🛡️ أهلاً بك في متجر العراقي\n\n"
        f"👤 {name} | 🆔 {uid}\n"
        f"💰 رصيدك: {pts} نقطة\n"
        f"ــــــــــــــــــــــــــــــــــــــــــــــــ\n"
        f"🚀 مميزات البوت:\n"
        f"• ملفات VPN Wireguard مستقرة.\n"
        f"• أكواد حساسية مشاهير ببجي.\n"
        f"• هدايا يومية ونظام نقاط سهل.\n"
        f"ــــــــــــــــــــــــــــــــــــــــــــــــ"
    )

def get_main_markup(uid):
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(
        types.InlineKeyboardButton("🔗 تجميع النقاط", callback_data="points", style="danger"),
        types.InlineKeyboardButton("🎁 الهدية اليومية", callback_data="gift", style="danger")
    )
    m.add(types.InlineKeyboardButton("🎯 قسم الحساسيات 🔥", callback_data="pubg_kb", style="primary"))
    m.add(types.InlineKeyboardButton("🛡️ VPN WIRE GUARD 🛡️", callback_data="vpn", style="danger"))
    m.add(types.InlineKeyboardButton("📘 الشروحات", callback_data="tutorials_menu", style="primary"))
    if items_db:
        m.add(types.InlineKeyboardButton("🛒 متجر السلع", callback_data="shop", style="success"))
    if uid == ADMIN_ID:
        m.add(types.InlineKeyboardButton("⚙️ لوحة الأدمن", callback_data="admin_panel", style="primary"))
    return m

def get_tutorials_keyboard():
    m = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    m.add(types.KeyboardButton("📘 شرح إنشاء ملف VPN بنفسك"))
    m.add(types.KeyboardButton("🔙 رجوع للقائمة الرئيسية"))
    return m

def send_vpn_file(chat_id, filename):
    content = f"[Interface]\nPrivateKey = {str(uuid.uuid4())[:20]}\nAddress = 10.0.0.2/24\nDNS = 1.1.1.1\n\n[Peer]\nPublicKey = server_public_key\nEndpoint = server.com:51820\nAllowedIPs = 0.0.0.0/0"
    bio = io.BytesIO(content.encode())
    bio.name = filename
    bot.send_document(chat_id, bio, caption=f"✅ ملف {filename}")

@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    
    # ========== التحقق من الاشتراك الإجباري ==========
    if not is_subscribed(uid):
        send_subscription_message(message.chat.id)
        return
    
    all_users.add(uid)
    if uid not in users_points:
        users_points[uid] = 0
    
    args = message.text.split()
    if len(args) > 1:
        param = args[1]
        if param.startswith("G"):
            if param in gift_links:
                g = gift_links[param]
                if uid in g['claimed']:
                    bot.send_message(uid, "❌ استلمت هذه الهدية سابقاً!")
                elif len(g['claimed']) >= g['limit']:
                    bot.send_message(uid, "❌ نفدت كمية هذه الهدية!")
                else:
                    g['claimed'].append(uid)
                    users_points[uid] += g['points']
                    bot.send_message(uid, f"🎁 تم استلام الهدية بنجاح! +{g['points']} نقطة.")
            else:
                bot.send_message(uid, "❌ رابط هدية غير صالح.")
        elif param.isdigit() and int(param) != uid:
            rid = int(param)
            ref_key = f"{rid}_{uid}"
            global referral_used_global
            if ref_key not in referral_used_global:
                referral_used_global.add(ref_key)
                users_points[rid] = users_points.get(rid, 0) + 25
                try:
                    bot.send_message(rid, f"💎 {message.from_user.first_name} انضم عبر رابطك! +25 نقطة.")
                except:
                    pass
    
    bot.send_message(message.chat.id, get_welcome_text(message.from_user.first_name, uid), reply_markup=get_main_markup(uid))

def send_subscription_message(chat_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📢 اشترك في القناة", url="https://t.me/B7_BX", style="success"))
    markup.add(types.InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_subscription", style="success"))
    bot.send_message(
        chat_id,
        f"🔒 *عذراً، أنت غير مشترك في القناة الإجبارية!*\n\n"
        f"📢 *القناة:* @B7_BX\n\n"
        f"❗️ يجب عليك الاشتراك أولاً لتتمكن من استخدام البوت.\n\n"
        f"👇 اضغط على الزر أدناه للاشتراك ثم اضغط 'تحقق من الاشتراك'",
        reply_markup=markup,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: True)
def handle_calls(call):
    uid = call.from_user.id
    
    # التحقق من الاشتراك قبل أي عملية
    if call.data != "check_subscription" and not is_subscribed(uid):
        bot.answer_callback_query(call.id, "❗️ اشترك في القناة أولاً!", show_alert=True)
        return
    
    if call.data == "check_subscription":
        if is_subscribed(uid):
            bot.edit_message_text("✅ تم التحقق! اشتركت بنجاح.\nمرحباً بك في البوت.", call.message.chat.id, call.message.message_id)
            start(call.message)
        else:
            bot.answer_callback_query(call.id, "❌ لم تشترك بعد. اشترك ثم اضغط تحقق.", show_alert=True)
        return
    
    if call.data == "back":
        bot.edit_message_text(get_welcome_text(call.from_user.first_name, uid), call.message.chat.id, call.message.message_id, reply_markup=get_main_markup(uid))
    
    elif call.data == "gift":
        now = datetime.now()
        if uid in last_gift_time and now < last_gift_time[uid] + timedelta(hours=24):
            bot.answer_callback_query(call.id, "⏳ استلمتها مسبقاً! عد غداً.", show_alert=True)
        else:
            users_points[uid] += 5
            last_gift_time[uid] = now
            bot.answer_callback_query(call.id, "🎁 +5 نقاط.", show_alert=True)
            bot.edit_message_text(get_welcome_text(call.from_user.first_name, uid), call.message.chat.id, call.message.message_id, reply_markup=get_main_markup(uid))
    
    elif call.data == "points":
        bot_username = bot.get_me().username
        user_name = call.from_user.first_name
        current_points = users_points.get(uid, 0)
        link = f"https://t.me/{bot_username}?start={uid}"
        
        text = (
            f"🌟━━━━━━━━━━━━━━━━━━━🌟\n"
            f"     🔗 *نظام تجميع النقاط* 🔗\n"
            f"🌟━━━━━━━━━━━━━━━━━━━🌟\n\n"
            f"👤 *الاسم:* {user_name}\n"
            f"🆔 *المعرف:* `{uid}`\n"
            f"💰 *رصيدك الحالي:* {current_points} نقطة\n\n"
            f"📢 *مكافأة الدعوة:*\n"
            f"🎁 *25 نقطة* لكل شخص ينضم عبر رابطك\n\n"
            f"🔗 *رابط الدعوة الخاص بك:*\n"
            f"`{link}`\n\n"
            f"📋 *طريقة العمل:*\n"
            f"1️⃣ اضغط مع الاستمرار على الرابط\n"
            f"2️⃣ اختر نسخ الرابط\n"
            f"3️⃣ أرسله لأصدقائك أو في المجموعات\n"
            f"4️⃣ عندما يدخل أحدهم عبر رابطك، تحصل على 25 نقطة فوراً\n\n"
            f"💡 *ملاحظة:* النقاط تتراكم يومياً ولا حدود لها\n"
            f"🌟━━━━━━━━━━━━━━━━━━━🌟"
        )
        
        back_markup = types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton("🔙 رجوع للقائمة الرئيسية", callback_data="back", style="danger")
        )
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=back_markup, parse_mode="Markdown")
    
    elif call.data == "pubg_kb":
        m = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        buttons = [types.KeyboardButton(k) for k in codes.keys()]
        m.add(*buttons)
        m.add(types.KeyboardButton("🔙 رجوع للقائمة الرئيسية"))
        bot.send_message(call.message.chat.id, "🎯 اختر الحساسية:", reply_markup=m)
    
    elif call.data == "tutorials_menu":
        bot.send_message(call.message.chat.id, "📘 اختر الشرح الذي تريده:", reply_markup=get_tutorials_keyboard())
        bot.answer_callback_query(call.id)
    
    elif call.data == "vpn":
        m = types.InlineKeyboardMarkup(row_width=2)
        m.add(
            types.InlineKeyboardButton("🆓 تحميل Free.conf (مجاني)", callback_data="buy_v_free", style="success"),
            types.InlineKeyboardButton("⭐ شراء Vip.conf (50ن)", callback_data="buy_v_vip", style="danger")
        )
        m.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back", style="danger"))
        bot.edit_message_text("🛡️ قسم VPN WIRE GUARD:", call.message.chat.id, call.message.message_id, reply_markup=m)
    
    elif call.data == "buy_v_free":
        send_vpn_file(uid, "Free.conf")
        bot.answer_callback_query(call.id, "✅ تم إرسال الملف المجاني")
    
    elif call.data == "buy_v_vip":
        if users_points.get(uid, 0) >= 50:
            users_points[uid] -= 50
            send_vpn_file(uid, "Vip.conf")
            bot.answer_callback_query(call.id, "✅ تم شراء ملف VIP")
        else:
            bot.answer_callback_query(call.id, "❌ رصيدك غير كافي!", show_alert=True)
    
    elif call.data.startswith("buy_c_"):
        c_name = call.data.replace("buy_c_", "")
        if users_points.get(uid, 0) >= 30:
            users_points[uid] -= 30
            bot.send_message(uid, f"✅ تم الشراء!\n🎯 كود {c_name}:\n{codes[c_name]}")
            bot.answer_callback_query(call.id, "✅ تم الشراء")
        else:
            bot.answer_callback_query(call.id, "❌ رصيدك غير كافي!", show_alert=True)
    
    elif call.data == "shop":
        if not items_db:
            bot.answer_callback_query(call.id, "🛒 لا توجد سلع حالياً.", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=1)
        for name, data in items_db.items():
            m.add(types.InlineKeyboardButton(f"📦 {name} - {data['price']} نقطة", callback_data=f"buy_item_{name}"))
        m.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back", style="danger"))
        bot.edit_message_text("🛒 متجر السلع:", call.message.chat.id, call.message.message_id, reply_markup=m)
    
    elif call.data.startswith("buy_item_"):
        item_name = call.data.replace("buy_item_", "")
        if item_name not in items_db:
            bot.answer_callback_query(call.id, "❌ السلعة غير موجودة!", show_alert=True)
            return
        price = items_db[item_name]['price']
        if users_points.get(uid, 0) >= price:
            users_points[uid] -= price
            bot.send_message(uid, f"✅ تم شراء {item_name}!\n\n{items_db[item_name]['content']}")
            bot.answer_callback_query(call.id, f"✅ تم شراء {item_name}")
        else:
            bot.answer_callback_query(call.id, "❌ رصيدك غير كافي!", show_alert=True)
    
    elif call.data == "admin_panel" and uid == ADMIN_ID:
        m = types.InlineKeyboardMarkup(row_width=2)
        m.add(
            types.InlineKeyboardButton("📢 إذاعة", callback_data="adm_broadcast", style="success"),
            types.InlineKeyboardButton("🎁 رابط هدية", callback_data="adm_gift_step1", style="danger")
        )
        m.add(
            types.InlineKeyboardButton("➕ إضافة سلعة", callback_data="adm_item_add", style="success"),
            types.InlineKeyboardButton("❌ حذف سلعة", callback_data="adm_item_del", style="success"),
            types.InlineKeyboardButton("📋 عرض السلع", callback_data="adm_item_list", style="success")
        )
        m.add(
            types.InlineKeyboardButton("🎥 فيديو شرح VPN", callback_data="adm_tutorial_vpn", style="success")
        )
        m.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back", style="danger"))
        bot.edit_message_text("⚙️ لوحة التحكم للأدمن", call.message.chat.id, call.message.message_id, reply_markup=m)
    
    elif call.data == "adm_tutorial_vpn" and uid == ADMIN_ID:
        admin_status[uid] = "waiting_tutorial_video"
        bot.send_message(uid, "🎥 أرسل الآن الفيديو الخاص بشرح 'إنشاء ملف VPN بنفسك'")
    
    elif call.data == "adm_broadcast" and uid == ADMIN_ID:
        admin_status[uid] = "broadcasting"
        bot.send_message(uid, "📢 أرسل رسالة الإذاعة الآن:")
    
    elif call.data == "adm_gift_step1" and uid == ADMIN_ID:
        admin_status[uid] = "gift_pts"
        bot.send_message(uid, "🎁 كم عدد النقاط للهدية؟")
    
    elif call.data == "adm_item_add" and uid == ADMIN_ID:
        admin_status[uid] = "item_add_name"
        bot.send_message(uid, "📦 أرسل اسم السلعة:")
    
    elif call.data == "adm_item_del" and uid == ADMIN_ID:
        if not items_db:
            bot.send_message(uid, "❌ لا توجد سلع للحذف.")
            return
        m = types.InlineKeyboardMarkup(row_width=1)
        for name in items_db:
            m.add(types.InlineKeyboardButton(f"🗑️ {name}", callback_data=f"adm_del_item_{name}"))
        m.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel", style="danger"))
        bot.send_message(uid, "🗑️ اختر سلعة للحذف:", reply_markup=m)
    
    elif call.data.startswith("adm_del_item_") and uid == ADMIN_ID:
        item_name = call.data.replace("adm_del_item_", "")
        if item_name in items_db:
            del items_db[item_name]
            save_items()
            bot.send_message(uid, f"✅ تم حذف {item_name} بنجاح.")
        else:
            bot.send_message(uid, "❌ السلعة غير موجودة.")
    
    elif call.data == "adm_item_list" and uid == ADMIN_ID:
        if not items_db:
            bot.send_message(uid, "📭 لا توجد سلع مضافة.")
        else:
            text = "📋 قائمة السلع:\n\n"
            for name, data in items_db.items():
                text += f"📦 {name} | السعر: {data['price']} نقطة\n📄 المحتوى: {data['content'][:50]}...\n\n"
            bot.send_message(uid, text)
        back_markup = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel", style="success"))
        bot.edit_message_text("🛒 إدارة السلع:", call.message.chat.id, call.message.message_id, reply_markup=back_markup)

@bot.message_handler(content_types=['video'])
def handle_video(message):
    uid = message.from_user.id
    if uid == ADMIN_ID and admin_status.get(uid) == "waiting_tutorial_video":
        file_id = message.video.file_id
        tutorials_videos["شرح إنشاء ملف VPN بنفسك"] = file_id
        save_tutorials()
        bot.send_message(uid, "✅ تم حفظ الفيديو بنجاح!")
        del admin_status[uid]

@bot.message_handler(func=lambda m: True)
def handle_text(message):
    uid = message.from_user.id
    
    # التحقق من الاشتراك
    if not is_subscribed(uid):
        send_subscription_message(message.chat.id)
        return
    
    text = message.text
    
    if text == "📘 شرح إنشاء ملف VPN بنفسك":
        file_id = tutorials_videos.get("شرح إنشاء ملف VPN بنفسك")
        if file_id:
            bot.send_video(message.chat.id, file_id, caption="📘 شرح إنشاء ملف VPN بنفسك")
        else:
            bot.send_message(message.chat.id, "❌ لم يتم رفع الفيديو بعد.")
    
    elif text in codes:
        m = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ تأكيد الشراء (30ن)", callback_data=f"buy_c_{text}"))
        bot.send_message(message.chat.id, f"❓ شراء كود {text}؟", reply_markup=m)
    
    elif text == "🔙 رجوع للقائمة الرئيسية":
        start(message)
    
    elif uid == ADMIN_ID and uid in admin_status:
        state = admin_status[uid]
        
        if state == "broadcasting":
            for u in all_users:
                try:
                    bot.send_message(u, text)
                except:
                    pass
            bot.send_message(uid, "✅ تمت الإذاعة بنجاح.")
            del admin_status[uid]
        
        elif state == "gift_pts" and text.isdigit():
            temp_gift_data[uid] = int(text)
            admin_status[uid] = "gift_limit"
            bot.send_message(uid, "👥 كم عدد الأشخاص الذين يمكنهم استلام الهدية؟")
        
        elif state == "gift_limit" and text.isdigit():
            pts = temp_gift_data[uid]
            limit = int(text)
            gid = "G" + str(uuid.uuid4())[:8]
            gift_links[gid] = {'points': pts, 'limit': limit, 'claimed': []}
            bot_username = bot.get_me().username
            bot.send_message(uid, f"✅ رابط الهدية:\nhttps://t.me/{bot_username}?start={gid}")
            del admin_status[uid]
            if uid in temp_gift_data:
                del temp_gift_data[uid]
        
        elif state == "item_add_name":
            admin_status[uid] = {"state": "item_add_price", "name": text}
            bot.send_message(uid, "💰 أرسل سعر السلعة (أرقام فقط):")
        
        elif isinstance(state, dict) and state.get("state") == "item_add_price" and text.isdigit():
            name = state["name"]
            price = int(text)
            admin_status[uid] = {"state": "item_add_content", "name": name, "price": price}
            bot.send_message(uid, "📄 أرسل محتوى السلعة:")
        
        elif isinstance(state, dict) and state.get("state") == "item_add_content":
            name = state["name"]
            price = state["price"]
            content = text
            items_db[name] = {"price": price, "content": content}
            save_items()
            bot.send_message(uid, f"✅ تم إضافة السلعة {name} بنجاح!")
            del admin_status[uid]

if __name__ == "__main__":
    print("✅ البوت يعمل مع الاشتراك الإجباري")
    while True:
        try:
            bot.infinity_polling(timeout=60)
        except Exception as e:
            print(f"⚠️ خطأ: {e}")
            time.sleep(5)