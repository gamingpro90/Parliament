import json,os,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from datetime import date
F="parliament_data.json"
R=[{"name":f"Committee Room {i}","type":"Committee","cap":50} for i in range(1,16)]+[{"name":"Special Committee Room 1","type":"Special","cap":80},{"name":"Special Committee Room 2","type":"Special","cap":80},{"name":"Multi-Purpose Hall","type":"Hall","cap":300},{"name":"Board Room 412","type":"Board","cap":20},{"name":"Board Room 457","type":"Board","cap":20}]
def load():
 try:
  d=json.load(open(F));d.setdefault("bookings",[]);d.setdefault("status",{});d.setdefault("password","parliament2026");d.setdefault("events",[]);return d
 except:return {"bookings":[],"status":{},"password":"parliament2026","events":[]}
DB=load()
def save():json.dump(DB,open(F,"w"),indent=2)
def st(n,d,s):
 if n in DB["status"]:return DB["status"][n]
 return "Booked" if any(b["room"]==n and b["date"]==d and b["session"]==s for b in DB["bookings"]) else "Available"
CSS="*{margin:0;box-sizing:border-box}body{font-family:Arial;background:#F3F0E6;font-size:14px}.top{background:#111;color:#fff;padding:7px 10px;display:flex;justify-content:space-between;font-size:11px}.top b{color:#FFD200}.hd{background:#fff;padding:10px;display:flex;gap:10px;align-items:center}.lg{width:48px;height:48px;border-radius:50%;background:conic-gradient(#006400 0 25%,#FFD200 0 50%,#DE2010 0 75%,#111 0);display:grid;place-items:center;border:3px solid #C9A227}.lg div{width:38px;height:38px;background:#fff;border-radius:50%;display:grid;place-items:center}.wrap{padding:10px;max-width:1150px;margin:auto}.card{background:#fff;border-radius:14px;padding:12px;margin-bottom:12px;border-top:4px solid #006400}input,select,textarea{width:100%;padding:10px;border:2px solid #E8E3D1;border-radius:10px;margin:5px 0 10px}.btn{border:none;padding:11px;border-radius:10px;font-weight:800;width:100%;cursor:pointer;text-align:center;text-decoration:none;display:block}.g{background:#006400;color:#fff}.y{background:#FFD200}.r{background:#DE2010;color:#fff}.b{background:#111;color:#fff}.s{padding:6px 8px;width:auto;font-size:11px;display:inline-block}.rooms{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.room{border:2px solid #eee;border-radius:12px;padding:10px;text-align:center}.room h3{font-size:12px}.room p{font-size:10px;color:#555}.pill{display:inline-block;padding:4px 7px;border-radius:99px;font-size:11px;font-weight:800}.av{background:#E6F7EA;color:#006400}.bk{background:#FDECEA;color:#DE2010}.nw{background:#111;color:#fff}table{width:100%;border-collapse:collapse;font-size:12px}th{background:#111;color:#FFD200;padding:8px 5px;text-align:left}td{padding:8px 5px;border-bottom:1px solid #eee}.msg{padding:11px;border-radius:10px;background:#E6F7EA;color:#006400;font-weight:700;text-align:center;margin-bottom:10px}.err{background:#FDECEA;color:#DE2010}.ok{background:#D4EDDA;color:#155724;border:2px solid #006400}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}@media(max-width:600px){.grid{grid-template-columns:1fr}}"
def pg(body,admin=False,msg="",typ=""):
 m=f'<div class="msg {"ok" if typ=="success" else "err" if typ=="error" else ""}">{msg}</div>' if msg else ""
 btn='<a href="/admin" class="btn b s">🔐 Admin</a>' if not admin else '<a href="/logout" class="btn r s">Logout</a> <a href="/admin" class="btn y s">⚙️ Admin</a>'
 return f"<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>{CSS}</style></head><body><div class='top'><span>🇿🇼 REPUBLIC OF ZIMBABWE</span><span><b>PARLIAMENT</b></span></div><div class='hd'><div class='lg'><div>🏛️</div></div><div><h1 style='color:#006400'>PARLIAMENT <span style='color:#DE2010'>OF ZIMBABWE</span></h1><div style='font-size:10px;color:#666'>COMMITTEE ROOMS • BOOKING</div></div><div style='margin-left:auto'>{btn}</div></div><div class='wrap'>{m}{body}</div></body></html>"
def evs_html(dlt=False):
 t=str(date.today());evs=sorted([e for e in DB["events"] if e["date"]>=t],key=lambda x:x["date"])
 if not evs:return "<p>No upcoming events.</p>"
 o=""
 for e in evs:
  idx=DB["events"].index(e);dl=f' <a href="/delete-event?id={idx}" class="btn r s">Delete</a>' if dlt else ""
  o+=f"<div class='card'><b>{e['title']}</b><br>📅 {e['date']} 🕐 {e['time']} • {e['room']} • {e['session']}<br><small>{e.get('desc','')}</small><br>{dl}</div>"
 return o
