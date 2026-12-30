import os, time, random, sqlite3, hashlib, threading, urllib.parse, json, hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import telebot
from telebot import types

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except Exception:
    psycopg2 = None
    RealDictCursor = None

TOKEN = "8740453719:AAGdfEaOYhAg1UiTL9BdMnSqrg_Mqrsrw_Q"
BOT_VERSION = "V8"
ADMIN_MAIN = "raouf100k"
APPROVERS = {"raouf100k", "shad6w66"}
LOG_CHANNEL = "@daliltika"
DB_PATH = os.environ.get("DB_PATH", "bot_v4.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
BOT_USERNAME = os.environ.get("BOT_USERNAME", "").strip().lstrip("@")
APP_SECRET = os.environ.get("APP_SECRET", "SHADOW_GLORY_PRO_SECRET_V1")

DEFAULT_CHANNELS = [
    ("القناة 1", "https://t.me/daliltika", "@daliltika"),
    ("القناة 2", "https://t.me/F_ONDRAY_FF", "@F_ONDRAY_FF"),
    ("القناة 3", "https://t.me/setupvedeo", "@setupvedeo"),
    ("القناة 4", "https://t.me/shadowxtn", "@shadowxtn"),
]

SHOP_OFFERS = [
    ("كود صالح لمدة 5 ساعات 59 نقطة", 59, 5 * 3600),
    ("كود صالح لمدة 10 ساعات 99 نقطة", 99, 10 * 3600),
    ("كود صالح لمدة 1 يوم 199 نقطة", 199, 86400),
    ("كود صالح لمدة 2 أيام 299 نقطة", 299, 2 * 86400),
    ("كود صالح لمدة 4 أيام 399 نقطة", 399, 4 * 86400),
    ("كود صالح لمدة 1 أسبوع 499 نقطة", 499, 7 * 86400),
    ("كود صالح لمدة 2 أسابيع 799 نقطة", 799, 14 * 86400),
    ("كود صالح لمدة 1 شهر 999 نقطة", 999, 30 * 86400),
    ("كود صالح لمدة 2 شهور 1399 نقطة", 1399, 60 * 86400),
    ("كود دائم مدة غير محدودة 1999 نقطة", 1999, 0),
]

LANGS = ["ar", "fr", "en", "es"]
TEXT = {
    "ar": {
        "sub_msg": "⚠️ عذراً عزيزي، اشترك في قنوات التلغرام ثم اضغط تحقق للدخول للقائمة الرئيسية.",
        "check_btn": "✅ تحقق من هنا", "not_sub": "❌ لم تشترك في جميع القنوات بعد.",
        "home": "👋 أهلاً بك عزيزي🌸، اختر الزر الذي يناسبك أدناه 👇\nإصدار البوت: {ver}⚡\nعدد المستخدمين: {users}",
        "lang_btn": "🌐 تغيير اللغة", "prof_btn": "👤 الملف الشخصي", "pts_btn": "💎 تجميع النقاط",
        "rep_btn": "🛠️ الإبلاغ بمشاكل", "shop_btn": "🛒 المتجر", "adm_btn": "🛡️ لوحة الأدمن",
        "online_btn": "🟢 المستخدمين النشطين الآن", "refresh_btn": "🔄 تحديث",
        "online_txt": "🟢 عدد المستخدمين هو: {count}",
        "back": "🔙 رجوع", "m1": "👥 الطريقة 1", "m2": "🎡 الطريقة رقم 2", "m3": "🔗 الطريقة رقم 3", "m4": "📢 الطريقة رقم 4",
        "m1_txt": "الطريقة 1: شارك رابط الإحالة وكل شخص ينضم للبوت تحصل على 10 نقاط (انسخ بمجرد الضغط عليه)\n<code>{link}</code>",
        "m2_txt": "يمكنك تدوير العجلة مرة كل 24 ساعة للحصول على 5 إلى 15 نقطة.", "spin": "🎡 تدوير العجلة",
        "spin_wait": "⏳ العجلة متاحة بعد: {rem}", "spin_win": "🎉 ربحت {pts} نقطة!",
        "m3_txt": "اختر أحد الأزرار الـ 4 للحصول على رابط الصفحة وجمع 10 نقاط.",
        "m3_slot_txt": "اختصر رابط وفي نهاية الرابط تجد صفحة تطلب منك ايدي حسابك فالبوت هادا هو : <code>{uid}</code> وأدخله واضغط ارسال يظهر لك كود خاص بك مرة واحدة اضغط على زر النسخ وأرسله هنا لتحصل على 10 نقاط.",
        "enter_site": "🌐 الدخول للموقع", "slot_disabled": "⛔ هذا الزر معطل حالياً.",
        "slot_used": "🔒 هذا الزر مستخدم. جرب أزرار أخرى أو عد بعد: {rem}",
        "code_ok": "✅ تم قبول الكود! أضيفت 10 نقاط وتم طردك من الزر لمدة 24 ساعة.", "code_bad": "❌ الكود غير صحيح أو مستخدم.",
        "m4_txt": "اشترك في القنوات التالية، كل قناة تمنحك 20 نقطة:", "sub_claim": "🎁 تأكيد اشتراك (+20/قناة)",
        "rep_txt": "نعتذر بشدة على المشكل الذي تواجهه، راسل المطورين:",
        "shop_txt": "أهلاً بك عزيزي في متجر شراء أكواد تفعيل تطبيق بوت ڨلوري الكلانات ، اختر من الأسفل العرض الذي تريد 👇",
        "no_pts": "❌ عذراً لا يمكنك استخدام هذا الزر لأن النقاط لا تكفي جرب زر آخر.",
        "no_stock": "⚠️ عذراً، لا توجد أكواد متاحة حالياً لهذا العرض، حاول لاحقاً.",
        "ask_dev": "لقد اخترت العرض: {offer}\nأدخل رقم الجهاز الذي يظهر في تطبيق شادو الآن (مثال: AXEB47K9):",
        "confirm_ask": "لقد اخترت العرض \"{offer}\"\n📱 رقم الجهاز: <code>{dev}</code>\nهل تريد التأكيد؟",
        "confirm": "✅ تأكيد", "cancel": "❌ إلغاء",
        "cancelled": "تم إلغاء العملية.",
        "order_sent": "✅ تمت عملية الشراء بنجاح\nالكود الخاص بك هو: <code>{code}</code>\n(يمكنك نسخه بسهولة عبر ضغطة خفيفة عليه)\n🔒 هذا الكود مربوط بجهازك (<code>{dev}</code>) وتم إتلافه بعد إرساله فلا يُعطى لغيرك.\nشكراً لك عزيزي المستخدم ❤️",
        "banned": "🚫 حسابك محضور\nالسبب: اكتشف نظامنا أنشطة غير طبيعية في حسابك\nتم حظره بشكل: {btype}\nالوقت المتبقي: {rem}\nID: <code>{uid}</code>",
        "unban_req_btn": "📩 مراسلة المطور لفك حظر الحساب",
        "unban_req_txt": "عزيزي، إذا كنت تظن أن حسابك حُظر بدون سبب فمازالت أمامك فرصة لفك الحظر من خلال الضغط على الزر أدناه:",
        "perm": "دائم", "temp": "مؤقت", "no_perm": "❌ غير مصرح لك بالدخول إلى لوحة الأدمن.", "lang_done": "✅ تم تغيير اللغة.",
        "prof": "👤 الملف الشخصي\n🆔 ID: <code>{uid}</code>\n💎 النقاط: {pts}\n📅 اليوم: {d}\n📆 آخر أسبوع: {w}\n🗓️ آخر شهر: {m}\n👥 الإحالات: {ref}\n🔗 اليوزر: @{user}",
    },
    "fr": {
        "sub_msg": "⚠️ Désolé, abonnez-vous aux chaînes Telegram puis vérifiez.",
        "check_btn": "✅ Vérifier ici", "not_sub": "❌ Abonnement incomplet.",
        "home": "👋 Bienvenue🌸 ! Choisissez ci-dessous 👇\nVersion: {ver}⚡\nUtilisateurs: {users}",
        "lang_btn": "🌐 Changer la langue", "prof_btn": "👤 Profil", "pts_btn": "💎 Gagner des points",
        "rep_btn": "🛠️ Signaler", "shop_btn": "🛒 Boutique", "adm_btn": "🛡️ Panel Admin",
        "online_btn": "🟢 المستخدمين النشطين الآن", "refresh_btn": "🔄 Actualiser",
        "online_txt": "🟢 عدد المستخدمين هو: {count}",
        "back": "🔙 Retour", "m1": "👥 Méthode 1", "m2": "🎡 Méthode 2", "m3": "🔗 Méthode 3", "m4": "📢 Méthode 4",
        "m1_txt": "Méthode 1 : Partagez votre lien (+10 pts/ami, copiez en appuyant)\n<code>{link}</code>",
        "m2_txt": "Tournez la roue toutes les 24h (5 à 15 pts).", "spin": "🎡 Tourner",
        "spin_wait": "⏳ Disponible dans : {rem}", "spin_win": "🎉 Vous avez gagné {pts} pts !",
        "m3_txt": "Choisissez un bouton (1-4) pour obtenir le lien (+10 pts).",
        "m3_slot_txt": "Entrez votre ID : <code>{uid}</code> sur la page, copiez le code unique et envoyez-le ici (+10 pts).",
        "enter_site": "🌐 الدخول للموقع", "slot_disabled": "⛔ Bouton désactivé.",
        "slot_used": "🔒 Bouton utilisé. Reste : {rem}",
        "code_ok": "✅ Code validé ! +10 pts, verrouillé 24h.", "code_bad": "❌ Code invalide.",
        "m4_txt": "Abonnez-vous aux chaînes (+20 pts/chaîne) :", "sub_claim": "🎁 Valider (+20/chaîne)",
        "rep_txt": "Contactez les développeurs :",
        "shop_txt": "Bienvenue dans la boutique des codes Shadow Glory Pro, choisissez une offre :",
        "no_pts": "❌ Points insuffisants, essayez une autre offre.",
        "no_stock": "⚠️ Aucun code disponible pour cette offre.",
        "ask_dev": "Offre : {offer}\nEntrez l'ID de votre appareil (ex: AXEB47K9) :",
        "confirm_ask": "Offre \"{offer}\"\n📱 Appareil : <code>{dev}</code>\nConfirmer ?",
        "confirm": "✅ Confirmer", "cancel": "❌ Annuler", "cancelled": "Annulé.",
        "order_sent": "✅ Achat réussi !\nVotre code : <code>{code}</code>\nLié à <code>{dev}</code>.",
        "banned": "🚫 Compte banni\nRaison : Activité inhabituelle\nType : {btype}\nRestant : {rem}\nID : <code>{uid}</code>",
        "unban_req_btn": "📩 Contacter le développeur",
        "unban_req_txt": "Si vous pensez que c'est une erreur, cliquez ci-dessous :",
        "perm": "Permanent", "temp": "Temporaire", "no_perm": "❌ Accès refusé.", "lang_done": "✅ Langue mise à jour.",
        "prof": "👤 Profil\n🆔 ID: <code>{uid}</code>\n💎 Points: {pts}\n📅 Aujourd'hui: {d}\n📆 7j: {w}\n🗓️ 30j: {m}\n👥 Parrainages: {ref}\n🔗 @{user}",
    },
    "en": {
        "sub_msg": "⚠️ Please join the Telegram channels then tap Verify.",
        "check_btn": "✅ Verify here", "not_sub": "❌ Join all channels first.",
        "home": "👋 Welcome🌸! Choose below 👇\nBot Version: {ver}⚡\nUsers: {users}",
        "lang_btn": "🌐 Change Language", "prof_btn": "👤 Profile", "pts_btn": "💎 Earn Points",
        "rep_btn": "🛠️ Report Issue", "shop_btn": "🛒 Store", "adm_btn": "🛡️ Admin Panel",
        "online_btn": "🟢 المستخدمين النشطين الآن", "refresh_btn": "🔄 Refresh",
        "online_txt": "🟢 عدد المستخدمين هو: {count}",
        "back": "🔙 Back", "m1": "👥 Method 1", "m2": "🎡 Method 2", "m3": "🔗 Method 3", "m4": "📢 Method 4",
        "m1_txt": "Method 1: Share your referral link (+10 pts/user, tap to copy)\n<code>{link}</code>",
        "m2_txt": "Spin every 24h for 5–15 points.", "spin": "🎡 Spin Wheel",
        "spin_wait": "⏳ Available in: {rem}", "spin_win": "🎉 You won {pts} points!",
        "m3_txt": "Pick one of the 4 buttons to get the page link (+10 pts).",
        "m3_slot_txt": "Enter your ID: <code>{uid}</code> on the page, copy the one-time code and send it here (+10 pts).",
        "enter_site": "🌐 الدخول للموقع", "slot_disabled": "⛔ Slot disabled.",
        "slot_used": "🔒 Slot locked. Left: {rem}",
        "code_ok": "✅ Code accepted! +10 pts, slot locked 24h.", "code_bad": "❌ Invalid code.",
        "m4_txt": "Join channels (+20 pts each):", "sub_claim": "🎁 Claim (+20/ch)",
        "rep_txt": "Contact developers:",
        "shop_txt": "Welcome to the Shadow Glory Pro activation code store, choose an offer:",
        "no_pts": "❌ Not enough points, try another button.",
        "no_stock": "⚠️ No codes available for this offer right now.",
        "ask_dev": "Offer: {offer}\nEnter your Device ID from Shadow app (e.g. AXEB47K9):",
        "confirm_ask": "Offer \"{offer}\"\n📱 Device: <code>{dev}</code>\nConfirm?",
        "confirm": "✅ Confirm", "cancel": "❌ Cancel", "cancelled": "Cancelled.",
        "order_sent": "✅ Purchase completed!\nYour code: <code>{code}</code>\nLocked to <code>{dev}</code>.",
        "banned": "🚫 Account Banned\nReason: Unusual activity detected\nType: {btype}\nRemaining: {rem}\nID: <code>{uid}</code>",
        "unban_req_btn": "📩 Contact Developer for Unban",
        "unban_req_txt": "If you think this ban is a mistake, tap below:",
        "perm": "Permanent", "temp": "Temporary", "no_perm": "❌ Not authorized.", "lang_done": "✅ Language changed.",
        "prof": "👤 Profile\n🆔 ID: <code>{uid}</code>\n💎 Points: {pts}\n📅 Today: {d}\n📆 Week: {w}\n🗓️ Month: {m}\n👥 Referrals: {ref}\n🔗 @{user}",
    },
    "es": {
        "sub_msg": "⚠️ Únete a los canales y pulsa Verificar.",
        "check_btn": "✅ Verificar aquí", "not_sub": "❌ Falta suscribirte.",
        "home": "👋 ¡Bienvenido🌸! Elige abajo 👇\nVersión: {ver}⚡\nUsuarios: {users}",
        "lang_btn": "🌐 Cambiar idioma", "prof_btn": "👤 Perfil", "pts_btn": "💎 Ganar puntos",
        "rep_btn": "🛠️ Reportar", "shop_btn": "🛒 Tienda", "adm_btn": "🛡️ Panel Admin",
        "online_btn": "🟢 المستخدمين النشطين الآن", "refresh_btn": "🔄 Actualizar",
        "online_txt": "🟢 عدد المستخدمين هو: {count}",
        "back": "🔙 Atrás", "m1": "👥 Método 1", "m2": "🎡 Método 2", "m3": "🔗 Método 3", "m4": "📢 Método 4",
        "m1_txt": "Método 1: Comparte tu enlace (+10 pts, toca para copiar)\n<code>{link}</code>",
        "m2_txt": "Gira cada 24h (5 a 15 pts).", "spin": "🎡 Girar",
        "spin_wait": "⏳ Disponible en: {rem}", "spin_win": "🎉 ¡Ganaste {pts} pts!",
        "m3_txt": "Elige uno de los 4 botones para obtener el enlace (+10 pts).",
        "m3_slot_txt": "Ingresa tu ID: <code>{uid}</code> en la web, copia el código único y envíalo aquí (+10 pts).",
        "enter_site": "🌐 الدخول للموقع", "slot_disabled": "⛔ Botón desactivado.",
        "slot_used": "🔒 Bloqueado. Resta: {rem}",
        "code_ok": "✅ ¡Código válido! +10 pts, bloqueado 24h.", "code_bad": "❌ Código inválido.",
        "m4_txt": "Únete a los canales (+20 pts c/u):", "sub_claim": "🎁 Reclamar (+20/canal)",
        "rep_txt": "Contacta a los desarrolladores:",
        "shop_txt": "Bienvenido a la tienda de códigos Shadow Glory Pro, elige una oferta:",
        "no_pts": "❌ Puntos insuficientes, prueba otro botón.",
        "no_stock": "⚠️ No hay códigos disponibles para esta oferta.",
        "ask_dev": "Oferta: {offer}\nIngresa el ID de tu dispositivo (ej: AXEB47K9):",
        "confirm_ask": "Oferta \"{offer}\"\n📱 Dispositivo: <code>{dev}</code>\n¿Confirmar?",
        "confirm": "✅ Confirmar", "cancel": "❌ Cancelar", "cancelled": "Cancelado.",
        "order_sent": "✅ ¡Compra completada!\nTu código: <code>{code}</code>\nVinculado a <code>{dev}</code>.",
        "banned": "🚫 Cuenta baneada\nMotivo: Actividad inusual\nTipo: {btype}\nRestante: {rem}\nID: <code>{uid}</code>",
        "unban_req_btn": "📩 Contactar al desarrollador",
        "unban_req_txt": "Si crees que es un error, pulsa abajo:",
        "perm": "Permanente", "temp": "Temporal", "no_perm": "❌ Sin permiso.", "lang_done": "✅ Idioma actualizado.",
        "prof": "👤 Perfil\n🆔 ID: <code>{uid}</code>\n💎 Points: {pts}\n📅 Hoy: {d}\n📆 Semana: {w}\n🗓️ Mes: {m}\n👥 Referidos: {ref}\n🔗 @{user}",
    },
}

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")
STATE = {}

def use_pg():
    return bool(DATABASE_URL and psycopg2 is not None)

def norm_user(u):
    return (u or "").strip().lstrip("@").lower()

def _clean_dsn(dsn):
    if "channel_binding=" not in dsn:
        return dsn
    parts = urllib.parse.urlsplit(dsn)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if k != "channel_binding"]
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(q), parts.fragment))

