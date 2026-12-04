from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source = (Path(__file__).resolve().parents[1] / "updYarhm.txt").read_text(encoding="utf-8")
a = source.index("function AineRuntime.createSpectator()")
b = source.index("function AineRuntime.clone", a)
code = source[a:b]
ast.parse(code)
lua = LuaRuntime()
lua.execute("""
function signal()
 local s={connections={}}
 function s:Connect(fn)
  local c={fn=fn,active=true};function c:Disconnect() self.active=false end
  self.connections[#self.connections+1]=c;return c
 end
 function s:fire(...) for _,c in ipairs(self.connections) do if c.active then c.fn(...) end end end
 return s
end
localHum={Health=100};targetHum={Health=100}
function character(h) return {FindFirstChildOfClass=function() return h end} end
lp={UserId=10,Character=character(localHum),CharacterAdded=signal()}
players={LocalPlayer=lp};target={UserId=20,Parent=players,Character=character(targetHum)}
heartbeat=signal();messages=signal()
game={GetService=function(_,name)
 if name=='Players' then return players end
 if name=='RunService' then return {Heartbeat=heartbeat} end
 return {MessageReceived=messages}
end}
Enum={CameraType={Custom='Custom'}}
workspace={CurrentCamera={CameraSubject=localHum,CameraType='Original'}}
jobs={};task={delay=function(seconds,fn) jobs[#jobs+1]={seconds,fn} end}
cleanups={};AineRuntime={connect=function(s,fn) return s:Connect(fn) end,
 onClose=function(fn) cleanups[#cleanups+1]=fn end,
 protectedPlayer=function() return target end,spawn=function(fn) fn() end}
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
""" + code + """
local view=AineRuntime.createSpectator()
view.start(target,1.5)
assert(workspace.CurrentCamera.CameraSubject==targetHum and jobs[1][1]==1.5)
jobs[1][2]()
assert(workspace.CurrentCamera.CameraSubject==localHum and workspace.CurrentCamera.CameraType=='Original')
view.start(target,1.5);local expired=jobs[2][2]
view.start(target);expired()
assert(workspace.CurrentCamera.CameraSubject==targetHum and view.target==target)
targetHum={Health=100};target.Character=character(targetHum);heartbeat:fire()
assert(workspace.CurrentCamera.CameraSubject==targetHum)
workspace.CurrentCamera={CameraType='Custom'};heartbeat:fire()
assert(workspace.CurrentCamera.CameraSubject==targetHum)
view.stop();assert(workspace.CurrentCamera.CameraSubject==localHum)
view.start(target);target.Parent=nil;heartbeat:fire()
assert(view.target==nil and workspace.CurrentCamera.CameraSubject==localHum)
target.Parent=players;view.start(target)
localHum={Health=100};lp.Character=character(localHum);lp.CharacterAdded:fire()
assert(view.target==nil and workspace.CurrentCamera.CameraSubject==localHum)
view.start(target);cleanups[1]()
assert(view.target==nil and workspace.CurrentCamera.CameraSubject==localHum)
local before=workspace.CurrentCamera.CameraSubject
target.Character=nil
assert(not pcall(view.start,target))
assert(workspace.CurrentCamera.CameraSubject==before)
local calls={};local handlers={}
for _,key in ipairs({'peek','spectate','unspectate'}) do
 handlers[key]=function(arg) calls[#calls+1]={key,arg} end
end
local c=AineRuntime.attachPrivateCommands(handlers)
c.busy=true
for i,text in ipairs({'peek bob','p bob','spectate bob','spec bob','s bob','unspec','uns','unspectate'}) do
 assert(c.receive(20,text,'RBXWhisper:10_20',tostring(i)))
end
assert(#calls==8 and calls[1][1]=='peek' and calls[2][1]=='peek')
assert(calls[3][1]=='spectate' and calls[4][1]=='spectate' and calls[5][1]=='spectate')
assert(calls[6][1]=='unspectate' and calls[7][1]=='unspectate' and calls[8][1]=='unspectate')
assert(c.busy)
assert(not c.receive(99,'spec bob','RBXWhisper:10_99','unauthorized'))
assert(not c.receive(20,'spec bob','RBXGeneral','public'))
for i,text in ipairs({'peek','p','spectate','spec','s','peek -m','p -s','spectate -m','spec -s','s -s'}) do
 assert(c.receive(20,text,'RBXWhisper:10_20','default-'..i))
end
assert(not c.receive(20,'uns bob','RBXWhisper:10_20','extra'))
""")
print("PASS: timed peek, persistent spectate, stale timer cancellation, target respawn/departure, camera replacement, local respawn, cleanup, invalid targets, all aliases, authorization and stop while another command is busy.")

start = source.index('\t\t\tpeek = function(arg)')
end = source.index('\t\t\terror = function(message)', start)
handlers = source[start:end]
lua.execute("""
local queries={};local starts={}
local function resolveCommandTarget(query,allowProtected)
 assert(allowProtected); queries[#queries+1]=query;return query
end
local spectator={start=function(target,duration) starts[#starts+1]={target,duration} end,stop=function() end}
local h={
""" + handlers + """
}
h.peek('');h.spectate('');h.peek('-m');h.peek('-s');h.spectate('-m');h.spectate('-s');h.peek('player')
assert(queries[1]=='-m' and queries[2]=='-m' and queries[3]=='-m' and queries[4]=='-s')
assert(queries[5]=='-m' and queries[6]=='-s' and queries[7]=='player')
assert(starts[1][2]==1.5 and starts[2][2]==nil)
""")
print("PASS: bare viewing commands default to murderer; murderer/sheriff flags and named targets are forwarded; peek duration remains 1.5 seconds.")
