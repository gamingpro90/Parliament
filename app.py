#  - Parliament of Zimbabwe | Booking System FINAL v3
# Run: python app.py -> http://localhost:8000
# Admin login is set in parliament_data.json - password never displayed on site
import json, os, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import date

DATA_FILE = "parliament_data.json"

# --- ROOMS: 20 Total ---
ROOMS = []
for i in range(1, 16):
    ROOMS.append({"id": f"CR{i}", "name": f"Committee Room {i}", "type": "Committee", "capacity": 50})
ROOMS.append({"id": "SCR1", "name": "Special Committee Room 1", "type": "Special", "capacity": 80})
ROOMS.append({"id": "SCR2", "name": "Special Committee Room 2", "type": "Special", "capacity": 80})
ROOMS.append({"id": "MPH", "name": "Multi-Purpose Hall", "type": "Hall", "capacity": 300})
ROOMS.append({"id": "BR412", "name": "Board Room 412", "type": "Board", "capacity": 20})
ROOMS.append({"id": "BR457", "name": "Board Room 457", "type": "Board", "capacity": 20})

def load():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                d = json.load(f)
                d.setdefault("bookings", []); d.setdefault("status", {})
                d.setdefault("password", "parliament2026"); d.setdefault("events", [])
                return d
        except: pass
    return {"bookings": [], "status": {}, "password": "parliament2026", "events": []}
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

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#F3F0E6;color:#111;font-size:14px}
.topbar{background:#111;color:#fff;padding:7px 10px;display:flex;justify-content:space-between;font-size:11px}
.topbar b{color:#FFD200}
.header-in{background:#fff;padding:10px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.logo{width:48px;height:48px;border-radius:50%;background:conic-gradient(#006400 0 25%,#FFD200 0 50%,#DE2010 0 75%,#111 0 100%);display:grid;place-items:center;border:3px solid #C9A227;flex-shrink:0}
.logo-in{width:38px;height:38px;background:#fff;border-radius:50%;display:grid;place-items:center;font-size:20px}
h1{font-family:Georgia,serif;font-size:19px;color:#006400;line-height:1.1} h1 span{color:#DE2010}
.sub{font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:#666;font-weight:700}
.flag{display:flex;height:5px;margin-top:6px;border-radius:99px;overflow:hidden}
.flag div{flex:1}.flag div:nth-child(1){background:#006400}.flag div:nth-child(2){background:#FFD200}.flag div:nth-child(3){background:#DE2010}.flag div:nth-child(4){background:#111}.flag div:nth-child(5){background:#fff;border:1px solid #ddd}
.wrap{max-width:1150px;margin:auto;padding:10px}
.card{background:#fff;border-radius:14px;padding:12px;box-shadow:0 4px 15px rgba(0,0,0,.06);margin-bottom:12px;border-top:4px solid #006400}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media(max-width:600px){.grid2{grid-template-columns:1fr}}
label{font-size:11px;font-weight:800;text-transform:uppercase}
input,select,textarea{width:100%;padding:10px;border:2px solid #E8E3D1;border-radius:10px;margin:5px 0 10px;font-size:14px;font-family:Arial}
.btn{border:none;padding:11px 14px;border-radius:10px;font-weight:800;cursor:pointer;width:100%;font-size:14px;text-decoration:none;display:block;text-align:center}
.btn-green{background:#006400;color:#fff}.btn-gold{background:#FFD200;color:#111}.btn-red{background:#DE2010;color:#fff}.btn-black{background:#111;color:#fff}
.btn-small{padding:6px 8px;width:auto;font-size:11px;display:inline-block}
.pill{display:inline-block;padding:4px 7px;border-radius:99px;font-size:11px;font-weight:800}
.available{background:#E6F7EA;color:#006400}.booked{background:#FDECEA;color:#DE2010}.notworking{background:#111;color:#fff}
.rooms{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
@media(max-width:600px){.rooms{grid-template-columns:repeat(3,1fr);gap:6px}}
@media(max-width:380px){.rooms{grid-template-columns:repeat(3,1fr);gap:5px}}
.room{border:2px solid #eee;border-radius:12px;padding:8px;position:relative;overflow:hidden}
.room:before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:#006400}
.room.special:before{background:#DE2010}.room.hall:before{background:#FFD200}.room.board:before{background:#006400}
.room h3{font-size:12px;line-height:1.2;margin-top:5px}
.room p{font-size:10px;color:#555;margin:3px 0}
.badge{font-size:9px;background:#111;color:#FFD200;padding:3px 6px;border-radius:99px;display:inline-block}
table{width:100%;border-collapse:collapse;font-size:12px} th{text-align:left;background:#111;color:#FFD200;padding:8px 5px;font-size:11px} td{padding:8px 5px;border-bottom:1px solid #eee}
.stat{display:flex;gap:8px;flex-wrap:wrap}.stat div{flex:1;min-width:70px;background:#111;color:#fff;border-radius:12px;padding:10px;text-align:center}.stat div:nth-child(2){background:#006400}.stat div:nth-child(3){background:#DE2010}.stat div:nth-child(4){background:#FFD200;color:#111}.stat b{font-size:20px;display:block}
.msg{padding:11px;border-radius:10px;background:#E6F7EA;color:#006400;font-weight:700;margin-bottom:10px;text-align:center;font-size:13px}
.err{background:#FDECEA;color:#DE2010}
.success{background:#D4EDDA;color:#155724;border:2px solid #006400}
.events{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
@media(max-width:600px){.events{grid-template-columns:1fr}}
.event{border:2px solid #E8E3D1;border-radius:12px;overflow:hidden;background:#fff}
.event-top{background:#006400;color:#fff;padding:8px;display:flex;gap:8px;align-items:center}
.event-top.gold{background:#FFD200;color:#111}.event-top.red{background:#DE2010;color:#fff}
.event-date{background:#fff;color:#111;border-radius:10px;padding:6px 7px;text-align:center;min-width:48px}
.event-date b{font-size:18px;display:block;line-height:1}.event-date span{font-size:10px;font-weight:800}
.event-body{padding:10px}.event-body h3{font-size:13px;margin-bottom:3px}.event-body p{font-size:11px;color:#555}
.countdown{background:#111;color:#FFD200;font-size:11px;font-weight:800;padding:4px 8px;border-radius:99px;display:inline-block;margin-top:6px}
"""

def page(title, body, is_admin=False, msg="", msg_type=""):
    login_btn = '<a href="/admin" class="btn btn-black btn-small" style="width:auto">🔐 Admin</a>' if not is_admin else '<a href="/logout" class="btn btn-red btn-small" style="width:auto">Logout</a> <a href="/admin" class="btn btn-gold btn-small" style="width:auto">⚙️ Admin</a>'
    msg_html = ""
    if msg:
        cls = "msg success" if msg_type=="success" else "msg err" if msg_type=="error" else "msg"
        msg_html = f'<div class="{cls}">{msg}</div>'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{CSS}</style></head><body>
<div class="topbar"><span>🇿🇼 REPUBLIC OF ZIMBABWE</span><span><b>PARLIAMENT</b> • COMMITTEE ROOMS</span></div>
<div class="header-in"><div class="logo"><div class="logo-in">🏛️</div></div>
<div style="flex:1"><h1>PARLIAMENT <span>OF ZIMBABWE</span></h1><div class="sub">Committee Rooms • Booking</div><div class="flag"><div></div><div></div><div></div><div></div><div></div></div></div>
<div>{login_btn}</div></div>
<div class="wrap">{msg_html}{body}</div></body></html>"""

def events_html(show_delete=False):
    today = str(date.today())
    evs = sorted([e for e in DB["events"] if e["date"] >= today], key=lambda x: x["date"])
    if not evs:
        return '<p style="color:#888;font-size:13px">No upcoming events.</p>'
    out = ""
    for e in evs:
        orig_idx = DB["events"].index(e)
        try:
            y,m,d = map(int, e["date"].split("-"))
            from datetime import date as _d
            dt = _d(y,m,d); day = dt.strftime("%d"); mon = dt.strftime("%b").upper()
            days_left = (dt - _d.today()).days
            cd = "📍 TODAY" if days_left==0 else f"⏳ In {days_left} day{'s' if days_left!=1 else ''}"
        except: day,mon,cd = "--","---",""
        color = "gold" if e.get("category")=="Hearing" else "red" if e.get("category")=="Special Session" else ""
        del_btn = f' <a href="/delete-event?id={orig_idx}" class="btn btn-red btn-small" onclick="return confirm(\'Delete event?\')">Delete</a>' if show_delete else ""
        out += f"""<div class="event"><div class="event-top {color}"><div class="event-date"><b>{day}</b><span>{mon}</span></div>
        <div><b style="font-size:12px">{e.get("category","General")}</b><br><span style="font-size:11px">{e.get("session","Morning")} • {e.get("room","")}</span></div></div>
        <div class="event-body"><h3>{e["title"]}</h3><p>{e.get("desc","")}</p><p style="margin-top:5px">📍 {e.get("room","")} • 🕐 {e.get("time","")}</p>
        <span class="countdown">{cd}</span> {del_btn}</div></div>"""
    return f'<div class="events">{out}</div>'

def home_page(msg="", msg_type="", selected_date=None, selected_session="Morning", filter_val="All"):
    d = selected_date or str(date.today())
    av=bk=nw=0
    for r in ROOMS:
        s = get_status(r["name"], d, selected_session)
        if s=="Available": av+=1
        elif s=="Booked": bk+=1
        else: nw+=1
    rooms_html=""
    for r in ROOMS:
        s = get_status(r["name"], d, selected_session)
        if filter_val!="All":
            if filter_val=="Not Working" and "Not" not in s and "Maintenance" not in s: continue
            if filter_val in ["Available","Booked"] and s!=filter_val: continue
        cls = "available" if s=="Available" else "booked" if s=="Booked" else "notworking"
        icon = "🏟️" if r["type"]=="Hall" else "⭐" if r["type"]=="Special" else "🏢" if r["type"]=="Board" else "🏛️"
        short = r["name"].replace("Committee Room ","CR ").replace("Special Committee Room ","SCR ").replace("Multi-Purpose Hall","Multi Hall").replace("Board Room ","Board ")
        extra = f'<form method="POST" action="/book" style="margin-top:6px"><input type="hidden" name="room" value="{r["name"]}"><input type="hidden" name="date" value="{d}"><input type="hidden" name="session" value="{selected_session}"><input name="dept" placeholder="Department" required style="padding:7px;font-size:12px;margin-bottom:5px"><input name="time" placeholder="Time e.g. 09:00-11:00" required style="padding:7px;font-size:12px;margin-bottom:5px"><input name="event" placeholder="Event e.g. Budget Hearing" required style="padding:7px;font-size:12px;margin-bottom:5px"><button class="btn btn-green btn-small" style="width:100%">Book</button></form>' if s=="Available" else f'<p style="font-size:10px;color:#888;margin-top:5px">{s}</p>'
        rooms_html += f'<div class="room {"special" if r["type"]=="Special" else "hall" if r["type"]=="Hall" else "board" if r["type"]=="Board" else ""}"><span class="badge">{icon} {r["type"].upper()}</span><h3>{short}</h3><p>{r["capacity"]} pax • {selected_session}</p><span class="pill {cls}">{"🟢" if s=="Available" else "🔴" if s=="Booked" else "⚫"} {s}</span>{extra}</div>'
    rows=""
    for i,b in enumerate(DB["bookings"]):
        if b["date"]==d:
            rows+=f'<tr><td><b>{b["room"].replace("Committee Room ","CR ").replace("Board Room ","Board ")}</b></td><td>{b["date"]}</td><td>{b["session"]}<br><small>🕐 {b.get("time","")}</small></td><td>{b.get("dept","")}<br><small>🎤 {b.get("event","")}</small></td><td><a href="/cancel?id={i}" class="btn btn-red btn-small" onclick="return confirm(\'Cancel this booking?\')">❌ Cancel</a></td></tr>'
    if not rows: rows='<tr><td colspan="5">No bookings for this date — all rooms free!</td></tr>'
    return page("Parliament Booking", f"""
    <div class="card" style="border-top-color:#FFD200"><h2>📅 Upcoming Events</h2>{events_html()}</div>
    <div class="card"><h2>📅 Check Availability</h2>
    <form method="GET" action="/" class="grid2">
    <div><label>Date</label><input type="date" name="date" value="{d}"><label>Session</label>
    <select name="session"><option {"selected" if selected_session=="Morning" else ""}>Morning</option><option {"selected" if selected_session=="Afternoon" else ""}>Afternoon</option><option {"selected" if selected_session=="Weekend" else ""}>Weekend</option><option {"selected" if selected_session=="Full Day" else ""}>Full Day</option></select></div>
    <div><label>Filter</label><select name="filter"><option {"selected" if filter_val=="All" else ""}>All</option><option {"selected" if filter_val=="Available" else ""}>Available</option><option {"selected" if filter_val=="Booked" else ""}>Booked</option><option {"selected" if filter_val=="Not Working" else ""}>Not Working</option></select><br><button class="btn btn-green">🔍 Check</button></div>
    </form><p style="font-size:11px;color:#666;margin-top:6px">Morning 08:00-12:30 | Afternoon 13:30-17:00 | Weekend Sat/Sun</p>
    <div class="stat" style="margin-top:10px"><div><b>{av}</b>Free</div><div><b>{bk}</b>Booked</div><div><b>{nw}</b>Not Working</div><div><b>{len(ROOMS)}</b>Total</div></div></div>
    <div class="card"><h2>🏛️ All Rooms (20) — 3 in a Row</h2><div style="height:8px"></div><div class="rooms">{rooms_html}</div></div>
    <div class="card"><h2>📋 Bookings for {d} — Tap ❌ to Cancel</h2><table><tr><th>Room</th><th>Date</th><th>Session + Time</th><th>Dept + Event</th><th>Cancel</th></tr>{rows}</table></div>
    """, msg=msg, msg_type=msg_type)

def login_page(err="", success=""):
    return page("Admin Login", f"""
    <div class="card" style="max-width:420px;margin:20px auto"><h2 style="text-align:center">🔐 Admin Login</h2>
    <p style="text-align:center;font-size:13px;color:#666;margin:8px 0">Parliament Staff Only</p>
    <form method="POST" action="/login" autocomplete="off"><label>Username</label><input name="username" value="admin"><label>Password</label><input name="password" type="password" placeholder="••••••••" autocomplete="current-password"><button class="btn btn-green">Login</button></form>
    <a href="/" class="btn btn-gold" style="margin-top:10px">← Back</a></div>""", msg=err or success, msg_type="error" if err else "success" if success else "")

def admin_page(msg="", err="", msg_type=""):
    rows=""
    for i,b in enumerate(DB["bookings"]):
        rows+=f'<tr><td>{b["room"]}</td><td>{b["date"]}</td><td>{b["session"]}<br><small>🕐 {b.get("time","")}</small></td><td>{b.get("dept","")}<br><small>🎤 {b.get("event","")}</small></td><td><a href="/delete?id={i}" class="btn btn-red btn-small">❌ Cancel Booking</a></td></tr>'
    if not rows: rows='<tr><td colspan="5">No bookings yet</td></tr>'
    opts="".join([f'<option>{r["name"]}</option>' for r in ROOMS])
    return page("Admin Panel", f"""
    <div class="card"><h2>⚙️ Admin Panel</h2><p>Welcome, <b>Admin</b></p></div>
    <div class="card" style="border-top-color:#FFD200"><h3>📅 Add Upcoming Event</h3>
    <form method="POST" action="/add-event"><div class="grid2">
    <div><label>Event Title</label><input name="title" placeholder="e.g. Budget Hearing" required><label>Date</label><input name="date" type="date" required><label>Time</label><input name="time" placeholder="09:00 - 12:00" required></div>
    <div><label>Category</label><select name="category"><option>Hearing</option><option>Special Session</option><option>Committee Meeting</option><option>Public Consultation</option><option>Workshop</option><option>General</option></select><label>Room</label><select name="room">{opts}</select><label>Session</label><select name="session"><option>Morning</option><option>Afternoon</option><option>Weekend</option><option>Full Day</option></select></div>
    </div><label>Description</label><textarea name="desc" placeholder="What is this event about?"></textarea><button class="btn btn-green">➕ Publish Event</button></form>
    <h3 style="margin-top:16px">📅 Current Events</h3><div style="margin-top:8px">{events_html(show_delete=True)}</div></div>
    <div class="grid2">
    <div class="card"><h3>🔑 Change Password</h3><p style="font-size:11px;color:#888">Password is hidden • Never displayed</p><form method="POST" action="/change-password" autocomplete="off"><label>Current Password</label><input name="old" type="password" placeholder="••••••••" autocomplete="current-password" required><label>New Password</label><input name="new" type="password" placeholder="••••••••" autocomplete="new-password" required><button class="btn btn-gold">Change Password</button></form></div>
    <div class="card"><h3>🛠️ Set Room Status</h3><form method="POST" action="/set-status"><label>Select Room</label><select name="room">{opts}</select><label>Set Status</label><select name="status"><option>Available</option><option>Not Working</option><option>Under Maintenance</option></select><label>Reason</label><input name="reason" placeholder="e.g. Aircon broken"><button class="btn btn-red">Update Status</button></form></div>
    </div>
    <div class="card"><h2>📋 All Bookings — Cancel Anytime</h2><table><tr><th>Room</th><th>Date</th><th>Session + Time</th><th>Dept + Event</th><th>Cancel</th></tr>{rows}</table><br><a href="/" class="btn btn-black">← Back to Public</a></div>
    """, is_admin=True, msg=msg or err, msg_type=msg_type)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(parsed.query)
        cookie = self.headers.get("Cookie", "")
        logged = "admin=1" in cookie
        if parsed.path == "/":
            self.send_html(home_page(selected_date=q.get("date",[None])[0], selected_session=q.get("session",["Morning"])[0], filter_val=q.get("filter",["All"])[0], msg=q.get("msg",[""])[0], msg_type=q.get("type",[""])[0]))
        elif parsed.path == "/admin":
            if logged: self.send_html(admin_page(msg="✅ Login Successful! Welcome Admin", msg_type="success") if q.get("just_login",[""])[0]=="1" else admin_page())
            else: self.send_html(login_page())
        elif parsed.path == "/logout":
            self.send_response(302); self.send_header("Set-Cookie","admin=; Path=/; Max-Age=0"); self.send_header("Location","/?msg=✅ Logged out successfully&type=success"); self.end_headers()
        elif parsed.path == "/cancel":
            try:
                idx=int(q.get("id",[0])[0]); room=DB["bookings"][idx]["room"]; DB["bookings"].pop(idx); save(DB)
                self.redirect(f"/?msg=✅ Booking Cancelled: {room}&type=success")
            except: self.redirect("/")
        elif parsed.path == "/delete":
            if logged:
                try: idx=int(q.get("id",[0])[0]); DB["bookings"].pop(idx); save(DB)
                except: pass
            self.redirect("/admin")
        elif parsed.path == "/delete-event":
            if logged:
                try: idx=int(q.get("id",[0])[0]); DB["events"].pop(idx); save(DB)
                except: pass
            self.redirect("/admin")
        else: self.send_html(home_page())
    def do_POST(self):
        length=int(self.headers.get("Content-Length",0))
        data=urllib.parse.parse_qs(self.rfile.read(length).decode())
        get=lambda k: data.get(k,[""])[0]
        cookie=self.headers.get("Cookie",""); logged="admin=1" in cookie
        if self.path=="/login":
            if get("username")=="admin" and get("password")==DB["password"]:
                self.send_response(302); self.send_header("Set-Cookie","admin=1; Path=/"); self.send_header("Location","/admin?just_login=1"); self.end_headers()
            else:
                self.send_html(login_page(err="❌ Invalid Login! Wrong username or password. Try again."))
        elif self.path=="/book":
            room,d,sess,dept,tm,ev=get("room"),get("date"),get("session"),get("dept"),get("time"),get("event")
            if get_status(room,d,sess)!="Available":
                self.send_html(home_page(msg=f"❌ Sorry, {room} is {get_status(room,d,sess)}", msg_type="error", selected_date=d, selected_session=sess))
            else:
                DB["bookings"].append({"room":room,"date":d,"session":sess,"dept":dept,"time":tm,"event":ev,"status":"Booked"}); save(DB)
                self.send_html(home_page(msg=f"✅ BOOKED! {room} on {d} - {sess} • 🕐 {tm} • Event: {ev} • Dept: {dept}", msg_type="success", selected_date=d, selected_session=sess))
        elif self.path=="/add-event":
            if not logged: self.redirect("/admin"); return
            DB["events"].append({"title":get("title"),"date":get("date"),"time":get("time"),"category":get("category"),"room":get("room"),"session":get("session"),"desc":get("desc")}); save(DB)
            self.send_html(admin_page(msg=f"✅ Event Published: {get('title')}", msg_type="success"))
        elif self.path=="/change-password":
            if not logged: self.redirect("/admin"); return
            if get("old")!=DB["password"]: self.send_html(admin_page(err="❌ Current password wrong", msg_type="error"))
            elif len(get("new"))<6: self.send_html(admin_page(err="New password must be 6+ characters", msg_type="error"))
            else: DB["password"]=get("new"); save(DB); self.send_html(admin_page(msg="✅ Password Changed Successfully!", msg_type="success"))
        elif self.path=="/set-status":
            if not logged: self.redirect("/admin"); return
            room,st,reason=get("room"),get("status"),get("reason")
            if st=="Available": DB["status"].pop(room,None)
            else: DB["status"][room]=st+(f" - {reason}" if reason else "")
            save(DB); self.send_html(admin_page(msg=f"✅ Updated: {room} = {st}", msg_type="success"))
        else: self.redirect("/")
    def send_html(self,html):
        b=html.encode(); self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def redirect(self,loc):
        self.send_response(302); self.send_header("Location",loc); self.end_headers()
    def log_message(self,*a): pass

if __name__=="__main__":
    PORT=int(os.environ.get("PORT",8000))
    print("🇿🇼 PARLIAMENT - Running on",PORT)
    ThreadingHTTPServer(("0.0.0.0",PORT),Handler).serve_forever()