class _PgConn:
    def __init__(self, dsn):
        self._conn = psycopg2.connect(_clean_dsn(dsn), sslmode="require")
    def _conv(self, sql):
        q = sql.replace("?", "%s")
        q = q.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
        q = q.replace("MAX(0,", "GREATEST(0,")
        return q
    def execute(self, sql, params=()):
        cur = self._conn.cursor(cursor_factory=RealDictCursor)
        raw = sql.strip()
        q = self._conv(raw)
        if raw.upper().startswith("INSERT OR IGNORE INTO"):
            q = q.replace("INSERT OR IGNORE INTO", "INSERT INTO", 1).rstrip(";") + " ON CONFLICT DO NOTHING"
        elif raw.upper().startswith("INSERT OR REPLACE INTO codes"):
            q = (
                "INSERT INTO codes(code, uid, slot, used, created_ts) VALUES (%s,%s,%s,%s,%s) "
                "ON CONFLICT (code) DO UPDATE SET uid=EXCLUDED.uid, slot=EXCLUDED.slot, used=EXCLUDED.used, created_ts=EXCLUDED.created_ts"
            )
        elif raw.upper().startswith("INSERT OR REPLACE INTO slot_locks"):
            q = (
                "INSERT INTO slot_locks(uid, slot, until_ts) VALUES (%s,%s,%s) "
                "ON CONFLICT (uid, slot) DO UPDATE SET until_ts=EXCLUDED.until_ts"
            )
        cur.execute(q, params)
        self._conn.commit()
        return cur
    def executescript(self, script):
        for stmt in script.split(";"):
            s = stmt.strip()
            if s:
                self.execute(s)
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc, tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()
        self._conn.close()

