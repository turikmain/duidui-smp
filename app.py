
from flask import Flask, request, redirect, session, render_template_string
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "duidui-private-change-this-key"

def db():
    return sqlite3.connect("users.db")

with db() as con:
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nick TEXT UNIQUE, password TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nick TEXT, role TEXT, reason TEXT)""")

PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DUIDUI SMP</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;min-height:100vh;color:white;font-family:Arial;
 background:linear-gradient(160deg,#07172f,#101044,#160b35);
 overflow-x:hidden;
}
.snow{
 position:fixed;inset:0;pointer-events:none;z-index:0;
 background-image:
 radial-gradient(3px 3px at 20px 30px,#fff,transparent),
 radial-gradient(2px 2px at 80px 120px,#bdeaff,transparent),
 radial-gradient(3px 3px at 150px 70px,#fff,transparent);
 background-size:180px 180px;
 animation:fall 9s linear infinite;
}
@keyframes fall{to{background-position:0 540px}}
header{
 text-align:center;padding:35px 10px 15px;
 font-size:32px;font-weight:900;color:#fff;
 text-shadow:0 0 20px #54aaff,0 0 35px #8b43ff;
}
header span{color:#b78aff}
.subtitle{text-align:center;color:#b9d8ff;margin-bottom:25px}
.panel{
 position:relative;z-index:1;width:90%;max-width:390px;
 margin:20px auto;padding:25px;
 background:rgba(9,19,54,.82);
 border:1px solid #69aaff;border-radius:20px;
 box-shadow:0 0 30px #315cff55, inset 0 0 25px #4c65ff22;
 backdrop-filter:blur(10px);
}
h2{text-align:center;margin-top:0}
input,select,textarea{
 width:100%;padding:14px;margin:9px 0;
 border:1px solid #526db7;border-radius:10px;
 background:#101b3b;color:white;font-size:15px;
}
input::placeholder,textarea::placeholder{color:#a8b8e8}
button{
 width:100%;padding:14px;margin-top:10px;
 border:0;border-radius:10px;color:white;
 background:linear-gradient(90deg,#315dff,#9b35ff);
 font-weight:bold;font-size:16px;
 box-shadow:0 0 18px #654bff88;
}
button:active{transform:scale(.98)}
a{color:#c5a6ff}
.register{text-align:center;margin-top:20px;color:#d8dfff}
.features{
 position:relative;z-index:1;display:flex;flex-wrap:wrap;
 justify-content:center;gap:12px;margin:25px auto;
 max-width:600px;padding:0 12px;
}
.feature{
 background:#101d40;border:1px solid #344c91;
 border-radius:12px;padding:15px;text-align:center;
 flex:1 1 130px;color:#dceaff;
}
footer{text-align:center;padding:25px;color:#9fb4e8}
</style>
</head>
<body>
<div class="snow"></div>
<header>❄ DUIDUI <span>SMP</span> ❄</header>
<div class="subtitle">Твой мир. Твои правила. Твоя команда.</div>

<div class="panel">
{% if not session.get('nick') %}
<h2>{{ heading }}</h2>
<form method="post" action="{{ '/register' if heading == 'Регистрация' else '/login' }}">
<input name="nick" placeholder="Ник Minecraft" required maxlength="32">
<input name="password" type="password" placeholder="Пароль сайта" required minlength="8">
<button>{{ heading }}</button>
</form>
{% if heading == 'Регистрация' %}
<div class="register">Уже есть аккаунт? <a href="/">Войти</a></div>
{% else %}
<div class="register">Нет аккаунта?<br><a href="/register">Регистрация</a></div>
{% endif %}
{% else %}
<h2>Привет, {{ session.nick }}! ❄</h2>
<p style="text-align:center">Выбери должность и подай заявку</p>
<form action="/apply" method="post">
<select name="role">
<option>Модератор</option>
<option>Администратор</option>
</select>
<textarea name="reason" placeholder="Почему мы должны выбрать тебя?" required></textarea>
<button>Отправить заявку</button>
</form>
<div class="register"><a href="/logout">Выйти</a></div>
{% endif %}
</div>

<div class="features">
<div class="feature">❄<br>Зимняя атмосфера</div>
<div class="feature">⚔<br>Честная игра</div>
<div class="feature">👑<br>Команда сервера</div>
</div>
<footer>❄ DUIDUI SMP — Увидимся в игре! ❄</footer>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE, heading="Вход")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        nick=request.form["nick"].strip()
        password=request.form["password"]
        if len(password)<8:
            return "Пароль минимум 8 символов. <a href='/register'>Назад</a>"
        try:
            with db() as con:
                con.execute("INSERT INTO users(nick,password) VALUES(?,?)",
                    (nick,generate_password_hash(password)))
            return redirect("/")
        except sqlite3.IntegrityError:
            return "Этот ник уже зарегистрирован. <a href='/register'>Назад</a>"
    return render_template_string(PAGE,heading="Регистрация")

@app.route("/login",methods=["POST"])
def login():
    nick=request.form["nick"].strip()
    password=request.form["password"]
    with db() as con:
        user=con.execute("SELECT password FROM users WHERE nick=?",(nick,)).fetchone()
    if user and check_password_hash(user[0],password):
        session["nick"]=nick
        return redirect("/")
    return "Неверный ник или пароль. <a href='/'>Назад</a>"

@app.route("/apply",methods=["POST"])
def apply():
    if not session.get("nick"):
        return redirect("/")
    with db() as con:
        con.execute("INSERT INTO applications(nick,role,reason) VALUES(?,?,?)",
            (session["nick"],request.form["role"],request.form["reason"]))
    return "Заявка отправлена! <a href='/'>На главную</a>"

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="127.0.0.1",port=8085)
