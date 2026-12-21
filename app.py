# app.py - Parliament of Zimbabwe | Committee Rooms Booking System
# Run: python app.py  -> Open http://localhost:8000
# Admin: admin / parliament2026  (can change inside)
import json, os, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import date

DATA_FILE = "parliament_data.json"

# --- ROOMS ---
ROOMS = []
for i in range(1, 16):
    ROOMS.append({"id": f"CR{i}", "name": f"Committee Room {i}", "type": "Committee", "capacity": 50})
ROOMS.append({"id": "SCR1", "name": "Special Committee Room 1", "type": "Special", "capacity": 80})
ROOMS.append({"id": "SCR2", "name": "Special Committee Room 2", "type": "Special", "capacity": 80})
ROOMS.append({"id": "MPH", "name": "Multi-Purpose Hall", "type": "Hall", "capacity": 300})

# --- STORAGE ---
def load():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f: return json.load(f)
        except: pass
    return {"bookings": [], "status": {}, "password": "parliament2026"}

def save(data):
    with open(DATA_FILE, "w") as f: json.dump(data, f, indent=2)

DB = load()

def get_status(room_name, d, session):
    if room_name in DB["status"]:
        return DB["status"][room_name]
    for b in DB["bookings"]:
        if b["room"] == room_name and b["date"] == d and b["session"] == session and b["status"] != "Cancelled":
            return "Booked"
    return "Available"