def db():
    if use_pg():
        return _PgConn(DATABASE_URL)
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def _pg_has_user_id_col(c):
    r = c.execute(
        "SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='users' AND column_name='user_id'"
    ).fetchone()
    return r is not None

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users (uid BIGINT PRIMARY KEY, username TEXT, lang TEXT DEFAULT 'ar', points INTEGER DEFAULT 0, ref_by BIGINT, refs INTEGER DEFAULT 0, last_spin BIGINT DEFAULT 0, ban_until BIGINT DEFAULT 0, ban_perm INTEGER DEFAULT 0, ban_count INTEGER DEFAULT 0, joined_at BIGINT, last_seen BIGINT DEFAULT 0);
        CREATE TABLE IF NOT EXISTS pt_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, uid BIGINT, delta INTEGER, ts BIGINT);
        CREATE TABLE IF NOT EXISTS m4_channels (id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT UNIQUE, chat_ref TEXT);
        CREATE TABLE IF NOT EXISTS m4_claims (uid BIGINT, ch_id INTEGER, PRIMARY KEY(uid, ch_id));
        CREATE TABLE IF NOT EXISTS slot_locks (uid BIGINT, slot INTEGER, until_ts BIGINT, PRIMARY KEY(uid, slot));
        CREATE TABLE IF NOT EXISTS m3_slots (slot INTEGER PRIMARY KEY, custom_url TEXT DEFAULT '', enabled INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS codes (code TEXT PRIMARY KEY, uid BIGINT, slot INTEGER, used INTEGER DEFAULT 0, created_ts BIGINT);
        CREATE TABLE IF NOT EXISTS admins (username TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, uid BIGINT, offer TEXT, cost INTEGER, squad_id TEXT, server TEXT, status TEXT DEFAULT 'pending');
        CREATE TABLE IF NOT EXISTS sale_codes (id INTEGER PRIMARY KEY AUTOINCREMENT, offer_idx INTEGER, code TEXT, used INTEGER DEFAULT 0, used_by BIGINT, used_device TEXT DEFAULT '', created_at BIGINT);
        """)
        if use_pg():
            for col_sql in [
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS uid BIGINT",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS username TEXT",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS lang TEXT DEFAULT 'ar'",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS points INTEGER DEFAULT 0",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS ref_by BIGINT",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS refs INTEGER DEFAULT 0",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS last_spin BIGINT DEFAULT 0",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS ban_until BIGINT DEFAULT 0",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS ban_perm INTEGER DEFAULT 0",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS ban_count INTEGER DEFAULT 0",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS joined_at BIGINT",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS last_seen BIGINT DEFAULT 0",
                "ALTER TABLE m3_slots ADD COLUMN IF NOT EXISTS custom_url TEXT DEFAULT ''",
                "ALTER TABLE m3_slots ADD COLUMN IF NOT EXISTS enabled INTEGER DEFAULT 1",
                "ALTER TABLE codes ADD COLUMN IF NOT EXISTS uid BIGINT",
                "ALTER TABLE codes ADD COLUMN IF NOT EXISTS slot INTEGER",
                "ALTER TABLE codes ADD COLUMN IF NOT EXISTS used INTEGER DEFAULT 0",
                "ALTER TABLE codes ADD COLUMN IF NOT EXISTS created_ts BIGINT",
                "ALTER TABLE slot_locks ADD COLUMN IF NOT EXISTS until_ts BIGINT",
            ]:
                c.execute(col_sql)
            if _pg_has_user_id_col(c):
                c.execute("UPDATE users SET user_id = uid WHERE user_id IS NULL AND uid IS NOT NULL")
        c.execute("INSERT OR IGNORE INTO admins(username) VALUES (?)", (ADMIN_MAIN,))
        for s in range(1, 5):
            c.execute("INSERT OR IGNORE INTO m3_slots(slot, custom_url, enabled) VALUES (?, '', 1)", (s,))
        for _, url, ref in DEFAULT_CHANNELS:
            c.execute("INSERT OR IGNORE INTO m4_channels(url, chat_ref) VALUES (?,?)", (url, ref))
        if not use_pg():
            cols = [r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()]
            if "last_seen" not in cols:
                c.execute("ALTER TABLE users ADD COLUMN last_seen INTEGER DEFAULT 0")
def _add_points_with_conn(c, uid, delta):
    now = int(time.time())
    c.execute("UPDATE users SET points = MAX(0, points + ?) WHERE uid=?", (delta, uid))
    c.execute("INSERT INTO pt_logs(uid, delta, ts) VALUES (?,?,?)", (uid, delta, now))

def ensure_user(obj, ref_by=None):
    user = obj.from_user
    uid = user.id
    uname = norm_user(user.username)
    now = int(time.time())
    with db() as c:
        row = c.execute("SELECT * FROM users WHERE uid=?", (uid,)).fetchone()
        has_user_id = use_pg() and _pg_has_user_id_col(c)
        if not row and has_user_id:
            row = c.execute("SELECT * FROM users WHERE user_id=?", (uid,)).fetchone()
            if row:
                c.execute("UPDATE users SET uid=? WHERE user_id=?", (uid, uid))
        if not row:
            if has_user_id:
                c.execute(
                    "INSERT INTO users(user_id, uid, username, ref_by, joined_at, last_seen) VALUES (?,?,?,?,?,?)",
                    (uid, uid, uname, ref_by, now, now),
                )
            else:
                c.execute(
                    "INSERT INTO users(uid, username, ref_by, joined_at, last_seen) VALUES (?,?,?,?,?)",
                    (uid, uname, ref_by, now, now),
                )
            if ref_by and ref_by != uid:
                r = c.execute("SELECT uid FROM users WHERE uid=?", (ref_by,)).fetchone()
                if r:
                    c.execute("UPDATE users SET refs=refs+1 WHERE uid=?", (ref_by,))
                    _add_points_with_conn(c, ref_by, 10)
        else:
            if uname:
                c.execute("UPDATE users SET username=?, last_seen=? WHERE uid=?", (uname, now, uid))
            else:
                c.execute("UPDATE users SET last_seen=? WHERE uid=?", (now, uid))

def get_lang(uid):
    with db() as c:
        r = c.execute("SELECT lang FROM users WHERE uid=?", (uid,)).fetchone()
        return r["lang"] if r and r["lang"] in TEXT else "ar"

def T(uid): return TEXT[get_lang(uid)]

def add_points(uid, delta):
    with db() as c:
        _add_points_with_conn(c, uid, delta)

def fmt_rem(sec):
    if sec <= 0: return "0s"
    d, r = divmod(sec, 86400); h, r = divmod(r, 3600); m, s = divmod(r, 60)
    return f"{d}d {h}h {m}m" if d else f"{h}h {m}m {s}s"

def check_ban(uid):
    now = int(time.time())
    with db() as c:
        r = c.execute("SELECT ban_perm, ban_until FROM users WHERE uid=?", (uid,)).fetchone()
        if not r: return None
        if r["ban_perm"]: return (TEXT[get_lang(uid)]["perm"], "∞")
        if r["ban_until"] > now: return (TEXT[get_lang(uid)]["temp"], fmt_rem(r["ban_until"] - now))
        return None

def is_admin_user(user):
    u = norm_user(user.username)
    if not u: return False
    with db() as c:
        return c.execute("SELECT 1 FROM admins WHERE LOWER(username)=?", (u,)).fetchone() is not None

def is_approver(user):
    return norm_user(user.username) in APPROVERS

def check_force_sub(uid):
    for _, _, ref in DEFAULT_CHANNELS:
        try:
            st = bot.get_chat_member(ref, uid).status
            if st in ("left", "kicked"): return False
        except Exception:
            return False
    return True

def sub_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=1)
    for name, url, _ in DEFAULT_CHANNELS:
        kb.add(types.InlineKeyboardButton(f"📢 {name}", url=url))
    kb.add(types.InlineKeyboardButton(TEXT["ar"]["check_btn"], callback_data="verify_sub"))
    return kb

def home_keyboard(uid):
    t = T(uid)
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton(t["lang_btn"], callback_data="cycle_lang"),
           types.InlineKeyboardButton(t["prof_btn"], callback_data="profile"))
    kb.add(types.InlineKeyboardButton(t["pts_btn"], callback_data="earn_menu"),
           types.InlineKeyboardButton(t["rep_btn"], callback_data="report"))
    kb.add(types.InlineKeyboardButton(t["shop_btn"], callback_data="shop"),
           types.InlineKeyboardButton(t["online_btn"], callback_data="online_now"))
    kb.add(types.InlineKeyboardButton(t["adm_btn"], callback_data="admin_menu"))
    return kb

def send_home(chat_id, uid, msg_id=None):
    t = T(uid)
    with db() as c:
        row = c.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()
        cnt = row["cnt"] if isinstance(row, dict) else row[0]
    txt = t["home"].format(ver=BOT_VERSION, users=cnt)
    kb = home_keyboard(uid)
    if msg_id:
        try: bot.edit_message_text(txt, chat_id, msg_id, reply_markup=kb); return
        except Exception: pass
    bot.send_message(chat_id, txt, reply_markup=kb)

def send_ban_screen(uid, chat_id):
    b = check_ban(uid)
    if not b: return False
    t = T(uid)
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(t["unban_req_btn"], callback_data="unban_appeal"))
    bot.send_message(chat_id, t["banned"].format(btype=b[0], rem=b[1], uid=uid), reply_markup=kb)
    return True

def guard(uid, chat_id):
    if send_ban_screen(uid, chat_id):
        return True
    if not check_force_sub(uid):
        bot.send_message(chat_id, T(uid)["sub_msg"], reply_markup=sub_keyboard())
        return True
    return True if False else False

def _scalar(row):
    if row is None: return 0
    if isinstance(row, dict): return next(iter(row.values()), 0)
    return row[0]

def profile_text(uid):
    t = T(uid)
    now = int(time.time())
    with db() as c:
        u = c.execute("SELECT * FROM users WHERE uid=?", (uid,)).fetchone()
        if not u: return f"❌ المستخدم {uid} غير موجود."
        d = _scalar(c.execute("SELECT COALESCE(SUM(delta),0) AS s FROM pt_logs WHERE uid=? AND ts>=?", (uid, now - 86400)).fetchone())
        w = _scalar(c.execute("SELECT COALESCE(SUM(delta),0) AS s FROM pt_logs WHERE uid=? AND ts>=?", (uid, now - 7*86400)).fetchone())
        m = _scalar(c.execute("SELECT COALESCE(SUM(delta),0) AS s FROM pt_logs WHERE uid=? AND ts>=?", (uid, now - 30*86400)).fetchone())
    return t["prof"].format(uid=uid, pts=u["points"], d=d, w=w, m=m, ref=u["refs"], user=u["username"] or "-")

def online_text(uid):
    now = int(time.time())
    with db() as c:
        rows = c.execute("SELECT uid, username FROM users WHERE last_seen>=?", (now - 10,)).fetchall()
    lines = [T(uid)["online_txt"].format(count=len(rows))]
    for r in rows[:20]:
        lines.append(f"🆔 <code>{r['uid']}</code> | @{r['username'] or '-'}")
    return "\n".join(lines)

def earn_keyboard(uid):
    t = T(uid)
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton(t["m1"], callback_data="m1"), types.InlineKeyboardButton(t["m2"], callback_data="m2"))
    kb.add(types.InlineKeyboardButton(t["m3"], callback_data="m3"), types.InlineKeyboardButton(t["m4"], callback_data="m4"))
    kb.add(types.InlineKeyboardButton(t["back"], callback_data="home"))
    return kb

def m3_keyboard(uid):
    t = T(uid)
    kb = types.InlineKeyboardMarkup(row_width=2)
    for i in range(1, 5):
        kb.add(types.InlineKeyboardButton(f"🔘 الزر {i}", callback_data=f"m3_slot:{i}"))
    kb.add(types.InlineKeyboardButton(t["back"], callback_data="earn_menu"))
    return kb

def build_verify_url(uid, slot, code):
    try:
        with db() as c:
            row = c.execute("SELECT custom_url FROM m3_slots WHERE slot=?", (slot,)).fetchone()
        if row and (row["custom_url"] or "").strip():
            return row["custom_url"].strip()
    except Exception:
        pass
    base = (os.environ.get("PUBLIC_URL") or os.environ.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
    q = urllib.parse.urlencode({"uid": uid, "slot": slot, "code": code})
    if base:
        return f"{base}/verify?{q}"
    uname = BOT_USERNAME
    if not uname:
        try: uname = bot.get_me().username or ""
        except Exception: uname = ""
    return f"https://t.me/{uname}?start=v_{code}" if uname else f"https://fury-bot-2-lll2.onrender.com/verify?{q}"

def generate_code_for_user(uid, slot):
    code = hashlib.sha256(f"{uid}:{slot}:{time.time()}:{random.random()}".encode()).hexdigest()[:10].upper()
    with db() as c:
        c.execute("INSERT OR REPLACE INTO codes(code, uid, slot, used, created_ts) VALUES (?,?,?,?,?)", (code, uid, slot, 0, int(time.time())))
    return code

def add_sale_codes(offer_idx, raw_text):
    parts = [p.strip() for p in (raw_text or "").split("/") if p.strip()]
    now = int(time.time())
    saved = 0
    with db() as c:
        for code in parts:
            c.execute(
                "INSERT INTO sale_codes(offer_idx, code, used, used_by, used_device, created_at) VALUES (?,?,0,NULL,'',?)",
                (offer_idx, code, now),
            )
            saved += 1
    return saved

def claim_sale_code(offer_idx, uid, device_id):
    dev = (device_id or "").strip().upper()
    with db() as c:
        row = c.execute(
            "SELECT id, code FROM sale_codes WHERE offer_idx=? AND used=0 ORDER BY id ASC LIMIT 1",
            (offer_idx,),
        ).fetchone()
        if not row:
            return None
        c.execute(
            "UPDATE sale_codes SET used=1, used_by=?, used_device=? WHERE id=?",
            (uid, dev, row["id"]),
        )
        return row["code"]

def list_sale_codes(offer_idx):
    with db() as c:
        return c.execute(
            "SELECT id, code, used, used_device FROM sale_codes WHERE offer_idx=? ORDER BY id ASC",
            (offer_idx,),
        ).fetchall()

def explode_sale_codes(offer_idx):
    with db() as c:
        c.execute("DELETE FROM sale_codes WHERE offer_idx=?", (offer_idx,))
@bot.message_handler(commands=["start"])
def cmd_start(m):
    parts = m.text.split()
    ref_by = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
    ensure_user(m, ref_by)
    uid = m.from_user.id
    if send_ban_screen(uid, m.chat.id): return
    if not check_force_sub(uid):
        bot.send_message(m.chat.id, T(uid)["sub_msg"], reply_markup=sub_keyboard()); return
    send_home(m.chat.id, uid)

def shop_keyboard(uid):
    kb = types.InlineKeyboardMarkup(row_width=1)
    for idx, (label, cost, _) in enumerate(SHOP_OFFERS):
        kb.add(types.InlineKeyboardButton(f"🔑 {label}", callback_data=f"buy_idx:{idx}"))
    kb.add(types.InlineKeyboardButton(T(uid)["back"], callback_data="home"))
    return kb

def offers_pick_keyboard(prefix, back_cb="admin_menu"):
    kb = types.InlineKeyboardMarkup(row_width=1)
    for idx, (label, _, _) in enumerate(SHOP_OFFERS):
        kb.add(types.InlineKeyboardButton(f"🔑 {label}", callback_data=f"{prefix}:{idx}"))
    kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data=back_cb))
    return kb

@bot.callback_query_handler(func=lambda c: True)
def on_cb(c):
    uid = c.from_user.id
    ensure_user(c)
    data = c.data
    if data == "verify_sub":
        if check_force_sub(uid): send_home(c.message.chat.id, uid, c.message.message_id)
        else: bot.answer_callback_query(c.id, T(uid)["not_sub"], show_alert=True)
        return
    if data == "unban_appeal":
        t = T(uid)
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton(f"@{ADMIN_MAIN}", url=f"https://t.me/{ADMIN_MAIN}"))
        bot.send_message(c.message.chat.id, t["unban_req_txt"], reply_markup=kb)
        bot.answer_callback_query(c.id)
        return
    if data.startswith("ord_"):
        handle_order_cb(c); return
    if data == "admin_menu" or data.startswith("adm_") or data.startswith("ban_") or data.startswith("slot_cfg:") or data.startswith("sc_"):
        handle_admin_cb(c); return
    if guard(uid, c.message.chat.id): return
    t = T(uid)

    if data == "home": send_home(c.message.chat.id, uid, c.message.message_id)
    elif data == "online_now":
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton(t["refresh_btn"], callback_data="online_now"),
               types.InlineKeyboardButton(t["back"], callback_data="home"))
        try: bot.edit_message_text(online_text(uid), c.message.chat.id, c.message.message_id, reply_markup=kb)
        except Exception: pass
        bot.answer_callback_query(c.id)
    elif data == "cycle_lang":
        cur = get_lang(uid)
        nxt = LANGS[(LANGS.index(cur) + 1) % len(LANGS)]
        with db() as db_c: db_c.execute("UPDATE users SET lang=? WHERE uid=?", (nxt, uid))
        bot.answer_callback_query(c.id, TEXT[nxt]["lang_done"])
        send_home(c.message.chat.id, uid, c.message.message_id)
    elif data == "profile":
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton(t["back"], callback_data="home"))
        bot.edit_message_text(profile_text(uid), c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif data == "earn_menu":
        bot.edit_message_text(t["pts_btn"], c.message.chat.id, c.message.message_id, reply_markup=earn_keyboard(uid))
    elif data == "m1":
        me = BOT_USERNAME or bot.get_me().username
        link = f"https://t.me/{me}?start={uid}"
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton(t["back"], callback_data="earn_menu"))
        bot.edit_message_text(t["m1_txt"].format(link=link), c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif data == "m2":
        kb = types.InlineKeyboardMarkup(row_width=1)
        kb.add(types.InlineKeyboardButton(t["spin"], callback_data="spin_now"), types.InlineKeyboardButton(t["back"], callback_data="earn_menu"))
        bot.edit_message_text(t["m2_txt"], c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif data == "spin_now":
        now = int(time.time())
        with db() as db_c:
            last = db_c.execute("SELECT last_spin FROM users WHERE uid=?", (uid,)).fetchone()["last_spin"]
            if now - last < 86400:
                bot.answer_callback_query(c.id, t["spin_wait"].format(rem=fmt_rem(86400 - (now - last))), show_alert=True); return
            pts = random.randint(5, 15)
            db_c.execute("UPDATE users SET last_spin=? WHERE uid=?", (now, uid))
        add_points(uid, pts)
        bot.answer_callback_query(c.id, t["spin_win"].format(pts=pts), show_alert=True)
    elif data == "m3":
        bot.edit_message_text(t["m3_txt"], c.message.chat.id, c.message.message_id, reply_markup=m3_keyboard(uid))
    elif data.startswith("m3_slot:"):
        slot = int(data.split(":")[1])
        enabled, locked_rem = 1, 0
        try:
            with db() as db_c:
                cfg = db_c.execute("SELECT enabled FROM m3_slots WHERE slot=?", (slot,)).fetchone()
                if cfg is not None: enabled = cfg["enabled"]
                now = int(time.time())
                r = db_c.execute("SELECT until_ts FROM slot_locks WHERE uid=? AND slot=?", (uid, slot)).fetchone()
                if r and r["until_ts"] > now: locked_rem = r["until_ts"] - now
        except Exception as e_read:
            print("M3_READ_ERR:", repr(e_read))
        if not enabled:
            bot.answer_callback_query(c.id, t["slot_disabled"], show_alert=True); return
        if locked_rem > 0:
            bot.answer_callback_query(c.id, t["slot_used"].format(rem=fmt_rem(locked_rem)), show_alert=True); return
        code = generate_code_for_user(uid, slot)
        url = build_verify_url(uid, slot, code)
        kb = types.InlineKeyboardMarkup(row_width=1)
        kb.add(types.InlineKeyboardButton(t["enter_site"], url=url), types.InlineKeyboardButton(t["back"], callback_data="m3"))
        STATE[uid] = ("m3_code", slot)
        bot.edit_message_text(t["m3_slot_txt"].format(uid=uid), c.message.chat.id, c.message.message_id, reply_markup=kb)
        bot.answer_callback_query(c.id)
    elif data == "m4":
        with db() as db_c: chs = db_c.execute("SELECT * FROM m4_channels").fetchall()
        lines = [t["m4_txt"]] + [f"• {r['url']}" for r in chs]
        kb = types.InlineKeyboardMarkup(row_width=1)
        kb.add(types.InlineKeyboardButton(t["sub_claim"], callback_data="m4_claim"), types.InlineKeyboardButton(t["back"], callback_data="earn_menu"))
        bot.edit_message_text("\n".join(lines), c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif data == "m4_claim":
        added = 0
        with db() as db_c:
            for r in db_c.execute("SELECT * FROM m4_channels").fetchall():
                if db_c.execute("SELECT 1 FROM m4_claims WHERE uid=? AND ch_id=?", (uid, r["id"])).fetchone(): continue
                try:
                    if bot.get_chat_member(r["chat_ref"], uid).status in ("member", "administrator", "creator"):
                        db_c.execute("INSERT INTO m4_claims(uid, ch_id) VALUES (?,?)", (uid, r["id"]))
                        added += 20
                except Exception: pass
        if added: add_points(uid, added)
        bot.answer_callback_query(c.id, f"+{added}" if added else t["not_sub"], show_alert=True)
    elif data == "report":
        kb = types.InlineKeyboardMarkup(row_width=1)
        kb.add(types.InlineKeyboardButton("@raouf100K", url="https://t.me/raouf100K"),
               types.InlineKeyboardButton("@shad6w66", url="https://t.me/shad6w66"),
               types.InlineKeyboardButton(t["back"], callback_data="home"))
        bot.edit_message_text(t["rep_txt"], c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif data == "shop":
        bot.edit_message_text(t["shop_txt"], c.message.chat.id, c.message.message_id, reply_markup=shop_keyboard(uid))
    elif data.startswith("buy_idx:"):
        idx = int(data.split(":")[1])
        label, cost, _ = SHOP_OFFERS[idx]
        with db() as db_c:
            pts = db_c.execute("SELECT points FROM users WHERE uid=?", (uid,)).fetchone()["points"]
        if pts < cost:
            bot.answer_callback_query(c.id, t["no_pts"], show_alert=True); return
        STATE[uid] = ("shop_dev", idx, label, cost)
        bot.send_message(c.message.chat.id, t["ask_dev"].format(offer=label))
        bot.answer_callback_query(c.id)
    elif data == "shop_cancel":
        STATE.pop(uid, None)
        bot.send_message(c.message.chat.id, t["cancelled"])
        send_home(c.message.chat.id, uid)
    elif data == "shop_confirm":
        st = STATE.pop(uid, None)
        if not st or st[0] != "shop_ready": return
        _, idx, offer, cost, dev = st
        with db() as db_c:
            cur = db_c.execute("SELECT points FROM users WHERE uid=?", (uid,)).fetchone()["points"]
            if cur < cost:
                bot.send_message(c.message.chat.id, t["no_pts"]); return
        code = claim_sale_code(idx, uid, dev)
        if not code:
            bot.send_message(c.message.chat.id, t["no_stock"])
            send_home(c.message.chat.id, uid)
            return
        add_points(uid, -cost)
        with db() as db_c:
            if use_pg():
                oid = db_c.execute(
                    "INSERT INTO orders(uid,offer,cost,squad_id,server,status) VALUES (?,?,?,?,?,'done') RETURNING id",
                    (uid, offer, cost, dev, "STOCK_CODE"),
                ).fetchone()["id"]
            else:
                oid = db_c.execute(
                    "INSERT INTO orders(uid,offer,cost,squad_id,server,status) VALUES (?,?,?,?,?,'done')",
                    (uid, offer, cost, dev, "STOCK_CODE"),
                ).lastrowid
            ok_count = _scalar(db_c.execute("SELECT COUNT(*) FROM orders WHERE uid=? AND status='done'", (uid,)).fetchone())
        bot.send_message(c.message.chat.id, t["order_sent"].format(code=code, dev=dev))
        try:
            bot.send_message(
                LOG_CHANNEL,
                f"🧾 طلب #{oid}\n"
                f"✅ عملية بيع ناجحة لعرض: {offer}\n"
                f"👤 من المستخدم: <code>{uid}</code>\n"
                f"📱 رقم الجهاز: <code>{dev}</code>\n"
                f"🔑 الكود المسلّم (وتالف الآن): <code>{code}</code>\n"
                f"🔢 عدد مرات الشراء الناجحة: {ok_count}",
            )
        except Exception:
            pass
        send_home(c.message.chat.id, uid)
def handle_order_cb(c):
    if not is_approver(c.from_user):
        bot.answer_callback_query(c.id, "❌ فقط @raouf100K و @shad6w66 يمكنهما التأكيد أو الإلغاء.", show_alert=True); return
    act, oid_s = c.data.split(":"); oid = int(oid_s)
    with db() as db_c:
        o = db_c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not o or o["status"] != "pending": return
        if act == "ord_ok":
            db_c.execute("UPDATE orders SET status='done' WHERE id=?", (oid,))
            bot.send_message(o["uid"], "🎉 تمت عملية الشراء بنجاح وتم إرسال الكود، تحقق منها ❤️")
            bot.edit_message_text(c.message.text + "\n\n✅ تم التأكيد", c.message.chat.id, c.message.message_id)
        else:
            db_c.execute("UPDATE orders SET status='cancelled' WHERE id=?", (oid,))
            add_points(o["uid"], o["cost"])
            bot.send_message(o["uid"], "❌ فشل عملية الشراء ولكن لا تقلق، النقاط مازالت في حسابك ويمكنك المحاولة مرة أخرى.")
            bot.edit_message_text(c.message.text + "\n\n❌ تم الإلغاء وإرجاع النقاط", c.message.chat.id, c.message.message_id)

def admin_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton("📢 تعديل قنوات", callback_data="adm_ch"), types.InlineKeyboardButton("➕ إضافة مساعد", callback_data="adm_add_mod"))
    kb.add(types.InlineKeyboardButton("➖ طرد مساعد", callback_data="adm_del_mod"), types.InlineKeyboardButton("➕ نقاط عبر ID", callback_data="adm_add_pts"))
    kb.add(types.InlineKeyboardButton("➖ خصم نقاط", callback_data="adm_sub_pts"), types.InlineKeyboardButton("📝 إضافة منشور", callback_data="adm_post"))
    kb.add(types.InlineKeyboardButton("🎁 نقاط للجميع", callback_data="adm_mass"), types.InlineKeyboardButton("🔨 حظر/فك حظر ID", callback_data="adm_ban_menu"))
    kb.add(types.InlineKeyboardButton("👥 المحظورون والمشرفون", callback_data="adm_lists"), types.InlineKeyboardButton("🔗 تعطيل/تعديل الروابط", callback_data="adm_slots"))
    kb.add(types.InlineKeyboardButton("➕ إضافة أكواد للبيع", callback_data="sc_add_menu"), types.InlineKeyboardButton("👁️ رؤية الأكواد", callback_data="sc_view_menu"))
    kb.add(types.InlineKeyboardButton("🔎 البحث عن مستخدم عبر ترتيب الانضمام", callback_data="adm_by_rank"))
    kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="home"))
    return kb

def side_by_side_lists():
    now = int(time.time())
    with db() as c:
        banned = c.execute("SELECT uid, username FROM users WHERE ban_perm=1 OR ban_until>?", (now,)).fetchall()
        mods = c.execute("SELECT username FROM admins ORDER BY username ASC").fetchall()
    left = [f"{r['uid']} @{r['username'] or '-'}" for r in banned] or ["(لا يوجد)"]
    right = [f"@{r['username']}" for r in mods] or ["(لا يوجد)"]
    rows = max(len(left), len(right))
    out = ["المحظورون            | المشرفون", "----------------------+-----------------"]
    for i in range(rows):
        l = (left[i] if i < len(left) else "")[:22].ljust(22)
        r = (right[i] if i < len(right) else "")[:17]
        out.append(f"{l}| {r}")
    return "<pre>" + "\n".join(out) + "</pre>"

def render_codes_view(idx):
    label = SHOP_OFFERS[idx][0]
    rows = list_sale_codes(idx)
    if not rows:
        txt = f"📦 أكواد العرض: {label}\n\nلا توجد أكواد في هذا الزر حالياً."
    else:
        lines = [f"📦 أكواد العرض: {label} (المجموع: {len(rows)})\n"]
        for r in rows:
            st = "❌ تالف" if r["used"] else "✅ متاح"
            lines.append(f"• <code>{r['code']}</code> — {st}")
        txt = "\n".join(lines)
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton("💥 تفجير الأكواد", callback_data=f"sc_explode_ask:{idx}"))
    kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="sc_view_menu"))
    return txt, kb

def handle_admin_cb(c):
    uid = c.from_user.id
    if not is_admin_user(c.from_user):
        bot.answer_callback_query(c.id, T(uid)["no_perm"], show_alert=True); return
    d = c.data
    if d == "admin_menu":
        bot.answer_callback_query(c.id)
        bot.edit_message_text("🛡️ لوحة الأدمن", c.message.chat.id, c.message.message_id, reply_markup=admin_keyboard())
    elif d == "sc_add_menu":
        bot.answer_callback_query(c.id)
        bot.edit_message_text("اختر الزر المناسب لإضافة أكواد:", c.message.chat.id, c.message.message_id, reply_markup=offers_pick_keyboard("sc_add_pick"))
    elif d.startswith("sc_add_pick:"):
        idx = int(d.split(":")[1])
        STATE[uid] = ("sc_add_codes", idx)
        bot.answer_callback_query(c.id)
        bot.send_message(
            c.message.chat.id,
            f"أدخل قائمة الأكواد الجديدة للعرض: <b>{SHOP_OFFERS[idx][0]}</b>\n"
            "الصيغة المطلوبة: <code>((الأحرف المتغيرة))-CHADOW X FURY-COD</code>\n"
            "افصل بين كل كود والآخر بعلامة <code>/</code>",
        )
    elif d == "sc_view_menu":
        bot.answer_callback_query(c.id)
        bot.edit_message_text("اختر الزر:", c.message.chat.id, c.message.message_id, reply_markup=offers_pick_keyboard("sc_view_pick"))
    elif d.startswith("sc_view_pick:"):
        idx = int(d.split(":")[1])
        txt, kb = render_codes_view(idx)
        bot.answer_callback_query(c.id)
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif d.startswith("sc_explode_ask:"):
        idx = int(d.split(":")[1])
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton("✅ تأكيد", callback_data=f"sc_explode_yes:{idx}"),
               types.InlineKeyboardButton("❌ لا", callback_data=f"sc_view_pick:{idx}"))
        bot.answer_callback_query(c.id)
        bot.edit_message_text(f"⚠️ هل أنت متأكد من تفجير وحذف كل أكواد الزر:\n<b>{SHOP_OFFERS[idx][0]}</b>؟", c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif d.startswith("sc_explode_yes:"):
        idx = int(d.split(":")[1])
        explode_sale_codes(idx)
        bot.answer_callback_query(c.id, "💥 تم تفجير وحذف جميع الأكواد بنجاح.", show_alert=True)
        send_home(c.message.chat.id, uid, c.message.message_id)
    elif d == "adm_lists":
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 رجوع", callback_data="admin_menu"))
        bot.edit_message_text(side_by_side_lists(), c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif d == "adm_slots":
        kb = types.InlineKeyboardMarkup(row_width=2)
        for i in range(1, 5):
            kb.add(types.InlineKeyboardButton(f"🔘 الزر {i}", callback_data=f"slot_cfg:pick:{i}"))
        kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="admin_menu"))
        bot.edit_message_text("اختر الزر الذي تريد تعطيله أو تعديله:", c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif d.startswith("slot_cfg:pick:"):
        slot = int(d.split(":")[2])
        with db() as db_c: r = db_c.execute("SELECT custom_url, enabled FROM m3_slots WHERE slot=?", (slot,)).fetchone()
        cur_url = (r["custom_url"] or "").strip() or build_verify_url(uid, slot, "PREVIEW")
        st_lbl = "مفعل ✅" if r["enabled"] else "معطل ⛔"
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton("🔁 تعطيل/تفعيل", callback_data=f"slot_cfg:toggle:{slot}"),
               types.InlineKeyboardButton("✏️ تعديل الرابط", callback_data=f"slot_cfg:edit:{slot}"))
        kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="adm_slots"))
        bot.edit_message_text(f"الرابط الذي في هذا الزر هو: {cur_url}\nالحالة: {st_lbl}", c.message.chat.id, c.message.message_id, reply_markup=kb)
    elif d.startswith("slot_cfg:toggle:"):
        slot = int(d.split(":")[2])
        with db() as db_c:
            cur = db_c.execute("SELECT enabled FROM m3_slots WHERE slot=?", (slot,)).fetchone()["enabled"]
            db_c.execute("UPDATE m3_slots SET enabled=? WHERE slot=?", (0 if cur else 1, slot))
        bot.answer_callback_query(c.id, "✅ تم تحديث حالة الزر.")
        c.data = f"slot_cfg:pick:{slot}"; handle_admin_cb(c)
    elif d.startswith("slot_cfg:edit:"):
        slot = int(d.split(":")[2])
        with db() as db_c: cur_url = (db_c.execute("SELECT custom_url FROM m3_slots WHERE slot=?", (slot,)).fetchone()["custom_url"] or "").strip()
        STATE[uid] = ("adm_slot_url", slot)
        bot.send_message(c.message.chat.id, f"الرابط الحالي في الزر {slot}: {cur_url or 'افتراضي'}\nأو أرسل الرابط الجديد:")
    elif d == "adm_ch": STATE[uid] = ("adm_ch_url",); bot.send_message(c.message.chat.id, "أدخل رابط القناة:")
    elif d.startswith("adm_ch_add:"):
        url = d.split(":", 1)[1]; ref = "@" + url.rstrip("/").split("/")[-1]
        with db() as db_c:
            if db_c.execute("SELECT 1 FROM m4_channels WHERE url=?", (url,)).fetchone(): bot.send_message(c.message.chat.id, "موجودة بالفعل.")
            else: db_c.execute("INSERT INTO m4_channels(url, chat_ref) VALUES (?,?)", (url, ref)); bot.send_message(c.message.chat.id, "✅ تمت الإضافة في الطريقة 4.")
    elif d.startswith("adm_ch_del:"):
        url = d.split(":", 1)[1]
        with db() as db_c:
            cur = db_c.execute("DELETE FROM m4_channels WHERE url=?", (url,))
            bot.send_message(c.message.chat.id, "✅ تم إزالتها." if cur.rowcount else "لا توجد في الزر.")
    elif d == "adm_add_mod": STATE[uid] = ("adm_mod", "add"); bot.send_message(c.message.chat.id, "أدخل اسم المستخدم المساعد الجديد لتمكينه من الدخول للوحة المطورين وجميع صلاحياتها:")
    elif d == "adm_del_mod": STATE[uid] = ("adm_mod", "del"); bot.send_message(c.message.chat.id, "أدخل يوزر المساعد للطرد:")
    elif d == "adm_add_pts": STATE[uid] = ("adm_pts_id", 1); bot.send_message(c.message.chat.id, "أدخل ID المستخدم:")
    elif d == "adm_sub_pts": STATE[uid] = ("adm_pts_id", -1); bot.send_message(c.message.chat.id, "أدخل ID المستخدم:")
    elif d == "adm_by_rank": STATE[uid] = ("adm_rank_wait",); bot.send_message(c.message.chat.id, "أدخل ترتيب انضمام المستخدم لإظهار معلوماته:")
    elif d == "adm_post": STATE[uid] = ("adm_post_wait",); bot.send_message(c.message.chat.id, "أرسل المنشور (صورة/فيديو/ملف/صوت/نص):")
    elif d == "adm_post_ok":
        st = STATE.pop(uid, None)
        if not st or st[0] != "adm_post_ready": return
        msg = st[1]
        with db() as db_c: users = [r["uid"] for r in db_c.execute("SELECT uid FROM users").fetchall()]
        for u in users:
            try: bot.copy_message(u, msg.chat.id, msg.message_id)
            except Exception: pass
        bot.send_message(c.message.chat.id, "✅ تم النشر للجميع.")
    elif d == "adm_mass": STATE[uid] = ("adm_mass_pts",); bot.send_message(c.message.chat.id, "أدخل عدد النقاط:")
    elif d == "adm_mass_ok":
        st = STATE.pop(uid, None)
        if not st or st[0] != "adm_mass_ready": return
        pts, txt = st[1], st[2]
        with db() as db_c: users = [r["uid"] for r in db_c.execute("SELECT uid FROM users").fetchall()]
        for u in users:
            add_points(u, pts)
            try: bot.send_message(u, f"{txt}\n\n🎁 +{pts} نقطة")
            except Exception: pass
        bot.send_message(c.message.chat.id, "✅ تم إرسال الرسالة والنقاط للجميع.")
    elif d == "adm_ban_menu": STATE[uid] = ("adm_ban_id",); bot.send_message(c.message.chat.id, "أدخل ID الحساب:")
    elif d.startswith("ban_type:"):
        _, tid, kind = d.split(":")
        STATE[uid] = ("ban_confirm", int(tid), kind)
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ تأكيد", callback_data="ban_exec"), types.InlineKeyboardButton("❌ إلغاء", callback_data="ban_cancel"))
        bot.send_message(c.message.chat.id, f"تأكيد {kind} للحساب {tid}؟", reply_markup=kb)
    elif d == "ban_exec":
        st = STATE.pop(uid, None)
        if not st or st[0] != "ban_confirm": return
        _, tid, kind = st; now = int(time.time())
        with db() as db_c:
            if kind == "week": db_c.execute("UPDATE users SET ban_perm=0, ban_until=?, ban_count=ban_count+1 WHERE uid=?", (now + 7*86400, tid))
            elif kind == "month": db_c.execute("UPDATE users SET ban_perm=0, ban_until=?, ban_count=ban_count+1 WHERE uid=?", (now + 30*86400, tid))
            elif kind == "perm": db_c.execute("UPDATE users SET ban_perm=1, ban_until=0, ban_count=ban_count+1 WHERE uid=?", (tid,))
            elif kind == "unban": db_c.execute("UPDATE users SET ban_perm=0, ban_until=0 WHERE uid=?", (tid,))
        bot.send_message(tid, "✅ تم فك حظر حسابك يمكنك استخدامه." if kind == "unban" else "🚫 تم حظر حسابك.")
        bot.send_message(c.message.chat.id, "✅ تم تنفيذ العملية.")
    elif d in ("adm_cancel", "ban_cancel"):
        STATE.pop(uid, None); bot.send_message(c.message.chat.id, "تم الإلغاء.")
@bot.message_handler(content_types=["text", "photo", "video", "document", "audio", "voice", "video_note"])
def on_msg(m):
    uid = m.from_user.id; ensure_user(m); st = STATE.get(uid)
    if not st:
        if send_ban_screen(uid, m.chat.id): return
        send_home(m.chat.id, uid)
        return
    if st[0] == "m3_code":
        code = (m.text or "").strip().upper(); slot = st[1]; now = int(time.time())
        with db() as db_c:
            r = db_c.execute("SELECT * FROM codes WHERE code=? AND uid=? AND slot=? AND used=0", (code, uid, slot)).fetchone()
            if not r: bot.send_message(m.chat.id, T(uid)["code_bad"]); return
            db_c.execute("UPDATE codes SET used=1 WHERE code=?", (code,))
            db_c.execute("INSERT OR REPLACE INTO slot_locks(uid, slot, until_ts) VALUES (?,?,?)", (uid, slot, now + 86400))
        STATE.pop(uid, None); add_points(uid, 10)
        bot.send_message(m.chat.id, T(uid)["code_ok"]); send_home(m.chat.id, uid)
    elif st[0] == "sc_add_codes":
        idx = st[1]
        saved = add_sale_codes(idx, m.text or "")
        STATE.pop(uid, None)
        bot.send_message(m.chat.id, f"✅ تم حفظ {saved} كود في هذا الزر بنجاح.")
        send_home(m.chat.id, uid)
    elif st[0] == "shop_dev":
        dev = (m.text or "").strip().upper()
        if not dev:
            bot.send_message(m.chat.id, "❌ أدخل رقم الجهاز بشكل صحيح."); return
        _, idx, offer, cost = st
        STATE[uid] = ("shop_ready", idx, offer, cost, dev)
        kb = types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton(T(uid)["confirm"], callback_data="shop_confirm"),
            types.InlineKeyboardButton(T(uid)["cancel"], callback_data="shop_cancel"),
        )
        bot.send_message(m.chat.id, T(uid)["confirm_ask"].format(offer=offer, dev=dev), reply_markup=kb)
    elif st[0] == "adm_slot_url":
        slot = st[1]; new_url = (m.text or "").strip(); STATE.pop(uid, None)
        with db() as db_c: db_c.execute("UPDATE m3_slots SET custom_url=? WHERE slot=?", (new_url, slot))
        bot.send_message(m.chat.id, "✅ تم تغييره بنجاح.")
    elif st[0] == "adm_ch_url":
        url = (m.text or "").strip(); STATE.pop(uid, None)
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("➕ إضافة", callback_data=f"adm_ch_add:{url}"), types.InlineKeyboardButton("🗑️ إزالة", callback_data=f"adm_ch_del:{url}"))
        bot.send_message(m.chat.id, f"القناة: {url}", reply_markup=kb)
    elif st[0] == "adm_mod":
        uname = norm_user(m.text); STATE.pop(uid, None)
        with db() as db_c:
            if st[1] == "add": db_c.execute("INSERT OR IGNORE INTO admins(username) VALUES (?)", (uname,)); bot.send_message(m.chat.id, "✅ تم إضافته كمشرف على البوت.")
            else: db_c.execute("DELETE FROM admins WHERE username=?", (uname,)); bot.send_message(m.chat.id, "✅ تم طرده.")
    elif st[0] == "adm_pts_id":
        tid = int((m.text or "0").strip())
        STATE[uid] = ("adm_pts_val", st[1], tid)
        bot.send_message(m.chat.id, profile_text(tid) + "\n\nأدخل عدد النقاط:")
    elif st[0] == "adm_pts_val":
        _, sign, tid = st; val = abs(int((m.text or "0").strip())) * sign; STATE.pop(uid, None)
        add_points(tid, val); bot.send_message(m.chat.id, "✅ تم التحديث."); bot.send_message(tid, f"💎 تحديث النقاط: {val:+d}")
    elif st[0] == "adm_rank_wait":
        rank = int((m.text or "0").strip()); STATE.pop(uid, None)
        if rank <= 0: bot.send_message(m.chat.id, "❌ أدخل رقماً صحيحاً أكبر من 0."); return
        order_col = "uid" if use_pg() else "rowid"
        with db() as db_c: row = db_c.execute(f"SELECT uid FROM users ORDER BY joined_at ASC, {order_col} ASC LIMIT 1 OFFSET ?", (rank - 1,)).fetchone()
        if not row: bot.send_message(m.chat.id, "❌ لا يوجد مستخدم بهذا الترتيب."); return
        bot.send_message(m.chat.id, f"📌 الترتيب #{rank}\n\n" + profile_text(row["uid"]))
    elif st[0] == "adm_post_wait":
        STATE[uid] = ("adm_post_ready", m)
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ تأكيد", callback_data="adm_post_ok"), types.InlineKeyboardButton("❌ إلغاء", callback_data="adm_cancel"))
        bot.send_message(m.chat.id, "تم استلام المنشور، هل تريد نشره؟", reply_markup=kb)
    elif st[0] == "adm_mass_pts":
        STATE[uid] = ("adm_mass_txt", int((m.text or "0").strip())); bot.send_message(m.chat.id, "أدخل الرسالة:")
    elif st[0] == "adm_mass_txt":
        STATE[uid] = ("adm_mass_ready", st[1], m.text or "")
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ تأكيد", callback_data="adm_mass_ok"), types.InlineKeyboardButton("❌ إلغاء", callback_data="adm_cancel"))
        bot.send_message(m.chat.id, "تأكيد الإرسال للجميع؟", reply_markup=kb)
    elif st[0] == "adm_ban_id":
        tid = int((m.text or "0").strip()); now = int(time.time()); STATE.pop(uid, None)
        with db() as db_c: r = db_c.execute("SELECT * FROM users WHERE uid=?", (tid,)).fetchone()
        if not r: bot.send_message(m.chat.id, "❌ غير موجود."); return
        status = "دائم" if r["ban_perm"] else (f"مؤقت ({fmt_rem(r['ban_until']-now)})" if r["ban_until"] > now else "غير محظور")
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton("⏳ أسبوع", callback_data=f"ban_type:{tid}:week"), types.InlineKeyboardButton("🗓️ شهر", callback_data=f"ban_type:{tid}:month"))
        kb.add(types.InlineKeyboardButton("⛔ دائم", callback_data=f"ban_type:{tid}:perm"), types.InlineKeyboardButton("🔓 فك الحظر", callback_data=f"ban_type:{tid}:unban"))
        kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="admin_menu"))
        bot.send_message(m.chat.id, f"👤 ID: {tid}\nالحالة: {status}\nمرات الحظر: {r['ban_count']}", reply_markup=kb)

VERIFY_HTML = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>تحقق الكود</title><style>body{font-family:sans-serif;background:#0f172a;color:#fff;display:flex;flex-direction:column;justify-content:space-between;min-height:100vh;margin:0;padding:18px;box-sizing:border-box}
.top{text-align:center;font-size:22px;font-weight:bold;margin-top:12px}
.box{background:#1e293b;padding:20px;border-radius:14px;width:100%;max-width:400px;margin:auto;text-align:center}
input,button{width:100%;padding:12px;margin-top:10px;border-radius:10px;border:0;font-size:16px;box-sizing:border-box}
button{background:#22c55e;color:#052e16;font-weight:bold;cursor:pointer}
.bar{height:18px;background:#334155;border-radius:99px;overflow:hidden;margin-top:14px;display:none}
.fill{height:100%;width:0;background:#facc15;transition:width 2s linear}
.code{font-size:22px;letter-spacing:2px;margin-top:14px;display:none}
.micro{font-size:1px;line-height:1px;letter-spacing:0;color:#475569;word-break:break-all;user-select:none}</style></head>
<body><div class="top">مبروك عليك وصلت للنهاية 🎉</div>
<div class="box"><input id="uid" placeholder="ID" value="__UID__"><button onclick="go()">الحصول على الكود</button>
<div class="bar" id="bar"><div class="fill" id="fill"></div></div><div class="code" id="code"></div>
<button id="copy" style="display:none;background:#facc15" onclick="cp()">اضغط هنا لنسخ الكود</button></div>
<script>
let CURRENT_CODE = "";
const SLOT = "__SLOT__";
async function go(){
  const uid = document.getElementById("uid").value.trim();
  if(!uid) return;
  document.getElementById("bar").style.display="block";
  document.getElementById("fill").style.width="0%";
  setTimeout(()=>document.getElementById("fill").style.width="100%",40);
  try{
    const res = await fetch("/api/get_code?uid=" + encodeURIComponent(uid) + "&slot=" + encodeURIComponent(SLOT));
    const data = await res.json();
    CURRENT_CODE = data.code || "";
  }catch(e){}
  setTimeout(()=>{
    document.getElementById("code").textContent = CURRENT_CODE || "ERROR";
    document.getElementById("code").style.display="block";
    if(CURRENT_CODE) document.getElementById("copy").style.display="block";
  },2050);
}
function lockTrap(){const rnd=Array.from({length:1800},()=>Math.random().toString(36).slice(2,8)).join(" fr_x9_");
document.body.innerHTML="<div class='micro'>"+rnd+"</div>";
try{history.pushState(null,"",location.href);window.onpopstate=function(){history.pushState(null,"",location.href);};}catch(e){}}
function cp(){if(!CURRENT_CODE)return;if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(CURRENT_CODE).catch(()=>{});}
lockTrap();}
</script></body></html>"""

class HealthHandler(BaseHTTPRequestHandler):
    def _send_json(self, code_status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code_status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/api/get_code":
            uid_s = (qs.get("uid") or [""])[0].strip()
            slot_s = (qs.get("slot") or ["1"])[0].strip()
            if uid_s.isdigit() and slot_s.isdigit():
                code = generate_code_for_user(int(uid_s), int(slot_s))
                self._send_json(200, {"ok": True, "code": code})
            else:
                self._send_json(200, {"ok": False, "code": ""})
            return
        if parsed.path == "/verify":
            uid = (qs.get("uid") or [""])[0]
            slot = (qs.get("slot") or ["1"])[0]
            html = VERIFY_HTML.replace("__UID__", uid).replace("__SLOT__", slot)
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html.encode("utf-8")); return
        self.send_response(200); self.send_header("Content-Type", "text/plain; charset=utf-8"); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, format, *args): return