def home(msg="",typ="",d=None,sess="Morning",flt="All"):
 d=d or str(date.today());av=sum(1 for r in R if st(r["name"],d,sess)=="Available");bk=sum(1 for r in R if st(r["name"],d,sess)=="Booked");nw=20-av-bk
 rh=""
 for r in R:
  s=st(r["name"],d,sess)
  if flt!="All" and s!=flt and not (flt=="Not Working" and "Not" in s):continue
  cls="av" if s=="Available" else "bk" if s=="Booked" else "nw"
  sh=r["name"].replace("Committee Room ","CR ").replace("Special Committee Room ","SCR ").replace("Multi-Purpose Hall","Multi Hall").replace("Board Room ","Board ")
  rh+=f"<div class='room'><b>{sh}</b><p>{r['cap']} pax • {sess}</p><span class='pill {cls}'>{s}</span></div>"
 rows=""
 for i,b in enumerate(DB["bookings"]):
  if b["date"]==d:rows+=f"<tr><td>{b['room'].replace('Committee Room ','CR ').replace('Board Room ','Board ')}</td><td>{b['date']}</td><td>{b['session']}<br><small>🕐 {b.get('time','')}</small></td><td>{b.get('dept','')}<br><small>🎤 {b.get('event','')}</small></td><td><a href='/cancel?id={i}' class='btn r s' onclick=\"return confirm('Cancel?')\">❌ Cancel</a></td></tr>"
 if not rows:rows="<tr><td colspan=5>No bookings - all free!</td></tr>"
 opts="".join([f"<option>{r['name']}</option>" for r in R])
 return pg(f"<div class='card'><h2>📅 Upcoming Events</h2>{evs_html()}</div><div class='card' style='border-top-color:#FFD200'><h2>📝 Book a Room - Select From List</h2><form method='POST' action='/book'><div class='grid'><div><label>Select Room</label><select name='room'>{opts}</select><label>Date</label><input type='date' name='date' value='{d}' required><label>Session</label><select name='session'><option>Morning</option><option>Afternoon</option><option>Weekend</option><option>Full Day</option></select></div><div><label>Department</label><input name='dept' placeholder='e.g. Finance' required><label>Time</label><input name='time' placeholder='e.g. 09:00-11:00' required><label>Event</label><input name='event' placeholder='e.g. Budget Hearing' required></div></div><button class='btn g'>✅ Book Selected Room</button></form></div><div class='card'><h2>📅 Check Availability</h2><form method='GET' action='/' class='grid'><div><label>Date</label><input type='date' name='date' value='{d}'><label>Session</label><select name='session'><option {'selected' if sess=='Morning' else ''}>Morning</option><option {'selected' if sess=='Afternoon' else ''}>Afternoon</option><option {'selected' if sess=='Weekend' else ''}>Weekend</option><option {'selected' if sess=='Full Day' else ''}>Full Day</option></select></div><div><label>Filter</label><select name='filter'><option>All</option><option>Available</option><option>Booked</option><option>Not Working</option></select><br><button class='btn g'>🔍 Check</button></div></form><p>Free:{av} Booked:{bk} Not Working:{nw} Total:20</p></div><div class='card'><h2>🏛️ All Rooms (20) - 3 in a Row - Clean, No Boxes</h2><div class='rooms'>{rh}</div></div><div class='card'><h2>📋 Bookings for {d}</h2><table><tr><th>Room</th><th>Date</th><th>Session</th><th>Dept+Event</th><th>Cancel</th></tr>{rows}</table></div>",msg=msg,typ=typ)
def loginp(err=""):
 return pg(f"<div class='card' style='max-width:420px;margin:auto'><h2>🔐 Admin Login</h2><form method='POST' action='/login'><input name='username' value='admin'><input name='password' type='password' placeholder='••••••••'><button class='btn g'>Login</button></form></div>",msg=err,typ="error" if err else "")
