#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بوت بيع حسابات التليجرام
مطور: AmmarKing
"""

import os
import asyncio
import re
import json
import shutil
import time
import datetime
import random
from datetime import timedelta

try:
    from telethon.sessions import StringSession
    from kvsqlite.sync import Client as uu
    from telethon import TelegramClient, events, functions, types, Button
    from telethon.tl.types import DocumentAttributeFilename
    from telethon.errors import (
        ApiIdInvalidError, PhoneNumberInvalidError, PhoneCodeInvalidError,
        PhoneCodeExpiredError, SessionPasswordNeededError, PasswordHashInvalidError
    )
    from telethon.errors.rpcerrorlist import UserDeactivatedBanError
    from telethon.tl.functions.account import GetAuthorizationsRequest
    from telethon.tl import functions as functele
    from pyrogram import Client as PyroClient
    from pyrogram.errors import BadRequest
except ImportError as e:
    print(f"📦 جاري تثبيت المكتبات المطلوبة...")
    os.system("python3 -m pip install kvsqlite telethon pyrogram -q")
    
    try:
        from telethon.sessions import StringSession
        from kvsqlite.sync import Client as uu
        from telethon import TelegramClient, events, functions, types, Button
        from telethon.tl.types import DocumentAttributeFilename
        from telethon.errors import (
            ApiIdInvalidError, PhoneNumberInvalidError, PhoneCodeInvalidError,
            PhoneCodeExpiredError, SessionPasswordNeededError, PasswordHashInvalidError
        )
        from telethon.errors.rpcerrorlist import UserDeactivatedBanError
        from telethon.tl.functions.account import GetAuthorizationsRequest
        from telethon.tl import functions as functele
        from pyrogram import Client as PyroClient
        from pyrogram.errors import BadRequest
    except Exception as errors:
        print(f'❌ خطأ في تحميل المكتبات: {str(errors)}')
        exit(0)

# ============================================
# رسائل البوت
# ============================================
msgs = {
    "START_MESSAGE":
        u"** 🤖︙ مرحبا بك عزيزي في بوت الحسابات**\n"
        u"-🚀︙بوت بيع الحسابات الوهميه \n"
        u"💟︙ايديك : `{}`\n"
        u"💰︙رصيدك : {} $ \n"
        u"**✅︙يرجي استخدام الازرار التالية :-**",
        
    "ADMIN_MESSAGE":
        u"**🚀︙ مرحبا بك عزيزي المالك**",
        
    "TRANSFER_MESSAGE":
        u"**✅︙مرحبا بك عزيزي في قسم التحويل** \n"
        u"♻️︙يتم التحويل الي العضو المراد بالضبط \n"
        u"👨‍✈️︙التحويل يكون أمن بنسبه كبيره \n"
        u"〽️︙عمولة التحويل ↫ 2% \n"
        u"**🆔︙قم بارسال ايدي العضو المراد تحويل النقاط اليه : **",
        
    "BUY_MESSAGE":
        u"**✅︙هل انت متاكد من شراء الرقم ؟**"
        u"\n ⌁︙معلومات الرقم :-"
        u"\n"
        u"🌎︙ الدولة: {}\n"
        u"💰︙ سعر الرقم : {} $\n"
        u"**🚀︙اذا تريد الشراء اضغط (تأكيد ✅) و اذا لا تريد اضغط (الغاء ❌)**",
        
    "COUNTRY_LIST":
        u"🚀︙**قم بإختيار الدولة التي تريد شراؤها**.",
        
    "TRUST_MESSAGE":
        u"**- تم شراء حساب جديد من البوت 📢**\n\n"
        u"🏳 - الدولة : {}\n"
        u"❇️ - المنصة : تليجرام 💙\n"
        u"☎️ - الرقم : +{}...\n"
        u"💰 - السعر : $ {}\n"
        u"🆔 - العميل : {}...\n"
        u"📥 - كود التفعيل : `{}`\n"
        u"🛠 الحاله : تم التفعيل ✅\n\n"
        u"📆 التاريخ و الوقت : {}"
}

# ============================================
# إعدادات البوت
# ============================================
API_ID = "1724716"
API_HASH = "00b2d8f59c12c1b9a4bc63b70b461b2f"
admin = 8267043342
new_password = "2010"  # كلمة سر التحقق بخطوتين
token = "8596468548:AAGb9QTqcD6SBaBqHC0Wofi1R7xgU39Fdgk"

# ============================================
# إنشاء الداتابيز
# ============================================
if not os.path.isdir('database'):
    os.mkdir('database')

db = uu('database/KingA.ss', 'bot')

# تهيئة القيم الافتراضية
if not db.exists("accounts"):
    db.set("accounts", [])

if not db.exists("countries"):
    db.set("countries", [])

if not db.exists("bad_guys"):
    db.set("bad_guys", [])

if not db.exists("force"):
   db.set("force", [])

if not db.exists("admins"):
   db.set("admins", [admin])

if not db.exists("rules_message"):
   db.set("rules_message", '''📜︙مرحباً عزيزي، يجب عليك الالتزام بالقوانين التالية:

1️⃣︙ لا تنشر محتوى غير لائق.
2️⃣︙ لا تستخدم البوت لأغراض غير قانونية.
3️⃣︙ يجب عليك التحلي بالصبر والاحترام في التعامل مع الآخرين.
4️⃣︙ في حالة وجود مشكلة، تواصل مع الدعم الفني.''')

if not db.exists("transfer_minimum"):
   db.set("transfer_minimum", 5)

# ============================================
# إنشاء العميل
# ============================================
client = TelegramClient('BotSession', api_id=API_ID, api_hash=API_HASH).start(bot_token=token)
bot = client

# ============================================
# دوال مساعدة
# ============================================
async def count_ses(session):
    try:
        app = TelegramClient(StringSession(session), api_id=API_ID, api_hash=API_HASH)
        await app.connect()
        try:
            await app(functele.auth.ResetAuthorizationsRequest())
        except:
            pass
        unauthorized_attempts = await app(GetAuthorizationsRequest())
        listt = [i.device_model for i in unauthorized_attempts.authorizations]
        await app.disconnect()
        return listt
    except Exception as e:
        return str(e)

async def get_code(session):
    try:
        app = TelegramClient(StringSession(session), api_id=API_ID, api_hash=API_HASH)
        await app.connect()
        messages = await app.get_messages(777000, limit=5)
        
        for message in messages:
            text = message.text or ''
            match = re.search(r'\b\d{5}\b', text)
            if match:
                await app.disconnect()
                return match.group()
        
        await app.disconnect()
        return "لم يتم العثور على الكود"
    except Exception as e:
        return f"خطأ: {str(e)}"

async def enable_password(session, new_password):
    try:
        app = PyroClient(
            '::memory::',
            in_memory=True,
            api_hash=API_HASH,
            api_id=int(API_ID),
            lang_code="ar",
            no_updates=True,
            session_string=session
        )
        await app.start()
        await app.enable_cloud_password(new_password)
        await app.stop()
        return True
    except:
        return False

async def change_password(session, old_password, new_password):
    try:
        app = PyroClient(
            '::memory::',
            in_memory=True,
            api_hash=API_HASH,
            api_id=int(API_ID),
            lang_code="ar",
            no_updates=True,
            session_string=session
        )
        await app.start()
        await app.change_cloud_password(old_password, new_password)
        await app.stop()
        return True
    except:
        return False

# ============================================
# الأوامر الرئيسية
# ============================================
@client.on(events.NewMessage(pattern="/start", func=lambda x: x.is_private))
async def start(event):
    user_id = event.chat_id
    bans = db.get('bad_guys') if db.exists('bad_guys') else []
    
    # التحقق من الاشتراك الإجباري
    try:
        force = db.get("force")
        for channel in force:
            result = await client(functions.channels.GetParticipantRequest(
                channel=channel,
                participant=user_id
            ))
    except Exception:
        if force:
            channel = force[0]
            await event.reply(
                f"**⚠️︙عذراً عزيزي يجب عليك الاشتراك بقناة البوت**\n"
                f"🚀︙القناه يتم بها عمليات تحديث البوت \n"
                f"✨︙رابط القناه : @{channel} \n\n"
                f"• اشترك في القناه ثم أرسل : /start"
            )
            return
    
    if user_id in bans:
        await event.reply("🚫︙لقد تم حظرك من استخدام البوت")
        return
    
    # إنشاء أو تحديث بيانات المستخدم
    if not db.exists(f"user_{user_id}"):
        db.set(f"user_{user_id}", {"coins": 0, "id": user_id})
        coins = 0
        
        # إرسال إشعار للمالك
        try:
            user_info = await client.get_entity(user_id)
            users = db.keys('user_%')
            members = len(users)
            username = f"@{user_info.username}" if user_info.username else "None"
            await bot.send_message(
                admin, 
                f'• دخل شخص جديد الي البوت الخاص بك 👾\n\n'
                f'- معلومات المستخدم الجديد .\n\n'
                f'- اسمه : <a href="tg://user?id={user_id}">{user_info.first_name}</a>\n'
                f'- معرفه : {username}\n'
                f'- ايديه : {user_id}\n\n'
                f'• اجمالي الاعضاء : {members}',
                parse_mode="html"
            )
        except:
            pass
    else:
        coins = db.get(f"user_{user_id}")["coins"]
    
    # إنشاء أزرار المستخدم العادي
    buttons = [
        [Button.inline("- شراء رقم ✅ .", data="buy")],
        [
            Button.inline("- سحب رصيد 💰.", data="withdraw"),
            Button.inline("- تحويل رصيد ♻️.", data="transfer")
        ],
        [
            Button.inline("- الدعم 👨‍✈️.", data="support"),
            Button.inline("- القوانين 🔐.", data="rules")
        ]
    ]
    
    # إنشاء أزرار الأدمن
    if user_id == admin or user_id in db.get("admins"):
        keyboard = [
            [Button.inline("- اعدادات الارقام 🚀 .", data="numbers_settings")],
            [
                Button.inline("- الاشتراك الاجباري 〽️.", data="force_subscription"), 
                Button.inline("- قسم الادمنيه 👨‍✈️.", data="admins_section")
            ],
            [
                Button.inline("- قسم البيع 💰 .", data="sell_section"),
            ],
            [
                Button.inline("- قسم الرصيد 🤍.", data="balance_section"), 
                Button.inline("- قسم الحظر 🚫.", data="ban_section"), 
            ],
            [
                Button.inline("- قناة اثباتات التسليم 🖤 .", data="trust_channel"),
            ],
            [
                Button.inline("- تعديل رسالة القوانين 🔐 .", data="edit_rules"),
            ],
        ]
        await event.reply(msgs['ADMIN_MESSAGE'], buttons=keyboard)
    
    await event.reply(msgs['START_MESSAGE'].format(user_id, coins), buttons=buttons)

# ============================================
# دوال الأزرار
# ============================================
@bot.on(events.CallbackQuery(pattern=b'numbers_settings'))
async def numbers_settings(event):
    await event.answer(' مرحباً بك في قسم الارقام ☎️ .')
    await event.edit(
        '** 🚀︙مرحبا بك عزيزي بقسم الارقام ** \n'
        '✅︙يمكنك التحكم في ارقامك بكل سهوله \n'
        '👤︙الارقام يتم تحديثها تلقائي \n'
        '**✳️︙ماذا تنتظر اذهب الان للتحكم في الارقام **',
        buttons=[
            [Button.inline("- عدد ارقام البوت 🚀.", data="bot_numbers_count")],
            [
                Button.inline("- اضافة دوله 🌎.", data="add_country"),
                Button.inline("- حذف دوله ❌.", data="delete_country")
            ],
            [
                Button.inline("- اضافة رقم ✅.", data="add_number"),
                Button.inline("- حذف رقم ⛔.", data="delete_number")
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]
        ]
    )

@bot.on(events.CallbackQuery(pattern=b'force_subscription'))
async def force_subscription(event):
    await event.answer(' مرحباً بك في قسم االاشتراك الاجباري 〽️️ .')
    await event.edit(
        '** 〽️︙اختر ماذا تريده من قسم الاشتراك الاجباري **',
        buttons=[
            [
                Button.inline("- اضافة قناه 🌟.", data="add_channel"),
                Button.inline("- حذف قناه ⛔.", data="delete_channel")
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]
        ]
    )

@bot.on(events.CallbackQuery(pattern=b'admins_section'))
async def admins_section(event):
    await event.answer(' مرحباً بك في قسم الادمنيه 👨‍✈️️ .')
    await event.edit(
        '** 👨‍✈️️︙اختر ماذا تريده من قسم الادمنيه **',
        buttons=[
            [
                Button.inline("- اضافة ادمن 🤍.", data="add_admin"),
                Button.inline("- حذف ادمن ✖️.", data="delete_admin")
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]
        ]
    )

@bot.on(events.CallbackQuery(pattern=b'sell_section'))
async def sell_section(event):
    await event.answer(' مرحباً بك في قسم البيع .')
    await event.edit(
        '**💰︙اختر ماذا تريده من قسم البيع **',
        buttons=[
            [
                Button.inline("- تغيير سعر شراء 🚀.", data="change_buy_price"),
                Button.inline("- تغيير سعر بيع ✅.", data="change_sell_price")
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]
        ]
    )

@bot.on(events.CallbackQuery(pattern=b'balance_section'))
async def balance_section(event):
    await event.answer(' مرحباً بك في قسم النقاط .')
    await event.edit(
        '**💰︙اختر ماذا تريده من قسم النقاط **',
        buttons=[
            [
                Button.inline("- اضافة رصيد 💰.", data="add_balance"),
                Button.inline("- خصم رصيد ✨.", data="subtract_balance")
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]
        ]
    )

@bot.on(events.CallbackQuery(pattern=b'ban_section'))
async def ban_section(event):
    await event.answer(' مرحباً بك في قسم الحظر .')
    await event.edit(
        '**🚫︙اختر ماذا تريده من قسم الحظر **',
        buttons=[
            [
                Button.inline("- حظر شخص 🚫.", data="ban_user"),
                Button.inline("- الغاء حظر ✅.", data="unban_user")
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]
        ]
    )

@bot.on(events.CallbackQuery(pattern=b'withdraw'))
async def withdraw_balance(event):
    user_id = event.chat_id
    user_data = db.get(f"user_{user_id}")
    
    if user_data["coins"] < 1:
        await event.answer(" الحد الأدنى للسحب هو 1$.")
        return
    
    async with bot.conversation(user_id) as conv:
        await conv.send_message("- أرسل رقم الكاش الخاص بك أو محفظتك.")
        cash_info = await conv.get_response()
        
        await conv.send_message("- أدخل الكمية التي تريد سحبها.")
        amount_info = await conv.get_response()
        
        try:
            amount = float(amount_info.text)
            if amount > user_data["coins"]:
                await conv.send_message("- لا يمكنك سحب أكثر مما لديك من الرصيد.")
                return
            user_data["coins"] -= amount
            db.set(f"user_{user_id}", user_data)
            
            await bot.send_message(
                admin, 
                f"• تم سحب الرصيد بنجاح من عضو:\n\n"
                f"- ايديه: {user_id}\n"
                f"- يوزره: @{event.sender.username if event.sender.username else 'لا يوجد'}\n"
                f"- الرسالة: {cash_info.text}\n"
                f"- مبلغ الرصيد المسحوب: {amount}",
                buttons=[[Button.inline("✅︙تاكيد عملية التحويل .", data=f"confirm_withdraw_{user_id}")]]
            )
            
            await conv.send_message(f"- تم سحب {amount} من رصيدك بنجاح.")
        except ValueError:
            await conv.send_message("- يجب إدخال رقم صحيح لكمية الرصيد.")

@bot.on(events.CallbackQuery(pattern=b'confirm_withdraw_'))
async def confirm_withdraw(event):
    data = event.data.decode('utf-8')
    user_id = int(data.split('_')[-1])
    
    await bot.send_message(user_id, "- تم تحويل الرصيد بنجاح.")
    await event.edit("تم إرسال الرسالة للعضو بنجاح.")

@bot.on(events.CallbackQuery(pattern=b'support'))
async def support_button(event):
    user_id = event.chat_id
    
    async with bot.conversation(user_id) as conv:
        await conv.send_message("ارسل رسالتك و سيتم الرد عليك من قبل الدعم بعد فتره من الزمن.", 
                              buttons=[Button.inline("رجوع", data="main")])
        response = await conv.get_response()
        
        user_info = await client.get_entity(user_id)
        username = f"@{user_info.username}" if user_info.username else "None"
        
        await bot.send_message(
            admin,
            f"رسالة جديدة من الدعم:\n\n"
            f"- اسم المستخدم: <a href='tg://user?id={user_id}'>{user_info.first_name}</a>\n"
            f"- معرف المستخدم: {username}\n"
            f"- ايدي المستخدم: {user_id}\n\n"
            f"الرسالة: {response.text}",
            parse_mode="html",
            buttons=[Button.inline("الرد على العضو", data=f"reply_{user_id}")]
        )
        await conv.send_message("تم إرسال رسالتك إلى الدعم، سيتم الرد عليك في أقرب وقت ممكن.")

@bot.on(events.CallbackQuery(pattern=b'rules'))
async def rules_button(event):
    rules_message = db.get("rules_message")
    await event.edit(rules_message, buttons=[Button.inline("رجوع", data="main")])

@bot.on(events.CallbackQuery(pattern=b'edit_rules'))
async def edit_rules_button(event):
    async with bot.conversation(admin) as conv:
        await conv.send_message("الرجاء إرسال رسالة القوانين الجديدة.")
        response = await conv.get_response()
        
        db.set("rules_message", response.text)
        await conv.send_message("تم تحديث رسالة القوانين بنجاح.")

# ============================================
# المعالجة الرئيسية للأزرار
# ============================================
@client.on(events.callbackquery.CallbackQuery())
async def start_lis(event):
    data = event.data.decode('utf-8')
    user_id = event.chat_id
    bans = db.get('bad_guys') if db.exists('bad_guys') else []
    
    # التحقق من الاشتراك الإجباري
    try:
        force = db.get("force")
        for channel in force:
            result = await client(functions.channels.GetParticipantRequest(
                channel=channel,
                participant=user_id
            ))
    except Exception as a:
        if force:
            channel = force[0]
            await event.edit(f"- عليك الاشتراك بقناة البوت اولاً لتتمكن من استخدامه.\n\n@{channel}\n- إشترك ثم أرسل /start")
            return
    
    if user_id in bans:
        return
    
    # القائمة الرئيسية
    if data == "main":
        coins = db.get(f"user_{user_id}")["coins"]
        buttons = [
            [Button.inline("- شراء رقم ✅ .", data="buy")],
            [
                Button.inline("- سحب رصيد 💰.", data="withdraw"),
                Button.inline("- تحويل رصيد ♻️.", data="transfer")
            ],
            [
                Button.inline("- الدعم 👨‍✈️.", data="support"),
                Button.inline("- القوانين 🔐.", data="rules")
            ]
        ]
        await event.edit(msgs['START_MESSAGE'].format(event.chat_id, coins), parse_mode='markdown', buttons=buttons)
        return
    
    # لوحة الأدمن
    if data == "admin_panel":
        keyboard = [
            [Button.inline("- اعدادات الارقام 🚀 .", data="numbers_settings")],
            [
                Button.inline("- الاشتراك الاجباري 〽️.", data="force_subscription"), 
                Button.inline("- قسم الادمنيه 👨‍✈️.", data="admins_section")
            ],
            [Button.inline("- قسم البيع 💰 .", data="sell_section")],
            [
                Button.inline("- قسم الرصيد 🤍.", data="balance_section"), 
                Button.inline("- قسم الحظر 🚫.", data="ban_section")
            ],
            [Button.inline("- قناة اثباتات التسليم 🖤 .", data="trust_channel")],
            [Button.inline("- تعديل رسالة القوانين 🔐 .", data="edit_rules")]
        ]
        await event.edit(msgs['ADMIN_MESSAGE'], buttons=keyboard)
        return
    
    # قسم شراء الرقم
    if data == "buy" or data == "back":
        countries = db.get("countries")
        buttons = []
        row = []
        for code in countries:
            calling_code = code['calling_code']
            name = code['name']
            price = code['price']
            if len(row) < 2:
                row.append(Button.inline(text=f"{name} : {price} $", data=f"countries_{calling_code}_{name}_{price}"))
            else:
                buttons.append(row)
                row = [Button.inline(text=f"{name} : {price} $", data=f"countries_{calling_code}_{name}_{price}")]
        if row:
            buttons.append(row)
        
        buttons.append([Button.inline(text="رجوع ↩️", data="main")])
        await event.edit(msgs['COUNTRY_LIST'], parse_mode='markdown', buttons=buttons)
        return
    
    # قسم تغيير سعر البيع (للأدمن)
    if data == "change_sell_price":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        countries = db.get("countries")
        buttons = []
        row = []
        for code in countries:
            calling_code = code['calling_code']
            name = code['name']
            price = code['sell_price']
            if len(row) < 2:
                row.append(Button.inline(text=f"{name} : {price} $", data=f"chs_{calling_code}_{name}_{price}"))
            else:
                buttons.append(row)
                row = [Button.inline(text=f"{name} : {price} $", data=f"chs_{calling_code}_{name}_{price}")]
        if row:
            buttons.append(row)
        
        buttons.append([Button.inline(text="رجوع ↩️", data="admin_panel")])
        await event.edit("- اختر الدولة التي تريد تغيير سعرها\n- سعر البيع هو السعر بجانب اسم الدولة", parse_mode='markdown', buttons=buttons)
        return 
    
    if data.startswith("chs_"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان سعر البيع الجديد الذي تريد تعيينه لدولة {name}")
            ch = await x.get_response()
            try:
                price = float(ch.text)
            except:
                await x.send_message(f"- برجاء ارسل العدد ارقام او ارقام عشرية ")
                return
            countries = db.get("countries")
            for i in countries:
                if calling_code == i['calling_code']:
                    i['sell_price'] = price
                    db.set("countries", countries)
                    await x.send_message(f"- تم تغيير سعر دولة {name} الي {price}")
                    return
            await x.send_message(f"- حدث خطأ اثناء تغيير سعر الخدمة ❌")
    
    # قسم تغيير سعر الشراء (للأدمن)
    if data == "change_buy_price":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        countries = db.get("countries")
        buttons = []
        row = []
        for code in countries:
            calling_code = code['calling_code']
            name = code['name']
            price = code['price']
            if len(row) < 2:
                row.append(Button.inline(text=f"{name} : {price} $", data=f"chg_{calling_code}_{name}_{price}"))
            else:
                buttons.append(row)
                row = [Button.inline(text=f"{name} : {price} $", data=f"chg_{calling_code}_{name}_{price}")]
        if row:
            buttons.append(row)
        
        buttons.append([Button.inline(text="رجوع ↩️", data="admin_panel")])
        await event.edit("- اختر الدولة التي تريد تغيير سعرها", parse_mode='markdown', buttons=buttons)
        return 
    
    if data.startswith("chg_"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان السعر الجديد الذي تريد تعيينه لدولة {name}")
            ch = await x.get_response()
            try:
                price = float(ch.text)
            except:
                await x.send_message(f"- برجاء ارسل العدد ارقام او ارقام عشرية ")
                return
            countries = db.get("countries")
            for i in countries:
                if calling_code == i['calling_code']:
                    i['price'] = price
                    db.set("countries", countries)
                    await x.send_message(f"- تم تغيير سعر دولة {name} الي {price}")
                    return
            await x.send_message(f"- حدث خطأ اثناء تغيير سعر الخدمة ❌")
    
    # قسم الاشتراك الإجباري (للأدمن)
    if data == "add_channel":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            force = db.get("force")
            await x.send_message(f"- ارسل الان معرف او رابط قناة الاشتراك الاجباري.")
            ch = await x.get_response()
            channel = ch.text.replace('https://t.me/', '').replace('@', '').replace(" ", "")
            if channel in force:
                await x.send_message(f"- هذه القناة ضمن قنوات الاشتراك الاجباري بالفعل!.")
                return
            force.append(channel)
            db.set("force", force)
            await x.send_message(f"- تم حفظ قناة الاشتراك الاجباري بنجاح.")
            return
            
    if data == "delete_channel":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            force = db.get("force")
            await x.send_message(f"- ارسل الان معرف او رابط قناة الاشتراك الاجباري لحذفها.")
            ch = await x.get_response()
            channel = ch.text.replace('https://t.me/', '').replace('@', '').replace(" ", "")
            if channel not in force:
                await x.send_message(f"- هذه القناة ليست ضمن قنوات الاشتراك الاجباري.")
                return
            force.remove(channel)
            db.set("force", force)
            await x.send_message(f"- تم حذف قناة الاشتراك الاجباري بنجاح.")
            return
    
    # قسم قناة الثقة (للأدمن)
    if data == "trust_channel":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل معرف او رابط قناة اثباتات التسليم.")
            ch = await x.get_response()
            channel = ch.text.replace('https://t.me/', '').replace('@', '').replace(" ", "")
            try:
                message = "- تم تفعيل قناة اثباتات التسليم بنجاح ✅"
                await client.send_message(channel, message)
            except:
                message = "- حدث خطأ ❌، تأكد من رفع البوت ادمن في قناتك مع صلاحية ارسال الرسائل"
                await x.send_message(message)
                return
            message = "- تم تفعيل قناة اثباتات التسليم بنجاح ✅"
            await x.send_message(message)
            db.set("trust_channel", channel)
    
    # قسم تحويل الرصيد
    if data == "transfer":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(msgs['TRANSFER_MESSAGE'])
            iii = await x.get_response()
            try:
                id = int(iii.text)
            except:
                return await x.send_message("- ارسل ايدي المستخدم بشكل صحيح!.")
            
            if user_id == id:
                return await x.send_message("- لا يمكنك تحويل الرصيد لنفسك!.")
            
            if not db.exists(f"user_{id}"):
                return await x.send_message("- هذا المستخدم غير موجود ضمن بياناتنا!.")
            
            less = db.get("transfer_minimum") if db.exists("transfer_minimum") else 5
            await x.send_message(f"**• حسنا قم بإرسال الرصيد الذي تود تحويله ♻**\n\n- أدنى حد للتحويل {less} $")
            cou = await x.get_response()
            
            try:
                count = float(cou.text)
            except:
                return await x.send_message("- ارسل الرصيد بشكل صحيح في صورة ارقام او ارقام عشرية!.")
            
            info = db.get(f"user_{user_id}")
            commission = count * 0.02
            total = count + commission
            
            if info['coins'] < total:
                return await x.send_message("- رصيد غير كافٍ لتحويل هذا القدر من الرصيد!.")
            
            if less > count:
                return await x.send_message(f"- الحد الادني لتحويل الرصيد هو {less} $!.")
            
            info['coins'] -= total
            db.set(f"user_{user_id}", info)
            
            acc = db.get(f"user_{id}")
            acc['coins'] += float(cou.text)
            db.set(f"user_{id}", acc)
            
            await client.send_message(id, f"**- تم استلام مبلغ من الرصيد 📥**\n\n- قدره : {float(cou.text)} $\n- من : `{user_id}`")
            await x.send_message(f"**- تم ارسال مبلغ من الرصيد 📤**\n\n- قدره : {float(cou.text)} $\n- الي : `{id}`")
            await client.send_message(
                admin, 
                f"**• تمت عملية تحويل رصيد ♻️**\n\n"
                f"- من : `{user_id}`\n"
                f"- إلي : `{id}`\n"
                f"- المبلغ : {cou.text}$\n\n"
                f"**• عمولة التحويل : {commission}$**"
            )
    
    # قسم إضافة رصيد (للأدمن)
    if data == "add_balance":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان ايدي الشخص الذي تريد اضافة رصيد له.")
            id_msg = await x.get_response()
            
            if not db.exists(f"user_{id_msg.text}"):
                await x.send_message(f"- هذا المستخدم لم ينضم الي البوت بعد.")
                return
            
            info = db.get(f"user_{id_msg.text}")
            await x.send_message(f"- المستخدم : {id_msg.text}\n- رصيده : {info['coins']} $\n\n- ارسل الان عدد الرصيد الذي تريد اضافته المستخدم")
            count = await x.get_response()
            
            try:
                info['coins'] += float(count.text)
            except:
                await x.send_message(f"- ارسل عدد الرصيد ارقام او ارقام عشرية فقط.")
                return
            
            db.set(f"user_{id_msg.text}", info)
            await x.send_message(f"- تم اضافة الرصيد بنجاح.✅\n\n- رصيده الان : {info['coins']} $")
            
            message = f"- تم اضافة {count.text}$ الي رصيدك. ✅\n\n- رصيدك الحالي : {info['coins']} $"
            await client.send_message(int(id_msg.text), message)
            return
    
    # قسم خصم رصيد (للأدمن)
    if data == "subtract_balance":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان ايدي الشخص الذي تريد خصم رصيد منه.")
            id_msg = await x.get_response()
            
            if not db.exists(f"user_{id_msg.text}"):
                await x.send_message(f"- هذا المستخدم لم ينضم الي البوت بعد.")
                return
            
            info = db.get(f"user_{id_msg.text}")
            await x.send_message(f"- المستخدم : {id_msg.text}\n- رصيده : {info['coins']} $\n\n- ارسل الان عدد الرصيد الذي تريد خصمه من المستخدم")
            count = await x.get_response()
            
            try:
                info['coins'] -= float(count.text)
            except:
                await x.send_message(f"- ارسل عدد الرصيد ارقام او ارقام عشرية فقط.")
                return
            
            db.set(f"user_{id_msg.text}", info)
            await x.send_message(f"- تم خصم الرصيد بنجاح.\n- رصيده الان : {info['coins']} $")
            return
    
    # قسم الحظر (للأدمن)
    if data == "ban_user":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان ايدي الشخص الذي تريد حظره من استخدام البوت.")
            id_msg = await x.get_response()
            
            try:
                i = int(id_msg.text)
            except:
                await x.send_message(f"- ارسل ايدي المستخدم بشكل صحيح.")
                return
            
            bans = db.get('bad_guys') if db.exists('bad_guys') else []
            if id_msg.text in bans:
                await x.send_message(f"- هذا المستخدم محظور من البوت بالفعل!.")
                return
            
            bans.append(id_msg.text)
            db.set("bad_guys", bans)
            await x.send_message(f"- تم حظر المستخدم من إستخدام البوت.")
            return
    
    # قسم إلغاء الحظر (للأدمن)
    if data == "unban_user":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان ايدي الشخص الذي تريد رفع حظره من استخدام البوت.")
            id_msg = await x.get_response()
            
            try:
                i = int(id_msg.text)
            except:
                await x.send_message(f"- ارسل ايدي المستخدم بشكل صحيح.")
                return
            
            bans = db.get('bad_guys') if db.exists('bad_guys') else []
            if id_msg.text not in bans:
                await x.send_message(f"- هذا المستخدم غير محظور من البوت بالفعل!.")
                return
            
            bans.remove(id_msg.text)
            db.set("bad_guys", bans)
            await x.send_message(f"- تم رفع حظر المستخدم من إستخدام البوت.")
            return
    
    # قسم عدد الأرقام (للأدمن)
    if data == "bot_numbers_count":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        count = 0
        keys = db.keys("accounts_%")
        for i in keys:
            count += len(db.get(i[0]))
        return await event.answer(f"- إجمالي ارقام البوت المسجلة : {count}.", alert=True)
    
    # قسم حذف حساب (للأدمن)
    if data == "delete_number":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        countries = db.get("countries")
        buttons = []
        row = []
        for code in countries:
            calling_code = code['calling_code']
            name = code['name']
            price = code['price']
            if len(row) < 2:
                row.append(Button.inline(text=f"{name} : {price} $", data=f"show_{calling_code}_{name}_{price}"))
            else:
                buttons.append(row)
                row = [Button.inline(text=f"{name} : {price} $", data=f"show_{calling_code}_{name}_{price}")]
        if row:
            buttons.append(row)
        
        buttons.append([Button.inline(text="رجوع ↩️", data="numbers_settings")])
        await event.edit("- اختر الدولة التي تريد حذف رقم منها", parse_mode='markdown', buttons=buttons)
        return
    
    if data.startswith("show_"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        
        if accounts == []:
           return await event.answer("- لا توجد أي حسابات في هذه الدولة.", alert=True)
        
        buttons = []
        for count, i in enumerate(accounts, 1):
            buttons.append([Button.inline(f"{count}: +{i['phone_number']}", data=f"v:{i['phone_number']}:{calling_code}:{name}:{price}")])
        
        buttons.append([Button.inline("رجوع ↩️", data=f"delete_number")])
        await event.edit(f"- اليك قائمة الحسابات المسجلة لدولة : {name}", parse_mode='markdown', buttons=buttons)
        return
    
    if data.startswith("v:"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        phone_number = data.split(':')[1]
        calling_code = data.split(':')[2]
        name = data.split(':')[3]
        price = data.split(':')[4]
        
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        text = ""
        for i in info:
            if i['phone_number'] == phone_number:
                text = f"- الحساب : `+{i['phone_number']}`\n- كلمة السر : `{i['two-step']}`\n\n**• اختر من الازرار ما تود فعله بهذه الحساب**"
        
        keyboard = [
            [Button.inline("الحصول علي الكود", data=f"get:{phone_number}:{calling_code}:{name}:{price}")],
            [Button.inline(f"+{phone_number} | Delete ❌", data=f"del:{phone_number}:{calling_code}:{name}")],
            [Button.inline("رجوع ↩️", data=f"show_{calling_code}_{name}_{price}")]
        ]
        
        await event.edit(text, parse_mode='markdown', buttons=keyboard)
        return
    
    if data.startswith("del:"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        phone_number = data.split(':')[1]
        calling_code = data.split(':')[2]
        name = data.split(':')[3]
        text = f"- الرقم : `+{phone_number}`\n\n**- هل انت متاكد من حذف الرقم ؟**"
        
        keyboard = [
            [
                Button.inline("رجوع ↩️", data=f"v:{phone_number}:{calling_code}:{name}"),
                Button.inline("حذف ❌", data=f"del_done:{phone_number}:{calling_code}:{name}")
            ]
        ]
        
        await event.edit(text, parse_mode='markdown', buttons=keyboard)
        return
    
    if data.startswith("del_done:"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        phone_number = data.split(':')[1]
        calling_code = data.split(':')[2]
        name = data.split(':')[3]
        
        keyboard = [[Button.inline("رجوع ↩️", data="numbers_settings")]]
        
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        for i in info:
            if i['phone_number'] == phone_number:
                info.remove(i)
                db.set(f"accounts_{calling_code}", info)
                await event.edit(f"- تم حذف الرقم `+{phone_number}` من قائمة الارقام المسجلة في دولة {name}✅", 
                                parse_mode='markdown', buttons=keyboard)
                return
        
        await event.edit(f"- فشل حذف الرقم `+{phone_number}` من قائمة الارقام المسجلة في دولة {name} ❌", 
                        parse_mode='markdown', buttons=keyboard)
        return
    
    # قسم إضافة رقم (للأدمن)
    if data == "add_number":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        countries = db.get("countries")
        buttons = []
        row = []
        for code in countries:
            calling_code = code['calling_code']
            name = code['name']
            price = code['price']
            if len(row) < 2:
                row.append(Button.inline(text=f"{name} : {price} $", data=f"rig_{calling_code}_{name}_{price}"))
            else:
                buttons.append(row)
                row = [Button.inline(text=f"{name} : {price} $", data=f"rig_{calling_code}_{name}_{price}")]
        if row:
            buttons.append(row)
        
        buttons.append([Button.inline(text="رجوع ↩️", data="numbers_settings")])
        await event.edit("- اختر الدولة التي تريد اضافة الرقم بها", parse_mode='markdown', buttons=buttons)
        return
    
    if data.startswith("rig_"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان رقم حساب التليجرام مع رمز النداء لاضافته الي قائمة حسابات دولة {name}")
            txt = await x.get_response()
            phone_number = txt.text.replace("+", "").replace(" ", "")
            
            app = TelegramClient(StringSession(), api_id=API_ID, api_hash=API_HASH)
            await app.connect()
            password = None
            
            try:
                sent_code = await app.send_code_request(phone_number)
            except (ApiIdInvalidError):
                await x.send_message("خطأ في API_ID أو API_HASH")
                return
            except (PhoneNumberInvalidError):
                await x.send_message("رقم الهاتف غير صالح")
                return
            
            await x.send_message("- تم ارسال كود التحقق الخاص بك علي حسابك علي تليجرام.\n\n- ارسل الكود بالتنسيق التالي : 1 2 3 4 5")
            txt = await x.get_response()
            code = txt.text.replace(" ", "")
            
            try:
                await app.sign_in(phone_number, code, password=None)
                string_session = app.session.save()
                data_dict = {"phone_number": phone_number, "two-step": "لا يوجد", "session": string_session}
                accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                accounts.append(data_dict)
                db.set(f"accounts_{calling_code}", accounts)
                
                # تفعيل التحقق بخطوتين
                try:
                    await enable_password(string_session, new_password)
                except:
                    pass
                    
                await x.send_message(f"- تم اضافة الحساب الي قائمة الحسابات لدولة {name}\n- عدد ارقام هذه الدولة : {len(accounts)}\n\n- الرقم جاهز الان للبيع ✅")
            
            except (PhoneCodeInvalidError):
                await x.send_message("الكود غير صحيح")
                return
            except (PhoneCodeExpiredError):
                await x.send_message("الكود منتهي الصلاحية")
                return
            except (SessionPasswordNeededError):
                await x.send_message("- ارسل رمز التحقق بخطوتين الخاص بحسابك")
                txt = await x.get_response()
                password = txt.text
                try:
                    await app.sign_in(password=password)
                except (PasswordHashInvalidError):
                    await x.send_message("كلمة المرور غير صحيحة")
                    return
                
                string_session = app.session.save()
                data_dict = {"phone_number": phone_number, "two-step": password, "session": string_session}
                accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                accounts.append(data_dict)
                db.set(f"accounts_{calling_code}", accounts)
                
                # تغيير كلمة المرور إلى 2010
                try:
                    await change_password(string_session, password, new_password)
                except:
                    pass
                    
                await x.send_message(f"- تم اضافة الحساب الي قائمة الحسابات لدولة {name}\n- عدد ارقام هذه الدولة : {len(accounts)}\n\n- الرقم جاهز الان للبيع ✅")
        return
    
    # الحصول على الكود
    if data.startswith("get:"):
        phone_number = data.split(':')[1]
        calling_code = data.split(':')[2]
        name = data.split(':')[3]
        price = data.split(':')[4]
        
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        keyboard = [[Button.inline("رجوع ↩️", data="main")]]
        
        for i in info:
            if i['phone_number'] == phone_number:
                code = await get_code(i['session'])
                try:
                    cd = int(code)
                    text = f"الحساب : `+{i['phone_number']}`\nتحقق بخطوتين : `{i['two-step']}`\n✅ الكود : `{code}`\n\nتم ايجاد الكود، سيتم ايقاف الاتصال بالحساب"
                    now = datetime.datetime.now()
                    current_time = now.strftime("%Y-%m-%d %H:%M:%S")
                    
                    bots = await client.get_me()
                    user_info = await client.get_entity(bots.id)
                    keyboards = [[types.KeyboardButtonUrl("شراء حساب تليجرام", url=f"https://t.me/{user_info.username}")]]
                    
                    if db.exists("trust_channel"):
                        await client.send_message(
                            db.get("trust_channel"),
                            msgs['TRUST_MESSAGE'].format(
                                name,
                                f"{phone_number}"[:8],
                                price,
                                f"{user_id}"[:8],
                                code,
                                current_time
                            ),
                            buttons=keyboards,
                            parse_mode="markdown"
                        )
                    
                    info.remove(i)
                    db.set(f"accounts_{calling_code}", info)
                except Exception as a:
                    text = f"الحساب : `+{i['phone_number']}`\nتحقق بخطوتين : `{i['two-step']}`\n❌ الكود : `{code}`\n\nلم يتم ايجاد الكود."
                
                async with bot.conversation(event.chat_id) as x:
                    await x.send_message(text, buttons=keyboard)
        return
    
    # إضافة دولة (للأدمن)
    if data == "add_country":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان الدولة مع العلم الخاص بها مثال:\n- مصر 🇪🇬")
            name = await x.get_response()
            await x.send_message(f"- ارسل الان رمز النداء الخاص بدولة {name.text} متبوع بـ + مثال\n: +20")
            calling_code = await x.get_response()
            await x.send_message(f"- ارسل الان سعر الرقم لهذه الدولة بعملة الـ $")
            price = await x.get_response()
            
            try:
                am = float(price.text)
            except:
                await x.send_message(f"- رجاء ارسل رقم فقط، اعد تسجيل الدولة")
                return
            
            await x.send_message(f"- ارسل الان سعر بيع الارقام لدولة {name.text}")
            sell_price = await x.get_response()
            
            countries = db.get("countries")
            countries.append({
                "name": name.text, 
                "calling_code": calling_code.text, 
                "price": price.text, 
                "sell_price": sell_price.text
            })
            db.set("countries", countries)
            await x.send_message(f"- تم حفظ الدولة بنجاح ✅\n- عدد الدول المضافة : {len(countries)}")
            return
    
    # حذف دولة (للأدمن)
    if data == "delete_country":
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        countries = db.get("countries")
        buttons = []
        row = []
        for code in countries:
            calling_code = code['calling_code']
            name = code['name']
            price = code['price']
            if len(row) < 2:
                row.append(Button.inline(text=f"{name} : {price} $", data=f"delete_{calling_code}_{name}_{price}"))
            else:
                buttons.append(row)
                row = [Button.inline(text=f"{name} : {price} $", data=f"delete_{calling_code}_{name}_{price}")]
        if row:
            buttons.append(row)
        
        buttons.append([Button.inline(text="رجوع ↩️", data="numbers_settings")])
        await event.edit("- اختر الدولة التي تريد حذفها", parse_mode='markdown', buttons=buttons)
        return
    
    if data.startswith("delete_"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        countries = db.get("countries")
        
        buttons = [[Button.inline("رجوع ↩️", data="delete_country")]]
        
        for country_data in countries:
            if country_data["calling_code"] == calling_code:
                countries.remove(country_data)
                db.set("countries", countries)
                await event.edit("- تم حذف الدولة بنجاح ✅", parse_mode='markdown', buttons=buttons)
                return
        
        await event.edit("- فشل حذف الدولة ❌", parse_mode='markdown', buttons=buttons)
        return
    
    # اختيار الدولة للشراء
    if data.startswith("countries_"):
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        coins = db.get(f"user_{user_id}")['coins']
        
        if float(coins) < float(price):
            return await event.answer("- رصيدك لا يكفي لشراء اي ارقام من هذه الدولة.", alert=True)
        
        accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        if accounts == []:
            return await event.answer("- لا توجد أي حسابات في هذه الدولة.", alert=True)
        
        keyboard = [
            [
                Button.inline("الغاء ❌", data="back"),
                Button.inline("تأكيد ✅", data=f"buy_{calling_code}_{name}_{price}")
            ]
        ]
        
        await event.edit(msgs['BUY_MESSAGE'].format(name, price), parse_mode='markdown', buttons=keyboard)
        return
    
    # تأكيد الشراء
    if data.startswith("buy_"):
        calling_code = data.split('_')[1]
        name = data.split('_')[2]
        price = data.split('_')[3]
        
        acc = db.get(f"user_{user_id}")
        acc['coins'] -= float(price)
        db.set(f"user_{user_id}", acc)
        
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        if info:
            i = random.choice(info)
            text = f"- الحساب : `+{i['phone_number']}`\n- تحقق بخطوتين : `{i['two-step']}`\n\n**• قم بتطلب الحصول علي الكود اولا ثم اضغط علي الزر ادناه**"
            keyboard = [[Button.inline("الحصول علي الكود", data=f"get:{i['phone_number']}:{calling_code}:{name}:{price}")]]
            await event.edit(text, buttons=keyboard)
    
    # إضافة أدمن (للأدمن)
    if data == "add_admin":
        if user_id != admin:
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الادمن الذي تريد رفعه")
            name = await x.get_response()
            
            try:
                id = int(name.text)
            except:
                return await x.send_message("- ارسل الايدي ارقام فقط")
            
            admins = db.get("admins")
            if id in admins:
                return await x.send_message("- العضو ادمن بالفعل ❌")
            
            admins.append(id)
            db.set("admins", admins)
            await x.send_message("- تم اضافة العضو ادمن بنجاح ✅")
    
    # حذف أدمن (للأدمن)
    if data == "delete_admin":
        if user_id != admin:
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الادمن الذي تريد حذفه")
            name = await x.get_response()
            
            try:
                id = int(name.text)
            except:
                return await x.send_message("- ارسل الايدي ارقام فقط")
            
            admins = db.get("admins")
            if id not in admins:
                return await x.send_message("- العضو ليس ادمن بالبوت ❌")
            
            admins.remove(id)
            db.set("admins", admins)
            await x.send_message("- تم ازالة العضو من الادمن بنجاح ✅")
    
    # الرد على الأعضاء (للأدمن)
    if data.startswith("reply_"):
        if user_id != admin and user_id not in db.get("admins"):
            await event.answer("🚫 غير مصرح لك", alert=True)
            return
            
        reply_user_id = int(data.split('_')[1])
        
        async with bot.conversation(admin) as conv:
            await conv.send_message("الرجاء إرسال الرسالة التي تريد إرسالها للعضو.")
            response = await conv.get_response()
            
            await bot.send_message(reply_user_id, f"رسالة من الدعم: {response.text}")
            await conv.send_message("تم إرسال الرسالة للعضو بنجاح.")

# ============================================
# تشغيل البوت
# ============================================
if __name__ == "__main__":
    print("""
    🤖 بوت بيع حسابات التليجرام
    📱 البوت يعمل الآن...
    """)
    
    try:
        client.run_until_disconnected()
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف البوت")
    except Exception as e:
        print(f"❌ خطأ: {e}")