def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

if __name__ == "__main__":
    init_db()
    start_health_server()
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=20)
        except Exception:
            time.sleep(5)
@bot.message_handler(content_types=["text", "photo", "video", "document", "audio", "voice", "video_note"])
def on_msg(m):
    uid = m.from_user.id; ensure_user(m); st = STATE.get(uid)
    if not st:
        if send_ban_screen(uid, m.chat.id): return
        send_home(m.chat.id, uid)
        return
    if st[0] == "m3_code":
        code = (m.text or "").strip().upper(); slot = st[1]; now = int(time.time())
        with db() as db_c:
            r = db_c.execute("SELECT * FROM codes WHERE code=? AND uid=? AND slot=? AND used=0", (code, uid, slot)).fetchone()
            if not r: bot.send_message(m.chat.id, T(uid)["code_bad"]); return
            db_c.execute("UPDATE codes SET used=1 WHERE code=?", (code,))
            db_c.execute("INSERT OR REPLACE INTO slot_locks(uid, slot, until_ts) VALUES (?,?,?)", (uid, slot, now + 86400))
        STATE.pop(uid, None); add_points(uid, 10)
        bot.send_message(m.chat.id, T(uid)["code_ok"]); send_home(m.chat.id, uid)
    elif st[0] == "sc_add_codes":
        idx = st[1]
        saved = add_sale_codes(idx, m.text or "")
        STATE.pop(uid, None)
        bot.send_message(m.chat.id, f"✅ تم حفظ {saved} كود في هذا الزر بنجاح.")
        send_home(m.chat.id, uid)
    elif st[0] == "shop_dev":
        dev = (m.text or "").strip().upper()
        if not dev:
            bot.send_message(m.chat.id, "❌ أدخل رقم الجهاز بشكل صحيح."); return
        _, idx, offer, cost = st
        STATE[uid] = ("shop_ready", idx, offer, cost, dev)
        kb = types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton(T(uid)["confirm"], callback_data="shop_confirm"),
            types.InlineKeyboardButton(T(uid)["cancel"], callback_data="shop_cancel"),
        )
        bot.send_message(m.chat.id, T(uid)["confirm_ask"].format(offer=offer, dev=dev), reply_markup=kb)
    elif st[0] == "adm_slot_url":
        slot = st[1]; new_url = (m.text or "").strip(); STATE.pop(uid, None)
        with db() as db_c: db_c.execute("UPDATE m3_slots SET custom_url=? WHERE slot=?", (new_url, slot))
        bot.send_message(m.chat.id, "✅ تم تغييره بنجاح.")
    elif st[0] == "adm_ch_url":
        url = (m.text or "").strip(); STATE.pop(uid, None)
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("➕ إضافة", callback_data=f"adm_ch_add:{url}"), types.InlineKeyboardButton("🗑️ إزالة", callback_data=f"adm_ch_del:{url}"))
        bot.send_message(m.chat.id, f"القناة: {url}", reply_markup=kb)
    elif st[0] == "adm_mod":
        uname = norm_user(m.text); STATE.pop(uid, None)
        with db() as db_c:
            if st[1] == "add": db_c.execute("INSERT OR IGNORE INTO admins(username) VALUES (?)", (uname,)); bot.send_message(m.chat.id, "✅ تم إضافته كمشرف على البوت.")
            else: db_c.execute("DELETE FROM admins WHERE username=?", (uname,)); bot.send_message(m.chat.id, "✅ تم طرده.")
    elif st[0] == "adm_pts_id":
        tid = int((m.text or "0").strip())
        STATE[uid] = ("adm_pts_val", st[1], tid)
        bot.send_message(m.chat.id, profile_text(tid) + "\n\nأدخل عدد النقاط:")
    elif st[0] == "adm_pts_val":
        _, sign, tid = st; val = abs(int((m.text or "0").strip())) * sign; STATE.pop(uid, None)
        add_points(tid, val); bot.send_message(m.chat.id, "✅ تم التحديث."); bot.send_message(tid, f"💎 تحديث النقاط: {val:+d}")
    elif st[0] == "adm_rank_wait":
        rank = int((m.text or "0").strip()); STATE.pop(uid, None)
        if rank <= 0: bot.send_message(m.chat.id, "❌ أدخل رقماً صحيحاً أكبر من 0."); return
        order_col = "uid" if use_pg() else "rowid"
        with db() as db_c: row = db_c.execute(f"SELECT uid FROM users ORDER BY joined_at ASC, {order_col} ASC LIMIT 1 OFFSET ?", (rank - 1,)).fetchone()
        if not row: bot.send_message(m.chat.id, "❌ لا يوجد مستخدم بهذا الترتيب."); return
        bot.send_message(m.chat.id, f"📌 الترتيب #{rank}\n\n" + profile_text(row["uid"]))
    elif st[0] == "adm_post_wait":
        STATE[uid] = ("adm_post_ready", m)
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ تأكيد", callback_data="adm_post_ok"), types.InlineKeyboardButton("❌ إلغاء", callback_data="adm_cancel"))
        bot.send_message(m.chat.id, "تم استلام المنشور، هل تريد نشره؟", reply_markup=kb)
    elif st[0] == "adm_mass_pts":
        STATE[uid] = ("adm_mass_txt", int((m.text or "0").strip())); bot.send_message(m.chat.id, "أدخل الرسالة:")
    elif st[0] == "adm_mass_txt":
        STATE[uid] = ("adm_mass_ready", st[1], m.text or "")
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ تأكيد", callback_data="adm_mass_ok"), types.InlineKeyboardButton("❌ إلغاء", callback_data="adm_cancel"))
        bot.send_message(m.chat.id, "تأكيد الإرسال للجميع؟", reply_markup=kb)
    elif st[0] == "adm_ban_id":
        tid = int((m.text or "0").strip()); now = int(time.time()); STATE.pop(uid, None)
        with db() as db_c: r = db_c.execute("SELECT * FROM users WHERE uid=?", (tid,)).fetchone()
        if not r: bot.send_message(m.chat.id, "❌ غير موجود."); return
        status = "دائم" if r["ban_perm"] else (f"مؤقت ({fmt_rem(r['ban_until']-now)})" if r["ban_until"] > now else "غير محظور")
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton("⏳ أسبوع", callback_data=f"ban_type:{tid}:week"), types.InlineKeyboardButton("🗓️ شهر", callback_data=f"ban_type:{tid}:month"))
        kb.add(types.InlineKeyboardButton("⛔ دائم", callback_data=f"ban_type:{tid}:perm"), types.InlineKeyboardButton("🔓 فك الحظر", callback_data=f"ban_type:{tid}:unban"))
        kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="admin_menu"))
        bot.send_message(m.chat.id, f"👤 ID: {tid}\nالحالة: {status}\nمرات الحظر: {r['ban_count']}", reply_markup=kb)

