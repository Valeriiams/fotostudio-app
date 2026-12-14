from flask import (
    Flask,
    render_template_string,
    request,
    redirect,
    url_for,
    flash,
    session,
)
from database import get_connection
from datetime import datetime, date
from decimal import Decimal
from markupsafe import Markup
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get(
    "FOTOSTUDIO_SECRET_KEY", "change-this-secret-key-for-real-use"
)
ADMIN_PASSWORD = os.environ.get("FOTOSTUDIO_ADMIN_PASSWORD", "admin123")


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


# ==================================================
# РАБОТА С БАЗОЙ ДАННЫХ
# ==================================================


def fetch_all(sql, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        result = cur.fetchall()
        cur.close()
        return result
    finally:
        conn.close()


def execute(sql, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        cur.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ==================================================
# ОБЩЕЕ ОФОРМЛЕНИЕ СТРАНИЦ
# ==================================================


def page(title, template, **kwargs):
    content = render_template_string(template, **kwargs)

    return render_template_string(
        """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{{ title }} | Фотостудия</title>

        <style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
:root {
    --ink: #292824;
    --muted: #77736b;
    --cream: #f7f5f1;
    --paper: #fffdfa;
    --line: #e7e1d7;
    --terra: #a56d54;
    --terra-dark: #89573f;
    --sage: #746456;
    --gold: #c5a18a;
    --shadow: 0 18px 50px rgba(48, 39, 31, .08);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
    margin: 0;
    background: var(--cream);
    color: var(--ink);
    font-family: 'DM Sans', 'Segoe UI', Arial, sans-serif;
    font-size: 14px;
    line-height: 1.6;
}
a { color: var(--terra); }
.site-header {
    background: #292927;
    color: #fff;
    padding: 22px clamp(20px, 5vw, 76px) 20px;
}
.header-inner {
    max-width: 1440px;
    margin: auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
}
.brand { display: flex; align-items: center; gap: 13px; }
.brand-mark {
    width: 43px; height: 43px; border: 1px solid rgba(255,255,255,.35);
    border-radius: 14px; display: grid; place-items: center;
    color: #d7bd91; font-size: 22px;
}
.brand-name { font-family: 'Playfair Display', Georgia, serif; font-size: 24px; letter-spacing: .3px; }
.brand-sub { color: #bcb7ae; font-size: 11px; letter-spacing: 2px; text-transform: uppercase; margin-top: 1px; }
.header-note { color: #c9c1b7; font-size: 12px; text-align: right; }
nav {
    background: rgba(255,255,255,.97);
    padding: 0 clamp(16px, 5vw, 76px);
    display: flex; gap: 5px; align-items: center; flex-wrap: wrap;
    border-bottom: 1px solid var(--line);
    position: sticky; top: 0; z-index: 20;
    box-shadow: 0 5px 20px rgba(40,34,28,.035);
}
nav a {
    display: inline-flex; align-items: center; min-height: 54px;
    padding: 0 12px; color: #68635b; text-decoration: none;
    font-size: 12px; font-weight: 600; white-space: nowrap;
    border-bottom: 2px solid transparent; transition: .2s ease;
}
nav a:hover, nav a.active { color: var(--sage); border-bottom-color: var(--gold); }
main {
    max-width: 1440px; margin: 0 auto; padding: 38px clamp(18px, 5vw, 76px) 72px;
    min-height: 68vh;
}
h2 { font: 600 32px/1.2 'Playfair Display', Georgia, serif; margin: 0 0 12px; letter-spacing: -.3px; }
h3 { font: 600 23px/1.25 'Playfair Display', Georgia, serif; margin: 34px 0 15px; }
p { color: var(--muted); line-height: 1.75; }
.eyebrow {
    color: var(--terra); text-transform: uppercase; letter-spacing: 2.2px;
    font-size: 10px; font-weight: 700; margin-bottom: 10px;
}
.page-intro { margin-bottom: 26px; }
.page-intro p { margin: 8px 0 0; max-width: 700px; }
.button, button {
    display: inline-flex; align-items: center; justify-content: center; gap: 8px;
    background: var(--terra); color: white; border: 0; border-radius: 9px;
    padding: 12px 18px; text-decoration: none; cursor: pointer;
    font: 600 13px 'DM Sans', sans-serif; transition: .2s ease;
}
.button:hover, button:hover { background: var(--terra-dark); transform: translateY(-1px); }
.secondary { background: #eee8df; color: #514a42; }
.secondary:hover { background: #e3d9cd; }
.danger { background: #9c5147; }
.actions { display: flex; gap: 10px; flex-wrap: wrap; margin: 18px 0; }
.hero {
    position: relative; overflow: hidden; min-height: 410px; border-radius: 22px;
    background: #39342e url('https://img.peerspace.com/image/upload/f_auto%2Cq_auto%2Cdpr_auto%2Cw_3840/pqp9edbz4oau42l2fvyd') center 48%/cover;
    display: flex; align-items: center; box-shadow: var(--shadow); margin-bottom: 34px;
}
.hero:before {
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(90deg, rgba(28,27,24,.82), rgba(28,27,24,.48) 52%, rgba(28,27,24,.08));
}
.hero-content { position: relative; z-index: 1; padding: clamp(28px, 6vw, 72px); max-width: 700px; }
.hero .eyebrow { color: #e1c99f; }
.hero:after { content: ''; }
.hero h2 { color: #fff; font-size: clamp(36px, 5vw, 58px); max-width: 620px; }
.hero p { color: #eee6de; max-width: 500px; font-size: 14px; margin: 18px 0 25px; }
.hero .button { background: #f4e9de; color: #3a302a; }
.section-head { display: flex; justify-content: space-between; align-items: end; gap: 20px; margin: 34px 0 18px; }
.section-head h3 { margin: 0; }
.section-head p { margin: 4px 0 0; font-size: 12px; }
.dashboard-grid, .photo-grid, .stats-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 17px;
}
.dashboard-card {
    display: block; padding: 23px; min-height: 158px; border-radius: 16px;
    background: var(--paper); border: 1px solid var(--line); text-decoration: none;
    color: var(--ink); box-shadow: 0 5px 22px rgba(48,39,31,.035); transition: .22s ease;
}
.dashboard-card:hover { transform: translateY(-4px); box-shadow: var(--shadow); border-color: #d9c4b5; }
.card-icon {
    width: 42px; height: 42px; border-radius: 13px; display: grid; place-items: center;
    background: #edf0e9; color: var(--sage); font-size: 19px; margin-bottom: 19px;
}
.dashboard-card strong { display: block; font-size: 15px; }
.dashboard-card span { display: block; color: var(--muted); font-size: 12px; margin-top: 6px; line-height: 1.55; }
.photo-card {
    background: var(--paper); border: 1px solid var(--line); border-radius: 17px;
    overflow: hidden; box-shadow: 0 5px 22px rgba(48,39,31,.04); min-width: 0;
}
.photo-card img { width: 100%; height: 210px; object-fit: cover; display: block; transition: transform .5s ease; }
.photo-card:hover img { transform: scale(1.035); }
.photo-card-body { padding: 18px 19px 20px; }
.photo-card h3 { font-size: 20px; margin: 0 0 7px; }
.photo-card p { margin: 0 0 10px; font-size: 12px; }
.price { color: var(--terra); font-weight: 700; font-size: 14px; }
.pill {
    display: inline-flex; padding: 5px 10px; border-radius: 30px;
    background: #edf0e9; color: #68745f; font-size: 10px; font-weight: 700;
}
.pill.warm { background: #f4e9df; color: #95634d; }
.card {
    padding: 21px 23px; border-radius: 15px; background: var(--paper);
    border: 1px solid var(--line); box-shadow: 0 5px 22px rgba(48,39,31,.035);
    display: inline-block; vertical-align: top; width: min(100%, 260px); margin: 0 12px 14px 0;
}
.stat-card {
    padding: 21px 23px; border-radius: 15px; background: var(--paper);
    border: 1px solid var(--line); box-shadow: 0 5px 22px rgba(48,39,31,.035);
}
.stat-card .stat-label { color: var(--muted); font-size: 11px; }
.stat-number { color: var(--terra); font: 600 30px 'Playfair Display', Georgia, serif; margin-top: 6px; }
table {
    width: 100%; border-collapse: separate; border-spacing: 0; background: var(--paper);
    margin-top: 18px; border: 1px solid var(--line); border-radius: 14px;
    overflow: hidden; box-shadow: 0 5px 22px rgba(48,39,31,.035);
}
th { background: #f0eae2; color: #6a6259; font-size: 10px; text-transform: uppercase; letter-spacing: .8px; font-weight: 700; }
th, td { padding: 15px 14px; text-align: left; border-bottom: 1px solid #eee8e0; }
td { color: #514d48; font-size: 12px; }
tr:last-child td { border-bottom: 0; }
tbody tr:hover td, table tr:hover td { background: #fcf8f3; }
form.form-panel {
    background: var(--paper); padding: 28px; border: 1px solid var(--line);
    border-radius: 17px; max-width: 760px; margin-top: 20px; box-shadow: var(--shadow);
}
label { display: block; margin-top: 17px; color: #514c46; font-size: 12px; font-weight: 700; }
input, select {
    width: 100%; padding: 12px 13px; margin-top: 7px; border: 1px solid #e3dbd1;
    border-radius: 9px; background: #fffdfa; color: #393632; font: 13px 'DM Sans', sans-serif;
}
input:focus, select:focus { border-color: #b88972; outline: 3px solid rgba(169,104,79,.10); }
.message { background: #edf0e9; color: #4f6253; padding: 13px 17px; border: 1px solid #ead8c9; border-radius: 10px; margin-bottom: 18px; }
.empty { background: var(--paper); padding: 27px; border: 1px dashed #d8cbbd; border-radius: 14px; color: var(--muted); margin-top: 18px; }
.table-wrap { overflow-x: auto; }
footer { background: #292927; color: #bcb5ab; padding: 28px 20px; text-align: center; font-size: 11px; letter-spacing: .5px; }
.footer-brand { color: #d7bd91; font: 18px 'Playfair Display', Georgia, serif; margin-bottom: 4px; }
@media (max-width: 760px) {
    .header-inner { align-items: flex-start; }
    .header-note { display: none; }
    nav { position: static; flex-wrap: nowrap; overflow-x: auto; padding: 0 12px; }
    nav a { min-height: 48px; }
    main { padding-top: 25px; }
    .hero { min-height: 370px; }
    .hero h2 { font-size: 37px; }
    .section-head { align-items: flex-start; flex-direction: column; }
    form.form-panel { padding: 20px; }
    table { min-width: 680px; }
}
</style>
    </head>

    <body>
        <header class="site-header">
        <div class="header-inner">
            <div class="brand"><div class="brand-mark">✦</div><div>
                <div class="brand-name">atelier photo</div>
                <div class="brand-sub">пространство для творчества</div>
            </div></div>
            <div class="header-note">{% if session.get('admin_logged_in') %}Рабочее пространство сотрудников{% else %}Фотостудия · залы и бронирование{% endif %}</div>
        </div>
    </header>
    {% if session.get('admin_logged_in') %}
    <nav>
        <a href="/admin">Панель</a><a href="/admin/halls">Залы</a><a href="/equipment">Оборудование</a>
        <a href="/customers">Заказчики</a><a href="/photographers">Фотографы</a>
        <a href="/bookings">Бронирования</a><a href="/orders">Заказы</a>
        <a href="/payments">Оплаты</a><a href="/availability">График фотографов</a><a href="/reports">Отчёты</a>
        <a href="/logout">Выйти</a>
    </nav>
    {% else %}
    <nav>
        <a href="/">Главная</a><a href="/halls">Наши залы</a><a href="/schedule">Расписание</a>
        <a href="/reserve">Забронировать</a><a href="/admin/login">Для сотрудников</a>
    </nav>
    {% endif %}

        <main>
            {% with messages = get_flashed_messages() %}
                {% for message in messages %}
                    <div class="message">{{ message }}</div>
                {% endfor %}
            {% endwith %}

            {{ content|safe }}
        </main>

        <footer><div class="footer-brand">atelier photo</div>Пространство для творчества · Бронирование фотостудии</footer>
    </body>
    </html>
    """,
        title=title,
        content=Markup(content),
    )


# ==================================================
# ГЛАВНАЯ СТРАНИЦА
# ==================================================


@app.route("/")
def index():
    """Публичная главная страница для клиентов."""
    return page(
        "Фотостудия",
        """
        <section class="hero">
            <div class="hero-content">
                <div class="eyebrow">atelier photo · фотостудия</div>
                <h2>Пространство для ваших лучших кадров</h2>
                <p>Выберите зал, найдите удобное время и отправьте заявку на съёмку. Мы поможем подготовить пространство и оборудование.</p>
                <a class="button" href="/reserve">Выбрать время и забронировать&nbsp; ↗</a>
            </div>
        </section>
        <div class="section-head"><div><div class="eyebrow">Наши пространства</div><h3>Залы для разных идей</h3><p>От лаконичных портретов до атмосферных творческих съёмок.</p></div><a href="/halls">Все залы →</a></div>
        <div class="photo-grid">
            <article class="photo-card"><img src="https://images.squarespace-cdn.com/content/v1/5f89efcd72b29912ec0d758f/1680632086900-H07V7GVA1WV17QEEJ14I/2023_OAT_MILK_STUDIOS_0019.jpg" alt="Светлая циклорама"><div class="photo-card-body"><h3>Циклорама</h3><p>Чистый фон и максимум свободы для кадра.</p></div></article>
            <article class="photo-card"><img src="https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85" alt="Интерьер лофта"><div class="photo-card-body"><h3>Лофт</h3><p>Фактура, характер и уютная атмосфера.</p></div></article>
            <article class="photo-card"><img src="https://d1ih9tlfsfrtid.cloudfront.net/CnkoCGWFQMS9bY0jdSCu_DSC03560.jpg" alt="Светлый минималистичный интерьер"><div class="photo-card-body"><h3>Минимализм</h3><p>Спокойное пространство без визуального шума.</p></div></article>
        </div>
        <section class="public-bottom"><div><div class="eyebrow">Планируйте съёмку</div><h3>Посмотрите свободное время</h3><p>Расписание показывает занятость залов. Выберите подходящий интервал и отправьте заявку онлайн.</p></div><div class="actions"><a class="button secondary" href="/schedule">Открыть расписание</a><a class="button" href="/reserve">Забронировать зал</a></div></section>
        <style>.public-bottom{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-top:35px;padding:27px 30px;background:#fffdfa;border:1px solid var(--line);border-radius:17px}.public-bottom h3{margin:0 0 6px}.public-bottom p{margin:0}.public-bottom .actions{margin:0}@media(max-width:700px){.public-bottom{align-items:flex-start;flex-direction:column}}</style>
        """,
    )


@app.route("/admin")
@admin_required
def admin_dashboard():
    return page(
        "Панель сотрудников",
        """
        <div class="page-intro"><div class="eyebrow">Внутренняя система</div><h2>Панель управления</h2><p>Рабочие разделы фотостудии: заявки, клиенты, расписание, заказы и финансовый учёт.</p></div>
        <div class="dashboard-grid">
            <a class="dashboard-card" href="/bookings"><div class="card-icon">▣</div><strong>Бронирования</strong><span>Просмотр, создание и отмена записей.</span></a>
            <a class="dashboard-card" href="/admin/halls"><div class="card-icon">⌂</div><strong>Залы</strong><span>Вместимость, стоимость и состояние залов.</span></a>
            <a class="dashboard-card" href="/equipment"><div class="card-icon">◎</div><strong>Оборудование</strong><span>Инвентарь, количество и стоимость аренды.</span></a>
            <a class="dashboard-card" href="/customers"><div class="card-icon">♙</div><strong>Заказчики</strong><span>Контактная информация клиентов.</span></a>
            <a class="dashboard-card" href="/photographers"><div class="card-icon">✧</div><strong>Фотографы</strong><span>Партнёры, специализации и портфолио.</span></a>
            <a class="dashboard-card" href="/availability"><div class="card-icon">◷</div><strong>График фотографов</strong><span>Рабочие интервалы фотографов.</span></a>
            <a class="dashboard-card" href="/orders"><div class="card-icon">▤</div><strong>Заказы</strong><span>Состав и итоговая стоимость заказов.</span></a>
            <a class="dashboard-card" href="/payments"><div class="card-icon">₽</div><strong>Оплаты</strong><span>Платежи, возвраты и история операций.</span></a>
            <a class="dashboard-card" href="/reports"><div class="card-icon">▥</div><strong>Отчёты</strong><span>Основные показатели работы студии.</span></a>
            <a class="dashboard-card" href="/schedule"><div class="card-icon">▦</div><strong>Расписание залов</strong><span>Свободные и занятые часы.</span></a>
            <a class="dashboard-card" href="/reserve"><div class="card-icon">↗</div><strong>Клиентская запись</strong><span>Открыть публичную форму бронирования.</span></a>
        </div>
        """,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))
    error = None
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == ADMIN_PASSWORD:
            session.clear()
            session["admin_logged_in"] = True
            flash("Вы вошли в панель сотрудников.")
            target = request.args.get("next", "")
            if not target.startswith("/") or target.startswith("//"):
                target = url_for("admin_dashboard")
            return redirect(target)
        error = "Неверный пароль. Попробуйте ещё раз."
    return page(
        "Вход для сотрудников",
        """
        <div class="login-wrap"><div class="login-panel"><div class="eyebrow">Закрытый раздел</div><h2>Вход для сотрудников</h2><p>Эта часть сайта предназначена только для работников фотостудии.</p>
        {% if error %}<div class="message error-message">{{ error }}</div>{% endif %}
        <form method="post" class="form-panel"><label>Пароль сотрудника</label><input type="password" name="password" required autofocus><button type="submit" style="margin-top:22px;width:100%">Войти в систему</button></form>
        <a href="/" class="back-link">← Вернуться на сайт фотостудии</a></div></div>
        <style>.login-wrap{min-height:48vh;display:grid;place-items:center}.login-panel{width:min(100%,460px)}.login-panel .form-panel{max-width:none}.back-link{display:inline-block;margin-top:17px;text-decoration:none}.error-message{background:#f8e9e5;color:#8c4037}</style>
    """,
        error=error,
    )


@app.route("/logout")
@admin_required
def logout():
    session.clear()
    flash("Вы вышли из панели сотрудников.")
    return redirect(url_for("index"))


# ==================================================
# СПРАВОЧНИКИ
# ==================================================


def show_table(title, sql, columns):
    rows = fetch_all(sql)

    return page(
        title,
        """
        <div class="page-intro"><div class="eyebrow">База данных фотостудии</div><h2>{{ heading }}</h2></div>

        {% if rows %}
        <div class="table-wrap"><table>
            <tr>
                {% for col in columns %}
                    <th>{{ col }}</th>
                {% endfor %}
            </tr>

            {% for row in rows %}
            <tr>
                {% for value in row %}
                    <td>{{ value if value is not none else "—" }}</td>
                {% endfor %}
            </tr>
            {% endfor %}
        </table></div>
        {% else %}
            <div class="empty">Записей пока нет.</div>
        {% endif %}
    """,
        heading=title,
        columns=columns,
        rows=rows,
    )


@app.route("/halls")
def halls():
    rows = fetch_all("""
        SELECT nazvanie, opisanie, vmestimost, cena_za_chas, status
        FROM zal
        ORDER BY nazvanie
    """)
    hall_images = {
        # Белая бесшовная циклорама, а не офисный интерьер
        "Циклорама": "https://images.squarespace-cdn.com/content/v1/5f89efcd72b29912ec0d758f/1680632086900-H07V7GVA1WV17QEEJ14I/2023_OAT_MILK_STUDIOS_0019.jpg",
        # Тёплый индустриальный интерьер
        "Лофт": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85",
        # Спокойный светлый интерьер без перегруженного декора
        "Минимализм": "https://d1ih9tlfsfrtid.cloudfront.net/CnkoCGWFQMS9bY0jdSCu_DSC03560.jpg",
    }
    cards = []
    for row in rows:
        name, description, capacity, price, status = row
        image_url = hall_images.get(
            name,
            "https://d1ih9tlfsfrtid.cloudfront.net/CnkoCGWFQMS9bY0jdSCu_DSC03560.jpg",
        )
        cards.append((name, description, capacity, price, status, image_url))

    return page(
        "Залы",
        """
        <div class="page-intro">
            <div class="eyebrow">Наши пространства</div>
            <h2>Залы фотостудии</h2>
            <p>Выберите атмосферу для съёмки: каждый зал создан для своего настроения и визуальной истории.</p>
        </div>
        {% if halls %}
        <div class="photo-grid">
            {% for h in halls %}
            <article class="photo-card">
                <img src="{{ h[5] }}" alt="{{ h[0] }}" loading="lazy" onerror="this.onerror=null;this.src='https://images.unsplash.com/photo-1513519245088-0e12902e5a38?auto=format&fit=crop&w=1000&q=80';">
                <div class="photo-card-body">
                    <div class="pill">{{ h[4] }}</div>
                    <h3>{{ h[0] }}</h3>
                    <p>{{ h[1] or "Пространство для творческих съёмок." }}</p>
                    <p>Вместимость: {{ h[2] }} человек</p>
                    <div class="price">{{ h[3] }} ₽ <span style="font-size:11px;color:#8a837a;font-weight:400;">/ час</span></div>
                </div>
            </article>
            {% endfor %}
        </div>
        {% else %}
        <div class="empty">Залы пока не добавлены в базу данных.</div>
        {% endif %}
        """,
        halls=cards,
    )


@app.route("/admin/halls")
@admin_required
def admin_halls():
    return show_table(
        "Залы фотостудии",
        "SELECT nazvanie, opisanie, vmestimost, cena_za_chas, status FROM zal ORDER BY nazvanie",
        ["Название", "Описание", "Вместимость", "Цена за час", "Статус"],
    )


@app.route("/equipment")
@admin_required
def equipment():
    rows = fetch_all("""
        SELECT nazvanie, tip, obshchee_kolichestvo,
               cena_arendy_za_chas, status
        FROM oborudovanie
        ORDER BY nazvanie
    """)
    equipment_images = {
        "софтбокс": "https://cdn.candidstudios.net/wp-media-folder-candid-studios/best-lighting-equipment-for-photography-studio-lighting.jpg",
        "вспышка": "https://images.unsplash.com/photo-1519183071298-a2962be90b8e?auto=format&fit=crop&w=1000&q=85",
        "отражатель": "https://cdn.pixelbin.io/v2/dummy-cloudname/EEM2O3/wrkr/original/611e27f11d195939a968ab50/67513791c3109942703f0853_64914b078ad2e618c9761057_6.%2520Lighting%2520Equipment%2520for%2520Photography.webp",
        "штатив": "https://images.unsplash.com/photo-1502982720700-bfff97f2ecac?auto=format&fit=crop&w=1000&q=85",
        "фотофон": "https://img.peerspace.com/image/upload/f_auto%2Cq_auto%2Cdpr_auto%2Cw_3840/pqp9edbz4oau42l2fvyd",
    }
    cards = []
    for row in rows:
        name = str(row[0]).lower()
        image_url = next(
            (url for key, url in equipment_images.items() if key in name),
            "https://cdn.candidstudios.net/wp-media-folder-candid-studios/best-lighting-equipment-for-photography-studio-lighting.jpg",
        )
        cards.append((*row, image_url))

    return page(
        "Оборудование",
        """
        <div class="page-intro">
            <div class="eyebrow">Техника и детали</div>
            <h2>Оборудование</h2>
            <p>Всё необходимое для комфортной съёмки — от света до аксессуаров.</p>
        </div>
        {% if equipment %}
        <div class="photo-grid">
            {% for e in equipment %}
            <article class="photo-card">
                <img src="{{ e[5] }}" alt="{{ e[0] }}" loading="lazy" onerror="this.onerror=null;this.src='https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=1000&q=80';">
                <div class="photo-card-body">
                    <div class="pill warm">{{ e[4] }}</div>
                    <h3>{{ e[0] }}</h3>
                    <p>{{ e[1] }}</p>
                    <p>В наличии: {{ e[2] }} шт.</p>
                    <div class="price">{{ e[3] }} ₽ <span style="font-size:11px;color:#8a837a;font-weight:400;">/ час за единицу</span></div>
                </div>
            </article>
            {% endfor %}
        </div>
        {% else %}
        <div class="empty">Оборудование пока не добавлено в базу данных.</div>
        {% endif %}
        """,
        equipment=cards,
    )


@app.route("/customers")
@admin_required
def customers():
    return show_table(
        "Заказчики",
        """
        SELECT familiya, imya, telefon, email
        FROM zakazchik
        ORDER BY familiya, imya
        """,
        ["Фамилия", "Имя", "Телефон", "Электронная почта"],
    )


@app.route("/photographers")
@admin_required
def photographers():
    rows = fetch_all("""
        SELECT z.familiya, z.imya, f.specializaciya,
               f.ssylka_na_portfolio,
               f.stoimost_raboty_za_chas,
               f.status_sotrudnichestva
        FROM fotograf f
        JOIN zakazchik z
            ON z.id_zakazchika = f.id_zakazchika
        ORDER BY z.familiya, z.imya
    """)
    female_portrait = "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=900&q=85"
    male_portrait = "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=900&q=85"
    photographers_list = []
    for row in rows:
        first_name = str(row[1]).strip().lower()
        # В демоданных Елена и Алина — женщины, Дмитрий — мужчина.
        if first_name in ("елена", "алина", "мария", "анна"):
            portrait = female_portrait
        elif first_name in ("дмитрий", "артем", "артём", "максим", "илья"):
            portrait = male_portrait
        else:
            # Для незнакомого имени не подставляем портрет другого пола.
            portrait = "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=900&q=85"
        photographers_list.append((*row, portrait))

    return page(
        "Фотографы",
        """
        <div class="page-intro">
            <div class="eyebrow">Творческие партнёры</div>
            <h2>Фотографы</h2>
            <p>Знакомьтесь с фотографами-партнёрами и их направлениями работы.</p>
        </div>
        {% if photographers %}
        <div class="photo-grid">
            {% for p in photographers %}
            <article class="photo-card">
                <img src="{{ p[6] }}" alt="Фотограф {{ p[0] }} {{ p[1] }}" loading="lazy" onerror="this.onerror=null;this.src='https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=900&q=80';">
                <div class="photo-card-body">
                    <div class="pill">{{ p[5] }}</div>
                    <h3>{{ p[0] }} {{ p[1] }}</h3>
                    <p>{{ p[2] or "Фотограф-партнёр" }}</p>
                    <div class="price">{{ p[4] if p[4] is not none else "По договорённости" }}{% if p[4] is not none %} ₽ / час{% endif %}</div>
                    {% if p[3] %}
                    <p style="margin-top:12px;"><a href="{{ p[3] }}" target="_blank" rel="noopener">Посмотреть портфолио ↗</a></p>
                    {% endif %}
                </div>
            </article>
            {% endfor %}
        </div>
        {% else %}
        <div class="empty">Фотографы пока не добавлены.</div>
        {% endif %}
        """,
        photographers=photographers_list,
    )


# ==================================================
# БРОНИРОВАНИЯ
# ==================================================


@app.route("/bookings")
@admin_required
def bookings():
    rows = fetch_all("""
        SELECT b.id_bronirovaniya,
               z.familiya || ' ' || z.imya,
               zal.nazvanie,
               b.data,
               b.vremya_nachala,
               b.vremya_okonchaniya,
               b.status
        FROM bronirovanie b
        JOIN zakazchik z
            ON z.id_zakazchika = b.id_zakazchika
        JOIN zal
            ON zal.id_zala = b.id_zala
        ORDER BY b.data DESC, b.vremya_nachala
    """)

    return page(
        "Бронирования",
        """
        <div class="page-intro"><div class="eyebrow">Все записи студии</div><h2>Бронирования</h2><p>Управление заявками клиентов и расписанием съёмок.</p></div>

        <div class="actions"><a class="button secondary" href="/schedule">▦ Расписание залов</a><a class="button secondary" href="/reserve">Онлайн-запись</a>
            <a class="button" href="/bookings/new">
                + Создать бронирование
            </a>
        </div>

        {% if rows %}
        <table>
            <tr>
                <th>Номер</th>
                <th>Заказчик</th>
                <th>Зал</th>
                <th>Дата</th>
                <th>Начало</th>
                <th>Окончание</th>
                <th>Статус</th>
                <th>Действие</th>
            </tr>

            {% for b in rows %}
            <tr>
                {% for value in b %}
                    <td>{{ value }}</td>
                {% endfor %}

                <td>
                    {% if b[6] in ['ожидает', 'подтверждено'] %}
                    <form method="post"
                          action="/bookings/cancel/{{ b[0] }}"
                          style="padding:0; margin:0; box-shadow:none;">
                        <button class="danger" type="submit"
                                onclick="return confirm('Отменить бронирование?')">
                            Отменить
                        </button>
                    </form>
                    {% else %}
                        —
                    {% endif %}
                </td>
            </tr>
            {% endfor %}
        </table>
        {% else %}
            <div class="empty">Бронирований пока нет.</div>
        {% endif %}
    """,
        rows=rows,
    )


@app.route("/bookings/cancel/<int:booking_id>", methods=["POST"])
@admin_required
def booking_cancel(booking_id):
    booking = fetch_all(
        """
        SELECT status
        FROM bronirovanie
        WHERE id_bronirovaniya = %s
    """,
        (booking_id,),
    )

    if not booking:
        flash("Бронирование не найдено.")
        return redirect(url_for("bookings"))

    if booking[0][0] not in ("ожидает", "подтверждено"):
        flash("Это бронирование нельзя отменить.")
        return redirect(url_for("bookings"))

    execute(
        """
        UPDATE bronirovanie
        SET status = 'отменено'
        WHERE id_bronirovaniya = %s
    """,
        (booking_id,),
    )

    flash("Бронирование отменено. Проверьте условия возврата предоплаты.")
    return redirect(url_for("bookings"))


def create_booking_record(
    customer_id,
    hall_id,
    booking_date,
    start_time,
    end_time,
    photographer_id,
    equipment_selection,
):
    """Проверяет доступность и одной транзакцией создаёт бронирование, оборудование и заказ."""
    if end_time <= start_time:
        raise ValueError("Время окончания должно быть позже времени начала.")
    if booking_date < date.today():
        raise ValueError("Нельзя создать бронирование на прошедшую дату.")

    duration = Decimal(
        str(
            (
                datetime.combine(booking_date, end_time)
                - datetime.combine(booking_date, start_time)
            ).total_seconds()
            / 3600
        )
    )

    hall_result = fetch_all(
        "SELECT cena_za_chas FROM zal WHERE id_zala = %s AND status = 'доступен'",
        (hall_id,),
    )
    if not hall_result:
        raise ValueError("Выбранный зал недоступен.")
    hall_price = Decimal(str(hall_result[0][0]))

    conflict = fetch_all(
        """
        SELECT id_bronirovaniya FROM bronirovanie
        WHERE id_zala = %s AND data = %s
          AND status IN ('ожидает', 'подтверждено')
          AND vremya_nachala < %s AND vremya_okonchaniya > %s
    """,
        (hall_id, booking_date, end_time, start_time),
    )
    if conflict:
        raise ValueError(
            "Этот зал уже занят в выбранное время. Посмотрите расписание и выберите другой интервал."
        )

    if photographer_id:
        photographer_id = int(photographer_id)
        available = fetch_all(
            """
            SELECT id_perioda FROM grafik_fotografa
            WHERE id_fotografa = %s AND data = %s
              AND status_dostupnosti = 'доступен'
              AND vremya_nachala <= %s AND vremya_okonchaniya >= %s
        """,
            (photographer_id, booking_date, start_time, end_time),
        )
        if not available:
            raise ValueError("У фотографа нет доступного периода на это время.")
        photographer_conflict = fetch_all(
            """
            SELECT id_bronirovaniya FROM bronirovanie
            WHERE id_fotografa = %s AND data = %s
              AND status IN ('ожидает', 'подтверждено')
              AND vremya_nachala < %s AND vremya_okonchaniya > %s
        """,
            (photographer_id, booking_date, end_time, start_time),
        )
        if photographer_conflict:
            raise ValueError("У фотографа уже есть бронирование на это время.")

    # Объединяем повторно выбранные позиции одного вида оборудования.
    quantities = {}
    for equipment_id, quantity in equipment_selection:
        equipment_id = int(equipment_id)
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError(
                "Количество каждой выбранной позиции должно быть больше нуля."
            )
        quantities[equipment_id] = quantities.get(equipment_id, 0) + quantity

    equipment_rows = []
    equipment_hourly_total = Decimal("0")
    for equipment_id, quantity in quantities.items():
        item = fetch_all(
            """
            SELECT cena_arendy_za_chas, obshchee_kolichestvo, nazvanie
            FROM oborudovanie
            WHERE id_oborudovaniya = %s AND status = 'доступно'
        """,
            (equipment_id,),
        )
        if not item:
            raise ValueError("Одна из выбранных позиций оборудования недоступна.")
        unit_price, total_quantity, item_name = item[0]
        if quantity > total_quantity:
            raise ValueError(
                f"Для позиции «{item_name}» запрошено больше единиц, чем есть в студии."
            )
        occupied = fetch_all(
            """
            SELECT COALESCE(SUM(ob.kolichestvo), 0)
            FROM oborudovanie_bronirovaniya ob
            JOIN bronirovanie b ON b.id_bronirovaniya = ob.id_bronirovaniya
            WHERE ob.id_oborudovaniya = %s AND b.data = %s
              AND b.status IN ('ожидает', 'подтверждено')
              AND b.vremya_nachala < %s AND b.vremya_okonchaniya > %s
        """,
            (equipment_id, booking_date, end_time, start_time),
        )[0][0]
        if quantity > total_quantity - occupied:
            raise ValueError(
                f"На выбранное время недостаточно свободного оборудования: {item_name}."
            )
        unit_price = Decimal(str(unit_price))
        equipment_hourly_total += unit_price * quantity
        equipment_rows.append((equipment_id, quantity, unit_price))

    total = (hall_price + equipment_hourly_total) * duration
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO bronirovanie
                (id_zakazchika, id_zala, id_fotografa, data,
                 vremya_nachala, vremya_okonchaniya, cena_zala_za_chas, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'ожидает')
            RETURNING id_bronirovaniya
        """,
            (
                customer_id,
                hall_id,
                photographer_id,
                booking_date,
                start_time,
                end_time,
                hall_price,
            ),
        )
        booking_id = cur.fetchone()[0]

        for equipment_id, quantity, unit_price in equipment_rows:
            cur.execute(
                """
                INSERT INTO oborudovanie_bronirovaniya
                    (id_bronirovaniya, id_oborudovaniya, kolichestvo, cena_arendy_za_chas)
                VALUES (%s, %s, %s, %s)
            """,
                (booking_id, equipment_id, quantity, unit_price),
            )

        cur.execute(
            """
            INSERT INTO zakaz (id_bronirovaniya, status, itogovaya_summa)
            VALUES (%s, 'создан', %s)
        """,
            (booking_id, total),
        )
        conn.commit()
        return booking_id, total
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def booking_form_data():
    customers = fetch_all("""
        SELECT id_zakazchika, familiya || ' ' || imya
        FROM zakazchik ORDER BY familiya, imya
    """)
    halls = fetch_all("""
        SELECT id_zala, nazvanie, cena_za_chas
        FROM zal WHERE status = 'доступен' ORDER BY nazvanie
    """)
    photographers = fetch_all("""
        SELECT f.id_fotografa, z.familiya || ' ' || z.imya
        FROM fotograf f JOIN zakazchik z ON z.id_zakazchika = f.id_zakazchika
        WHERE f.status_sotrudnichestva = 'активен' ORDER BY z.familiya, z.imya
    """)
    equipment = fetch_all("""
        SELECT id_oborudovaniya, nazvanie, cena_arendy_za_chas, obshchee_kolichestvo
        FROM oborudovanie WHERE status = 'доступно' AND obshchee_kolichestvo > 0
        ORDER BY nazvanie
    """)
    return customers, halls, photographers, equipment


def equipment_picker_template():
    return """
    <div class="equipment-picker" id="equipment-picker">
        <div class="equipment-row">
            <select name="equipment_id" aria-label="Оборудование">
                <option value="">Не добавлять оборудование</option>
                {% for e in equipment %}<option value="{{ e[0] }}">{{ e[1] }} · {{ e[2] }} ₽/час · всего {{ e[3] }} шт.</option>{% endfor %}
            </select>
            <input type="number" name="quantity" min="1" value="1" aria-label="Количество">
            <button type="button" class="remove-equipment secondary" onclick="removeEquipmentRow(this)" title="Убрать строку">×</button>
        </div>
    </div>
    <button type="button" class="secondary add-equipment" onclick="addEquipmentRow()">＋ Добавить ещё оборудование</button>
    <script>
    function addEquipmentRow() {
        const box = document.getElementById('equipment-picker');
        const row = box.querySelector('.equipment-row').cloneNode(true);
        row.querySelector('select').selectedIndex = 0;
        row.querySelector('input').value = 1;
        box.appendChild(row);
    }
    function removeEquipmentRow(button) {
        const box = document.getElementById('equipment-picker');
        if (box.querySelectorAll('.equipment-row').length > 1) button.closest('.equipment-row').remove();
        else { box.querySelector('select').selectedIndex = 0; box.querySelector('input').value = 1; }
    }
    </script>
    """


@app.route("/bookings/new", methods=["GET", "POST"])
@admin_required
def booking_new():
    customers, halls, photographers, equipment = booking_form_data()
    if request.method == "POST":
        try:
            customer_id = int(request.form["customer_id"])
            hall_id = int(request.form["hall_id"])
            booking_date = date.fromisoformat(request.form["booking_date"])
            start_time = datetime.strptime(request.form["start"], "%H:%M").time()
            end_time = datetime.strptime(request.form["end"], "%H:%M").time()
            photographer_id = request.form.get("photographer_id") or None
            equipment_ids = request.form.getlist("equipment_id")
            quantities = request.form.getlist("quantity")
            selection = [
                (eid, qty) for eid, qty in zip(equipment_ids, quantities) if eid
            ]
            booking_id, total = create_booking_record(
                customer_id,
                hall_id,
                booking_date,
                start_time,
                end_time,
                photographer_id,
                selection,
            )
            flash(f"Бронирование №{booking_id} создано. Сумма заказа: {total} ₽.")
            return redirect(url_for("bookings"))
        except Exception as e:
            flash(str(e))

    return page(
        "Новое бронирование",
        """
        <div class="page-intro"><div class="eyebrow">Рабочее место администратора</div><h2>Новое бронирование</h2>
        <p>Оформите запись от имени клиента. Для самостоятельной записи есть отдельная страница онлайн-бронирования.</p></div>
        <form method="post" class="form-panel">
            <label>Заказчик</label>
            <select name="customer_id" required>{% for c in customers %}<option value="{{ c[0] }}">{{ c[1] }}</option>{% endfor %}</select>
            <label>Зал</label>
            <select name="hall_id" required>{% for h in halls %}<option value="{{ h[0] }}">{{ h[1] }} — {{ h[2] }} ₽/час</option>{% endfor %}</select>
            <label>Фотограф-партнёр</label>
            <select name="photographer_id"><option value="">Без фотографа</option>{% for p in photographers %}<option value="{{ p[0] }}">{{ p[1] }}</option>{% endfor %}</select>
            <div class="form-grid"><div><label>Дата</label><input type="date" name="booking_date" min="{{ today }}" required></div>
            <div><label>Начало</label><input type="time" name="start" required></div><div><label>Окончание</label><input type="time" name="end" required></div></div>
            <label>Оборудование — можно добавить несколько позиций</label>
            {{ equipment_picker|safe }}
            <div class="form-actions"><button type="submit">Создать бронирование</button><a class="button secondary" href="/bookings">Назад</a></div>
        </form>
        <style>.form-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.equipment-row{display:grid;grid-template-columns:minmax(0,1fr) 100px 42px;gap:8px;margin-top:9px}.equipment-row input,.equipment-row select{margin-top:0}.remove-equipment{padding:8px}.add-equipment{margin-top:12px}.form-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}@media(max-width:650px){.form-grid{grid-template-columns:1fr}.equipment-row{grid-template-columns:minmax(0,1fr) 75px 38px}}</style>
    """,
        customers=customers,
        halls=halls,
        photographers=photographers,
        equipment=equipment,
        equipment_picker=Markup(
            render_template_string(equipment_picker_template(), equipment=equipment)
        ),
        today=date.today().isoformat(),
    )


@app.route("/reserve", methods=["GET", "POST"])
def public_reserve():
    customers, halls, photographers, equipment = booking_form_data()
    if request.method == "POST":
        try:
            first_name = request.form.get("first_name", "").strip()
            last_name = request.form.get("last_name", "").strip()
            phone = request.form.get("phone", "").strip() or None
            email = request.form.get("email", "").strip().lower() or None
            if not first_name or not last_name:
                raise ValueError("Укажите имя и фамилию.")
            if not phone and not email:
                raise ValueError("Укажите телефон или электронную почту для связи.")
            if email and ("@" not in email or "." not in email.split("@")[-1]):
                raise ValueError("Проверьте правильность электронной почты.")

            matches = []
            if phone:
                matches += fetch_all(
                    "SELECT id_zakazchika FROM zakazchik WHERE telefon = %s", (phone,)
                )
            if email:
                matches += fetch_all(
                    "SELECT id_zakazchika FROM zakazchik WHERE LOWER(email) = %s",
                    (email,),
                )
            matched_ids = {m[0] for m in matches}
            if len(matched_ids) > 1:
                raise ValueError(
                    "Телефон и почта связаны с разными карточками клиентов. Свяжитесь со студией."
                )
            if matched_ids:
                customer_id = matched_ids.pop()
            else:
                conn = get_connection()
                try:
                    cur = conn.cursor()
                    cur.execute(
                        """
                        INSERT INTO zakazchik (familiya, imya, telefon, email)
                        VALUES (%s, %s, %s, %s) RETURNING id_zakazchika
                    """,
                        (last_name, first_name, phone, email),
                    )
                    customer_id = cur.fetchone()[0]
                    conn.commit()
                except Exception:
                    conn.rollback()
                    raise
                finally:
                    conn.close()

            hall_id = int(request.form["hall_id"])
            booking_date = date.fromisoformat(request.form["booking_date"])
            start_time = datetime.strptime(request.form["start"], "%H:%M").time()
            end_time = datetime.strptime(request.form["end"], "%H:%M").time()
            photographer_id = request.form.get("photographer_id") or None
            equipment_ids = request.form.getlist("equipment_id")
            quantities = request.form.getlist("quantity")
            selection = [
                (eid, qty) for eid, qty in zip(equipment_ids, quantities) if eid
            ]
            booking_id, total = create_booking_record(
                customer_id,
                hall_id,
                booking_date,
                start_time,
                end_time,
                photographer_id,
                selection,
            )
            flash(
                f"Заявка №{booking_id} отправлена! Студия свяжется с вами для подтверждения. Предварительная стоимость: {total} ₽."
            )
            return redirect(url_for("public_reserve"))
        except Exception as e:
            flash(str(e))

    return page(
        "Онлайн-бронирование",
        """
        <div class="page-intro"><div class="eyebrow">Ваше время для творчества</div><h2>Забронировать зал</h2>
        <p>Выберите пространство, дату и время. Оставьте контакты — мы свяжемся с вами для подтверждения записи.</p></div>
        <div class="reserve-layout"><form method="post" class="form-panel reserve-form">
            <div class="form-section-title">01 · Контактные данные</div>
            <div class="form-grid"><div><label>Имя</label><input name="first_name" autocomplete="given-name" required></div><div><label>Фамилия</label><input name="last_name" autocomplete="family-name" required></div></div>
            <div class="form-grid"><div><label>Телефон</label><input name="phone" type="tel" autocomplete="tel" placeholder="+7 ..."></div><div><label>Электронная почта</label><input name="email" type="email" autocomplete="email" placeholder="name@example.com"></div></div>
            <p class="hint">Достаточно указать телефон или электронную почту.</p>
            <div class="form-section-title">02 · Параметры съёмки</div>
            <label>Зал</label><select name="hall_id" required>{% for h in halls %}<option value="{{ h[0] }}">{{ h[1] }} — {{ h[2] }} ₽/час</option>{% endfor %}</select>
            <div class="form-grid"><div><label>Дата</label><input type="date" name="booking_date" min="{{ today }}" required></div><div><label>Начало</label><input type="time" name="start" required></div><div><label>Окончание</label><input type="time" name="end" required></div></div>
            <label>Фотограф-партнёр (по желанию)</label><select name="photographer_id"><option value="">Без фотографа</option>{% for p in photographers %}<option value="{{ p[0] }}">{{ p[1] }}</option>{% endfor %}</select>
            <label>Дополнительное оборудование — можно выбрать несколько видов</label>{{ equipment_picker|safe }}
            <div class="form-actions"><button type="submit">Отправить заявку&nbsp; ↗</button><a class="button secondary" href="/schedule">Сначала посмотреть расписание</a></div>
            <p class="hint">Заявка создаётся со статусом «ожидает». Бронирование считается подтверждённым после согласования со студией.</p>
        </form><aside class="reserve-aside"><div class="aside-kicker">atelier photo</div><h3>Пусть ваши идеи станут кадрами</h3><p>Выберите зал под настроение съёмки, а мы поможем подготовить пространство и оборудование.</p><a href="/schedule">Посмотреть свободное время →</a></aside></div>
        <style>.reserve-layout{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(230px,.8fr);gap:22px;align-items:start}.reserve-form{max-width:none!important;margin-top:0!important}.reserve-aside{background:linear-gradient(145deg,#29332c,#465044);color:#fff;border-radius:17px;padding:27px;position:sticky;top:90px;min-height:290px}.reserve-aside h3{color:#fff;margin:20px 0 10px}.reserve-aside p{color:#d5d9d0}.reserve-aside a{color:#e1c99f;text-decoration:none;font-weight:700}.aside-kicker,.form-section-title{color:#a66e55;font-size:10px;letter-spacing:1.7px;text-transform:uppercase;font-weight:700}.reserve-aside .aside-kicker{color:#d7bd91}.form-section-title{margin-top:25px;padding-bottom:8px;border-bottom:1px solid var(--line)}.hint{font-size:11px;margin:8px 0}.reserve-form .form-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.reserve-form .form-grid:nth-of-type(3){grid-template-columns:repeat(3,minmax(0,1fr))}@media(max-width:850px){.reserve-layout{grid-template-columns:1fr}.reserve-aside{position:static;min-height:0}}@media(max-width:650px){.reserve-form .form-grid,.reserve-form .form-grid:nth-of-type(3){grid-template-columns:1fr}}</style>
    """,
        halls=halls,
        photographers=photographers,
        equipment=equipment,
        equipment_picker=Markup(
            render_template_string(equipment_picker_template(), equipment=equipment)
        ),
        today=date.today().isoformat(),
    )


@app.route("/schedule")
def hall_schedule():
    raw_date = request.args.get("date", date.today().isoformat())
    try:
        selected_date = date.fromisoformat(raw_date)
    except ValueError:
        selected_date = date.today()
    halls = fetch_all(
        "SELECT id_zala, nazvanie FROM zal WHERE status = 'доступен' ORDER BY nazvanie"
    )
    bookings = fetch_all(
        """
        SELECT id_zala, vremya_nachala, vremya_okonchaniya, status
        FROM bronirovanie
        WHERE data = %s AND status IN ('ожидает', 'подтверждено')
        ORDER BY vremya_nachala
    """,
        (selected_date,),
    )
    hours = list(range(9, 22))
    schedule_rows = []
    for hall_id, hall_name in halls:
        cells = []
        for hour in hours:
            slot_start = datetime.strptime(f"{hour:02d}:00", "%H:%M").time()
            slot_end = datetime.strptime(f"{hour + 1:02d}:00", "%H:%M").time()
            busy = next(
                (
                    b
                    for b in bookings
                    if b[0] == hall_id and b[1] < slot_end and b[2] > slot_start
                ),
                None,
            )
            cells.append(
                (
                    "busy" if busy else "free",
                    (
                        f"{busy[1].strftime('%H:%M')}–{busy[2].strftime('%H:%M')}"
                        if busy
                        else "Свободно"
                    ),
                )
            )
        schedule_rows.append((hall_name, cells))
    return page(
        "Расписание залов",
        """
        <div class="page-intro"><div class="eyebrow">Планирование съёмок</div><h2>Расписание залов</h2><p>Посмотрите занятость залов по часам и выберите подходящее время для съёмки.</p></div>
        <form method="get" class="date-filter"><label for="schedule-date">Дата съёмки</label><input id="schedule-date" type="date" name="date" value="{{ selected_date }}"><button type="submit">Показать</button></form>
        <div class="schedule-legend"><span><i class="legend-free"></i> Свободно</span><span><i class="legend-busy"></i> Занято</span><small>Показаны интервалы с 09:00 до 22:00</small></div>
        <div class="schedule-wrap"><table class="schedule-table"><thead><tr><th>Зал</th>{% for hour in hours %}<th>{{ "%02d:00"|format(hour) }}</th>{% endfor %}</tr></thead><tbody>
        {% for hall, cells in rows %}<tr><th>{{ hall }}</th>{% for cell in cells %}<td class="{{ cell[0] }}" title="{{ cell[1] }}">{% if cell[0]=='busy' %}<span>Занято</span>{% else %}<span>✓</span>{% endif %}</td>{% endfor %}</tr>{% endfor %}
        </tbody></table></div>
        <p class="schedule-note">Расписание обновляется по данным бронирований. Если интервал свободен, его можно отправить на бронирование — окончательная запись проверяется ещё раз при отправке заявки.</p>
        <a class="button" href="/reserve">Забронировать свободное время&nbsp; ↗</a>
        <style>.date-filter{display:flex;align-items:end;gap:12px;max-width:520px;background:var(--paper);padding:16px;border:1px solid var(--line);border-radius:13px}.date-filter label{margin:0}.date-filter input{max-width:220px;margin:0}.schedule-legend{display:flex;align-items:center;gap:20px;flex-wrap:wrap;margin:22px 0 12px;font-size:11px;color:var(--muted)}.schedule-legend span{display:flex;align-items:center;gap:7px}.schedule-legend i{width:11px;height:11px;border-radius:3px;display:inline-block}.legend-free{background:#e8eee7}.legend-busy{background:#eadbd2}.schedule-wrap{overflow-x:auto;border-radius:14px}.schedule-table{min-width:1050px;text-align:center}.schedule-table th,.schedule-table td{text-align:center;padding:12px 7px}.schedule-table thead th:first-child,.schedule-table tbody th{text-align:left;min-width:130px}.schedule-table td{font-size:10px}.schedule-table td.free{background:#f0f4ee;color:#61745f}.schedule-table td.busy{background:#f2e5dd;color:#9a624d}.schedule-table td span{font-size:10px}.schedule-note{font-size:11px;margin:14px 0 20px}.date-filter button{white-space:nowrap}@media(max-width:600px){.date-filter{align-items:stretch;flex-direction:column}.date-filter input{max-width:none}}</style>
    """,
        selected_date=selected_date.isoformat(),
        hours=hours,
        rows=schedule_rows,
    )


# ==================================================
# ЗАКАЗЫ
# ==================================================


@app.route("/orders")
@admin_required
def orders():
    rows = fetch_all("""
        SELECT o.id_zakaza,
               o.data_sozdaniya,
               z.familiya || ' ' || z.imya,
               zal.nazvanie,
               o.itogovaya_summa,
               o.status
        FROM zakaz o
        JOIN bronirovanie b
            ON b.id_bronirovaniya = o.id_bronirovaniya
        JOIN zakazchik z
            ON z.id_zakazchika = b.id_zakazchika
        JOIN zal
            ON zal.id_zala = b.id_zala
        ORDER BY o.id_zakaza DESC
    """)

    return page(
        "Заказы",
        """
        <h2>Заказы</h2>

        {% if rows %}
        <table>
            <tr>
                <th>Номер</th>
                <th>Дата создания</th>
                <th>Заказчик</th>
                <th>Зал</th>
                <th>Итоговая сумма</th>
                <th>Статус</th>
            </tr>

            {% for r in rows %}
            <tr>
                {% for v in r %}
                    <td>{{ v }}</td>
                {% endfor %}
            </tr>
            {% endfor %}
        </table>
        {% else %}
            <div class="empty">Заказов пока нет.</div>
        {% endif %}
    """,
        rows=rows,
    )


# ==================================================
# ОПЛАТЫ И ВОЗВРАТЫ
# ==================================================


@app.route("/payments", methods=["GET", "POST"])
@admin_required
def payments():
    if request.method == "POST":
        try:
            order_id = int(request.form["order_id"])
            amount = Decimal(request.form["amount"])
            operation = request.form["operation"]
            method = request.form["method"]

            if amount <= 0:
                raise ValueError("Сумма должна быть больше нуля.")

            if operation not in ("оплата", "возврат"):
                raise ValueError("Недопустимый тип операции.")

            if method not in ("наличные", "карта", "онлайн"):
                raise ValueError("Недопустимый способ оплаты.")

            order = fetch_all(
                """
                SELECT itogovaya_summa, id_bronirovaniya
                FROM zakaz
                WHERE id_zakaza = %s
            """,
                (order_id,),
            )

            if not order:
                raise ValueError("Заказ не найден.")

            total = Decimal(str(order[0][0]))
            booking_id = order[0][1]

            completed = fetch_all(
                """
                SELECT COALESCE(SUM(summa), 0)
                FROM oplata
                WHERE id_zakaza = %s
                  AND tip_operacii = 'оплата'
                  AND status = 'выполнена'
            """,
                (order_id,),
            )[0][0]

            refunded = fetch_all(
                """
                SELECT COALESCE(SUM(summa), 0)
                FROM oplata
                WHERE id_zakaza = %s
                  AND tip_operacii = 'возврат'
                  AND status = 'выполнена'
            """,
                (order_id,),
            )[0][0]

            completed = Decimal(str(completed))
            refunded = Decimal(str(refunded))
            balance = completed - refunded

            if operation == "возврат" and amount > balance:
                raise ValueError("Сумма возврата превышает сумму успешных оплат.")

            if operation == "оплата" and balance + amount > total:
                raise ValueError("Сумма оплаты превышает оставшуюся стоимость заказа.")

            execute(
                """
                INSERT INTO oplata
                (
                    id_zakaza,
                    summa,
                    tip_operacii,
                    sposob_oplaty,
                    status
                )
                VALUES (%s, %s, %s, %s, 'выполнена')
            """,
                (order_id, amount, operation, method),
            )

            if operation == "оплата":
                new_balance = balance + amount
            else:
                new_balance = balance - amount

            if new_balance >= total:
                new_status = "оплачен"
            elif new_balance > 0:
                new_status = "частично оплачен"
            else:
                new_status = "создан"

            execute(
                """
                UPDATE zakaz
                SET status = %s
                WHERE id_zakaza = %s
            """,
                (new_status, order_id),
            )

            if operation == "оплата" and new_balance >= total * Decimal("0.30"):
                execute(
                    """
                    UPDATE bronirovanie
                    SET status = 'подтверждено'
                    WHERE id_bronirovaniya = %s
                      AND status = 'ожидает'
                """,
                    (booking_id,),
                )

            flash("Операция успешно зарегистрирована.")

        except Exception as e:
            flash(str(e))

        return redirect(url_for("payments"))

    order_list = fetch_all("""
        SELECT id_zakaza, itogovaya_summa, status
        FROM zakaz
        ORDER BY id_zakaza DESC
    """)

    payment_rows = fetch_all("""
        SELECT id_oplaty,
               id_zakaza,
               data_vremya,
               summa,
               tip_operacii,
               sposob_oplaty,
               status
        FROM oplata
        ORDER BY data_vremya DESC
    """)

    return page(
        "Оплаты",
        """
        <h2>Оплаты и возвраты</h2>

        <form method="post" class="form-panel">
            <label>Заказ</label>
            <select name="order_id" required>
                {% for o in orders %}
                    <option value="{{ o[0] }}">
                        №{{ o[0] }} — {{ o[1] }} руб. ({{ o[2] }})
                    </option>
                {% endfor %}
            </select>

            <label>Сумма операции</label>
            <input type="number" name="amount"
                   min="0.01" step="0.01" required>

            <label>Тип операции</label>
            <select name="operation" required>
                <option value="оплата">Оплата</option>
                <option value="возврат">Возврат</option>
            </select>

            <label>Способ оплаты</label>
            <select name="method" required>
                <option value="наличные">Наличные</option>
                <option value="карта">Карта</option>
                <option value="онлайн">Онлайн</option>
            </select>

            <br><br>
            <button type="submit">Сохранить операцию</button>
        </form>

        <h3>История операций</h3>

        {% if payments %}
        <table>
            <tr>
                <th>Номер</th>
                <th>Заказ</th>
                <th>Дата</th>
                <th>Сумма</th>
                <th>Операция</th>
                <th>Способ</th>
                <th>Статус</th>
            </tr>

            {% for p in payments %}
            <tr>
                {% for v in p %}
                    <td>{{ v }}</td>
                {% endfor %}
            </tr>
            {% endfor %}
        </table>
        {% else %}
            <div class="empty">Операций пока нет.</div>
        {% endif %}
    """,
        orders=order_list,
        payments=payment_rows,
    )


# ==================================================
# ГРАФИК ФОТОГРАФОВ
# ==================================================


@app.route("/availability")
@admin_required
def availability():
    rows = fetch_all("""
        SELECT z.familiya || ' ' || z.imya,
               g.data,
               g.vremya_nachala,
               g.vremya_okonchaniya,
               g.status_dostupnosti
        FROM grafik_fotografa g
        JOIN fotograf f
            ON f.id_fotografa = g.id_fotografa
        JOIN zakazchik z
            ON z.id_zakazchika = f.id_zakazchika
        ORDER BY g.data, g.vremya_nachala
    """)

    return page(
        "График фотографов",
        """
        <h2>График доступности фотографов</h2>

        {% if rows %}
        <table>
            <tr>
                <th>Фотограф</th>
                <th>Дата</th>
                <th>Начало</th>
                <th>Окончание</th>
                <th>Статус доступности</th>
            </tr>

            {% for r in rows %}
            <tr>
                {% for v in r %}
                    <td>{{ v }}</td>
                {% endfor %}
            </tr>
            {% endfor %}
        </table>
        {% else %}
            <div class="empty">
                Данные о доступности пока отсутствуют.
            </div>
        {% endif %}
    """,
        rows=rows,
    )


# ==================================================
# ОТЧЁТЫ
# ==================================================


@app.route("/reports")
@admin_required
def reports():
    income = fetch_all("""
        SELECT COALESCE(SUM(
            CASE
                WHEN tip_operacii = 'оплата' THEN summa
                WHEN tip_operacii = 'возврат' THEN -summa
                ELSE 0
            END
        ), 0)
        FROM oplata
        WHERE status = 'выполнена'
    """)[0][0]

    booking_count = fetch_all("""
        SELECT COUNT(*)
        FROM bronirovanie
    """)[0][0]

    active_bookings = fetch_all("""
        SELECT COUNT(*)
        FROM bronirovanie
        WHERE status IN ('ожидает', 'подтверждено')
    """)[0][0]

    order_count = fetch_all("""
        SELECT COUNT(*)
        FROM zakaz
    """)[0][0]

    return page(
        "Отчёты",
        """
        <h2>Отчёты фотостудии</h2>
        <p>Основные показатели работы фотостудии.</p>

        <div class="stats-grid">
        <div class="stat-card">
            <p>Общая сумма поступлений</p>
            <div class="stat-number">{{ income }} руб.</div>
        </div>

        <div class="stat-card">
            <p>Всего бронирований</p>
            <div class="stat-number">{{ booking_count }}</div>
        </div>

        <div class="stat-card">
            <p>Активные бронирования</p>
            <div class="stat-number">{{ active_bookings }}</div>
        </div>

        <div class="stat-card">
            <p>Всего заказов</p>
            <div class="stat-number">{{ order_count }}</div>
        </div>
        </div>
    """,
        income=income,
        booking_count=booking_count,
        active_bookings=active_bookings,
        order_count=order_count,
    )


# ==================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ==================================================

if __name__ == "__main__":
    app.run(debug=True)