def adminp(msg="",typ=""):
 rows=""
 for i,b in enumerate(DB["bookings"]):rows+=f"<tr><td>{b['room']}</td><td>{b['date']}</td><td>{b['session']} {b.get('time','')}</td><td>{b.get('dept','')} - {b.get('event','')}</td><td><a href='/delete?id={i}' class='btn r s'>❌ Cancel</a></td></tr>"
 opts="".join([f"<option>{r['name']}</option>" for r in R])
 return pg(f"<div class='card'><h2>⚙️ Admin Panel</h2></div><div class='card'><h3>📅 Add Event</h3><form method='POST' action='/add-event'><input name='title' placeholder='Event Title' required><div class='grid'><input name='date' type='date' required><input name='time' placeholder='09:00-12:00' required><select name='category'><option>Hearing</option><option>Special Session</option><option>Committee Meeting</option><option>General</option></select><select name='room'>{opts}</select></div><select name='session'><option>Morning</option><option>Afternoon</option><option>Weekend</option><option>Full Day</option></select><textarea name='desc' placeholder='Description'></textarea><button class='btn g'>➕ Publish Event</button></form><h3>Current Events</h3>{evs_html(True)}</div><div class='grid'><div class='card'><h3>🔑 Change Password</h3><p><small>Hidden • Never displayed</small></p><form method='POST' action='/change-password'><input name='old' type='password' placeholder='••••••••' required><input name='new' type='password' placeholder='••••••••' required><button class='btn y'>Change Password</button></form></div><div class='card'><h3>🛠️ Room Status</h3><form method='POST' action='/set-status'><select name='room'>{opts}</select><select name='status'><option>Available</option><option>Not Working</option><option>Under Maintenance</option></select><input name='reason' placeholder='Reason'><button class='btn r'>Update</button></form></div></div><div class='card'><h2>📋 All Bookings</h2><table><tr><th>Room</th><th>Date</th><th>Session</th><th>Dept</th><th>Cancel</th></tr>{rows or '<tr><td colspan=5>No bookings</td></tr>'}</table></div>",admin=True,msg=msg,typ=typ)
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  import urllib.parse as u; q=u.parse_qs(u.urlparse(self.path).query);lg="admin=1" in self.headers.get("Cookie","");p=u.urlparse(self.path).path
  if p=="/":self.html(home(d=q.get("date",[None])[0],sess=q.get("session",["Morning"])[0],flt=q.get("filter",["All"])[0],msg=q.get("msg",[""])[0],typ=q.get("type",[""])[0]))
  elif p=="/admin":self.html(adminp("✅ Login Successful! Welcome Admin","success") if lg and q.get("just_login") else adminp() if lg else loginp())
  elif p=="/logout":self.send_response(302);self.send_header("Set-Cookie","admin=; Path=/; Max-Age=0");self.send_header("Location","/?msg=✅ Logged out&type=success");self.end_headers()
  elif p=="/cancel":
   try:i=int(q.get("id",[0])[0]);r=DB["bookings"].pop(i)["room"];save();self.red(f"/?msg=✅ Cancelled {r}&type=success")
   except:self.red("/")
  elif p=="/delete":
   if lg:
    try:DB["bookings"].pop(int(q.get("id",[0])[0]));save()
    except:pass
   self.red("/admin")
  elif p=="/delete-event":
   if lg:
    try:DB["events"].pop(int(q.get("id",[0])[0]));save()
    except:pass
   self.red("/admin")
  else:self.html(home())
 def do_POST(self):
  import urllib.parse as u;ln=int(self.headers.get("Content-Length",0));d=u.parse_qs(self.rfile.read(ln).decode());g=lambda k:d.get(k,[""])[0];lg="admin=1" in self.headers.get("Cookie","")
  if self.path=="/login":
   self.send_response(302)
   if g("username")=="admin" and g("password")==DB["password"]:self.send_header("Set-Cookie","admin=1; Path=/");self.send_header("Location","/admin?just_login=1");self.end_headers()
   else:self.html(loginp("❌ Invalid Login! Wrong username or password"))
  elif self.path=="/book":
   rm,dt,ss,dp,tm,ev=g("room"),g("date"),g("session"),g("dept"),g("time"),g("event")
   if st(rm,dt,ss)!="Available":self.html(home(f"❌ {rm} is {st(rm,dt,ss)}","error",dt,ss))
   else:DB["bookings"].append({"room":rm,"date":dt,"session":ss,"dept":dp,"time":tm,"event":ev,"status":"Booked"});save();self.html(home(f"✅ BOOKED! {rm} {dt} {ss} 🕐 {tm} 🎤 {ev} • {dp}","success",dt,ss))
  elif self.path=="/add-event":
   if not lg:self.red("/admin");return
   DB["events"].append({"title":g("title"),"date":g("date"),"time":g("time"),"category":g("category"),"room":g("room"),"session":g("session"),"desc":g("desc")});save();self.html(adminp(f"✅ Event Published: {g('title')}","success"))
  elif self.path=="/change-password":
   if not lg:self.red("/admin");return
   if g("old")!=DB["password"]:self.html(adminp("❌ Current password wrong","error"))
   elif len(g("new"))<6:self.html(adminp("New password must be 6+ characters","error"))
   else:DB["password"]=g("new");save();self.html(adminp("✅ Password Changed Successfully!","success"))
  elif self.path=="/set-status":
   if not lg:self.red("/admin");return
   rm,ss2,rs=g("room"),g("status"),g("reason")
   if ss2=="Available":DB["status"].pop(rm,None)
   else:DB["status"][rm]=ss2+(f" - {rs}" if rs else "")
   save();self.html(adminp(f"✅ Updated: {rm} = {ss2}","success"))
  else:self.red("/")
 def html(self,h):b=h.encode();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
 def red(self,l):self.send_response(302);self.send_header("Location",l);self.end_headers()
 def log_message(self,*a):pass
if __name__=="__main__":
 PORT=int(os.environ.get("PORT",8000));print("🇿🇼 Running",PORT);ThreadingHTTPServer(("0.0.0.0",PORT),H).serve_forever()