# --- HTML TEMPLATE ---
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#F3F0E6;color:#111}
.topbar{background:#111;color:#fff;padding:8px 16px;display:flex;justify-content:space-between;font-size:12px}
.topbar b{color:#FFD200}
.header-in{background:#fff;padding:14px 16px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.logo{width:62px;height:62px;border-radius:50%;background:conic-gradient(#006400 0 25%,#FFD200 0 50%,#DE2010 0 75%,#111 0 100%);display:grid;place-items:center;border:3px solid #C9A227}
.logo-in{width:50px;height:50px;background:#fff;border-radius:50%;display:grid;place-items:center;font-size:26px}
h1{font-family:Georgia,serif;font-size:24px;color:#006400;line-height:1.1} h1 span{color:#DE2010}
.sub{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#666;font-weight:700}
.flag{display:flex;height:6px;margin-top:8px;border-radius:99px;overflow:hidden}
.flag div{flex:1}.flag div:nth-child(1){background:#006400}.flag div:nth-child(2){background:#FFD200}.flag div:nth-child(3){background:#DE2010}.flag div:nth-child(4){background:#111}.flag div:nth-child(5){background:#fff;border:1px solid #ddd}
.wrap{max-width:1150px;margin:auto;padding:16px}
.card{background:#fff;border-radius:18px;padding:18px;box-shadow:0 8px 25px rgba(0,0,0,.07);margin-bottom:16px;border-top:5px solid #006400}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:750px){.grid2{grid-template-columns:1fr}}
label{font-size:12px;font-weight:800;text-transform:uppercase}
input,select{width:100%;padding:12px;border:2px solid #E8E3D1;border-radius:12px;margin:6px 0 12px;font-size:15px}
.btn{border:none;padding:13px 18px;border-radius:12px;font-weight:800;cursor:pointer;width:100%;font-size:15px;text-decoration:none;display:block;text-align:center}
.btn-green{background:#006400;color:#fff}.btn-gold{background:#FFD200;color:#111}.btn-red{background:#DE2010;color:#fff}.btn-black{background:#111;color:#fff}
.btn-small{padding:8px 12px;width:auto;font-size:13px;display:inline-block}
.pill{display:inline-block;padding:5px 10px;border-radius:99px;font-size:12px;font-weight:800}
.available{background:#E6F7EA;color:#006400}.booked{background:#FDECEA;color:#DE2010}.notworking{background:#111;color:#fff}
.rooms{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.room{border:2px solid #eee;border-radius:16px;padding:14px;position:relative}
.room:before{content:"";position:absolute;left:0;top:0;bottom:0;width:6px;background:#006400}
.room.special:before{background:#DE2010}.room.hall:before{background:#FFD200}
.badge{font-size:11px;background:#111;color:#FFD200;padding:4px 8px;border-radius:99px}
table{width:100%;border-collapse:collapse;font-size:13px} th{text-align:left;background:#111;color:#FFD200;padding:10px} td{padding:10px;border-bottom:1px solid #eee}
.stat{display:flex;gap:12px;flex-wrap:wrap}.stat div{flex:1;min-width:130px;background:#111;color:#fff;border-radius:14px;padding:14px}.stat div:nth-child(2){background:#006400}.stat div:nth-child(3){background:#DE2010}.stat div:nth-child(4){background:#FFD200;color:#111}.stat b{font-size:26px;display:block}
.msg{padding:12px;border-radius:12px;background:#E6F7EA;color:#006400;font-weight:700;margin-bottom:12px;text-align:center}
.err{background:#FDECEA;color:#DE2010}
"""

def page(title, body, is_admin=False):
    login_btn = '<a href="/admin" class="btn btn-black btn-small" style="width:auto">🔐 Admin Login</a>' if not is_admin else '<a href="/logout" class="btn btn-red btn-small" style="width:auto">Logout</a> <a href="/admin" class="btn btn-gold btn-small" style="width:auto">⚙️ Admin Panel</a>'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{CSS}</style></head><body>
<div class="topbar"><span>🇿🇼 REPUBLIC OF ZIMBABWE</span><span><b>PARLIAMENT</b> • COMMITTEE ROOMS</span></div>
<div class="header-in"><div class="logo"><div class="logo-in">🏛️</div></div>
<div style="flex:1"><h1>PARLIAMENT <span>OF ZIMBABWE</span></h1><div class="sub">Committee Rooms • Booking System</div><div class="flag"><div></div><div></div><div></div><div></div><div></div></div></div>
<div>{login_btn}</div></div>
<div class="wrap">{body}</div></body></html>"""

def home_page(msg="", selected_date=None, selected_session="Morning", filter_val="All"):
    d = selected_date or str(date.today())
    # Stats
    av = bk = nw = 0
    for r in ROOMS:
        s = get_status(r["name"], d, selected_session)
        if s == "Available": av += 1
        elif s == "Booked": bk += 1
        else: nw += 1

    rooms_html = ""
    for r in ROOMS:
        s = get_status(r["name"], d, selected_session)
        if filter_val != "All":
            if filter_val == "Not Working" and "Not" not in s and "Maintenance" not in s: continue
            if filter_val in ["Available", "Booked"] and s != filter_val: continue
        cls = "available" if s == "Available" else "booked" if s == "Booked" else "notworking"
        icon = "🏟️" if r["type"] == "Hall" else "⭐" if r["type"] == "Special" else "🏛️"
        extra = f'<form method="POST" action="/book" style="margin-top:10px"><input type="hidden" name="room" value="{r["name"]}"><input type="hidden" name="date" value="{d}"><input type="hidden" name="session" value="{selected_session}"><input name="name" placeholder="Your Name / Dept" required style="margin-bottom:6px"><input name="purpose" placeholder="Purpose" required><button class="btn btn-green btn-small">Book This Room</button></form>' if s == "Available" else f'<p style="font-size:12px;color:#888;margin-top:8px">{s}</p>'
        rooms_html += f'<div class="room {"special" if r["type"]=="Special" else "hall" if r["type"]=="Hall" else ""}"><span class="badge">{icon} {r["type"].upper()}</span><h3 style="margin-top:8px">{r["name"]}</h3><p>Capacity: {r["capacity"]} • {d} • {selected_session}</p><span class="pill {cls}">{"🟢" if s=="Available" else "🔴" if s=="Booked" else "⚫"} {s}</span>{extra}</div>'

    rows = ""
    for b in [x for x in DB["bookings"] if x["date"] == d]:
        rows += f'<tr><td><b>{b["room"]}</b></td><td>{b["date"]}</td><td>{b["session"]}</td><td>{b["name"]}</td><td><span class="pill booked">{b["status"]}</span></td></tr>'
    if not rows: rows = '<tr><td colspan="5">No bookings for this date — all rooms free!</td></tr>'

    msg_html = f'<div class="msg">{msg}</div>' if msg else ""
    return page("Parliament Booking", f"""
    {msg_html}
    <div class="card"><h2>📅 Check Availability</h2>
    <form method="GET" action="/" class="grid2">
    <div><label>Date</label><input type="date" name="date" value="{d}"><label>Session</label>
    <select name="session"><option {"selected" if selected_session=="Morning" else ""}>Morning</option><option {"selected" if selected_session=="Afternoon" else ""}>Afternoon</option><option {"selected" if selected_session=="Weekend" else ""}>Weekend</option><option {"selected" if selected_session=="Full Day" else ""}>Full Day</option></select></div>
    <div><label>Filter</label><select name="filter"><option {"selected" if filter_val=="All" else ""}>All</option><option {"selected" if filter_val=="Available" else ""}>Available</option><option {"selected" if filter_val=="Booked" else ""}>Booked</option><option {"selected" if filter_val=="Not Working" else ""}>Not Working</option></select><br><button class="btn btn-green">🔍 Check Availability</button></div>
    </form><p style="font-size:12px;color:#666;margin-top:8px">Morning = 08:00-12:30 | Afternoon = 13:30-17:00 | Weekend = Sat/Sun Full Day</p>
    <div class="stat" style="margin-top:14px"><div><b>{av}</b>Available</div><div><b>{bk}</b>Booked</div><div><b>{nw}</b>Not Working</div><div><b>{len(ROOMS)}</b>Total Rooms</div></div></div>
    <div class="card"><h2>🏛️ All Committee Rooms (18)</h2><div style="height:12px"></div><div class="rooms">{rooms_html}</div></div>
    <div class="card"><h2>📋 Bookings for {d}</h2><table><tr><th>Room</th><th>Date</th><th>Session</th><th>Booked By</th><th>Status</th></tr>{rows}</table></div>
    """)

def login_page(err=""):
    return page("Admin Login", f"""
    <div class="card" style="max-width:420px;margin:30px auto"><h2 style="text-align:center">🔐 Admin Login</h2>
    <p style="text-align:center;font-size:13px;color:#666;margin:8px 0">Parliament Staff Only</p>
    {'<div class="msg err">'+err+'</div>' if err else ''}
    <form method="POST" action="/login"><label>Username</label><input name="username" value="admin"><label>Password</label><input name="password" type="password" placeholder="parliament2026"><button class="btn btn-green">Login to Admin Panel</button></form>
    <a href="/" class="btn btn-gold" style="margin-top:10px">← Back to Booking</a></div>""")

def admin_page(msg="", err=""):
    rows = ""
    for i, b in enumerate(DB["bookings"]):
        rows += f'<tr><td>{b["room"]}</td><td>{b["date"]}</td><td>{b["session"]}</td><td>{b["name"]}</td><td>{b["purpose"]}</td><td><a href="/delete?id={i}" class="btn btn-red btn-small">Cancel</a></td></tr>'
    if not rows: rows = '<tr><td colspan="6">No bookings yet</td></tr>'
    opts = "".join([f'<option>{r["name"]}</option>' for r in ROOMS])
    msg_html = f'<div class="msg">{msg}</div>' if msg else ""
    err_html = f'<div class="msg err">{err}</div>' if err else ""
    return page("Admin Panel", f"""
    {msg_html}{err_html}
    <div class="card"><h2>⚙️ Admin Panel</h2><p>Welcome, <b>Admin</b> | Manage rooms, bookings & password.</p></div>
    <div class="grid2">
    <div class="card"><h3>🔑 Change Password</h3><form method="POST" action="/change-password"><label>Current Password</label><input name="old" type="password" required><label>New Password</label><input name="new" type="password" required><button class="btn btn-gold">Change Password</button></form></div>
    <div class="card"><h3>🛠️ Set Room Status</h3><form method="POST" action="/set-status"><label>Select Room</label><select name="room">{opts}</select><label>Set Status</label><select name="status"><option>Available</option><option>Not Working</option><option>Under Maintenance</option></select><label>Reason</label><input name="reason" placeholder="e.g. Aircon broken"><button class="btn btn-red">Update Room Status</button></form></div>
    </div>
    <div class="card"><h2>📋 All Bookings</h2><table><tr><th>Room</th><th>Date</th><th>Session</th><th>By</th><th>Purpose</th><th>Action</th></tr>{rows}</table><br><a href="/" class="btn btn-black">← Back to Public View</a></div>
    """, is_admin=True)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(parsed.query)
        cookie = self.headers.get("Cookie", "")
        logged = "admin=1" in cookie
        if parsed.path == "/":
            self.send_html(home_page(selected_date=q.get("date", [None])[0], selected_session=q.get("session", ["Morning"])[0], filter_val=q.get("filter", ["All"])[0]))
        elif parsed.path == "/admin":
            self.send_html(admin_page() if logged else login_page())
        elif parsed.path == "/logout":
            self.send_response(302); self.send_header("Set-Cookie", "admin=; Path=/; Max-Age=0"); self.send_header("Location", "/"); self.end_headers()
        elif parsed.path == "/delete":
            if logged:
                try:
                    idx = int(q.get("id", [0])[0]); DB["bookings"].pop(idx); save(DB)
                except: pass
            self.redirect("/admin")
        else:
            self.send_html(home_page())
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = urllib.parse.parse_qs(self.rfile.read(length).decode())
        get = lambda k: data.get(k, [""])[0]
        cookie = self.headers.get("Cookie", "")
        logged = "admin=1" in cookie
        if self.path == "/login":
            if get("username") == "admin" and get("password") == DB["password"]:
                self.send_response(302); self.send_header("Set-Cookie", "admin=1; Path=/"); self.send_header("Location", "/admin"); self.end_headers()
            else:
                self.send_html(login_page("❌ Wrong username or password"))
        elif self.path == "/book":
            room, d, sess, name, purp = get("room"), get("date"), get("session"), get("name"), get("purpose")
            if get_status(room, d, sess) != "Available":
                self.send_html(home_page(msg=f"❌ Sorry, {room} is {get_status(room,d,sess)} for {d} {sess}", selected_date=d, selected_session=sess))
            else:
                DB["bookings"].append({"room": room, "date": d, "session": sess, "name": name, "purpose": purp, "status": "Booked"}); save(DB)
                self.send_html(home_page(msg=f"✅ BOOKED! {room} on {d} - {sess} by {name}", selected_date=d, selected_session=sess))
        elif self.path == "/change-password":
            if not logged: self.redirect("/admin"); return
            if get("old") != DB["password"]:
                self.send_html(admin_page(err="❌ Current password wrong"))
            elif len(get("new")) < 6:
                self.send_html(admin_page(err="New password must be 6+ characters"))
            else:
                DB["password"] = get("new"); save(DB); self.send_html(admin_page(msg="✅ Password changed successfully!"))
        elif self.path == "/set-status":
            if not logged: self.redirect("/admin"); return
            room, st, reason = get("room"), get("status"), get("reason")
            if st == "Available": DB["status"].pop(room, None)
            else: DB["status"][room] = st + (f" - {reason}" if reason else "")
            save(DB); self.send_html(admin_page(msg=f"✅ Updated: {room} = {st}"))
        else: self.redirect("/")
    def send_html(self, html):
        b = html.encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def redirect(self, loc):
        self.send_response(302); self.send_header("Location", loc); self.end_headers()
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("="*55)
    print("🇿🇼 PARLIAMENT OF ZIMBABWE - Booking System")
    print("Open: http://localhost:8000")
    print("Admin: admin / parliament2026")
    print("="*55)
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()