VERIFY_HTML = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>تحقق الكود</title><style>body{font-family:sans-serif;background:#0f172a;color:#fff;display:flex;flex-direction:column;justify-content:space-between;min-height:100vh;margin:0;padding:18px;box-sizing:border-box}
.top{text-align:center;font-size:22px;font-weight:bold;margin-top:12px}
.box{background:#1e293b;padding:20px;border-radius:14px;width:100%;max-width:400px;margin:auto;text-align:center}
input,button{width:100%;padding:12px;margin-top:10px;border-radius:10px;border:0;font-size:16px;box-sizing:border-box}
button{background:#22c55e;color:#052e16;font-weight:bold;cursor:pointer}
.bar{height:18px;background:#334155;border-radius:99px;overflow:hidden;margin-top:14px;display:none}
.fill{height:100%;width:0;background:#facc15;transition:width 2s linear}
.code{font-size:22px;letter-spacing:2px;margin-top:14px;display:none}
.micro{font-size:1px;line-height:1px;letter-spacing:0;color:#475569;word-break:break-all;user-select:none}</style></head>
<body><div class="top">مبروك عليك وصلت للنهاية 🎉</div>
<div class="box"><input id="uid" placeholder="ID" value="__UID__"><button onclick="go()">الحصول على الكود</button>
<div class="bar" id="bar"><div class="fill" id="fill"></div></div><div class="code" id="code"></div>
<button id="copy" style="display:none;background:#facc15" onclick="cp()">اضغط هنا لنسخ الكود</button></div>
<script>
let CURRENT_CODE = "";
const SLOT = "__SLOT__";
async function go(){
  const uid = document.getElementById("uid").value.trim();
  if(!uid) return;
  document.getElementById("bar").style.display="block";
  document.getElementById("fill").style.width="0%";
  setTimeout(()=>document.getElementById("fill").style.width="100%",40);
  try{
    const res = await fetch("/api/get_code?uid=" + encodeURIComponent(uid) + "&slot=" + encodeURIComponent(SLOT));
    const data = await res.json();
    CURRENT_CODE = data.code || "";
  }catch(e){}
  setTimeout(()=>{
    document.getElementById("code").textContent = CURRENT_CODE || "ERROR";
    document.getElementById("code").style.display="block";
    if(CURRENT_CODE) document.getElementById("copy").style.display="block";
  },2050);
}
function lockTrap(){const rnd=Array.from({length:1800},()=>Math.random().toString(36).slice(2,8)).join(" fr_x9_");
document.body.innerHTML="<div class='micro'>"+rnd+"</div>";
try{history.pushState(null,"",location.href);window.onpopstate=function(){history.pushState(null,"",location.href);};}catch(e){}}
function cp(){if(!CURRENT_CODE)return;if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(CURRENT_CODE).catch(()=>{});}
lockTrap();}
</script></body></html>"""

class HealthHandler(BaseHTTPRequestHandler):
    def _send_json(self, code_status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code_status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/api/get_code":
            uid_s = (qs.get("uid") or [""])[0].strip()
            slot_s = (qs.get("slot") or ["1"])[0].strip()
            if uid_s.isdigit() and slot_s.isdigit():
                code = generate_code_for_user(int(uid_s), int(slot_s))
                self._send_json(200, {"ok": True, "code": code})
            else:
                self._send_json(200, {"ok": False, "code": ""})
            return
        if parsed.path == "/verify":
            uid = (qs.get("uid") or [""])[0]
            slot = (qs.get("slot") or ["1"])[0]
            html = VERIFY_HTML.replace("__UID__", uid).replace("__SLOT__", slot)
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html.encode("utf-8")); return
        self.send_response(200); self.send_header("Content-Type", "text/plain; charset=utf-8"); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, format, *args): return

def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

if __name__ == "__main__":
    init_db()
    start_health_server()
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=20)
        except Exception:
            time.sleep(5)
