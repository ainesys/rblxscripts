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
for i,text in ipairs({'peek bob','p bob','spectate bob','spec bob','spec bob','unspec','uns','unspectate'}) do
 assert(c.receive(20,text,'RBXWhisper:10_20',tostring(i)))
end
assert(#calls==8 and calls[1][1]=='peek' and calls[2][1]=='peek')
assert(calls[3][1]=='spectate' and calls[4][1]=='spectate' and calls[5][1]=='spectate')
assert(calls[6][1]=='unspectate' and calls[7][1]=='unspectate' and calls[8][1]=='unspectate')
assert(c.busy)
assert(not c.receive(99,'spec bob','RBXWhisper:10_99','unauthorized'))
assert(not c.receive(20,'spec bob','RBXGeneral','public'))
for i,text in ipairs({'peek','p','spectate','spec','spectate','peek -m','p -s','spectate -m','spec -s','spec -s'}) do
 assert(c.receive(20,text,'RBXWhisper:10_20','default-'..i))
end
assert(not c.receive(20,'uns bob','RBXWhisper:10_20','extra'))
""")
print("PASS: timed peek, persistent spectate, stale timer cancellation, target respawn/departure, camera replacement, local respawn, cleanup, invalid targets, all aliases, authorization and stop while another command is busy.")

start = source.index('\t\t\tpeek = function(arg)')
end = source.index('\t\t\thunt = function(arg)', start)
handlers = source[start:end]
lua.execute("""
local queries={};local starts={}
local function resolveCommandTarget(query,allowProtected)
 assert(allowProtected); queries[#queries+1]=query;return query
end
local function resolvePeekTarget(arg) return resolveCommandTarget(arg=='' and '-m' or arg,true) end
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

lua.execute("""
local clock=0;os.clock=function() return clock end
local roundStart=signal();local roundEnd=signal()
local events={RoundStart=roundStart,RoundEndFade=roundEnd}
local gameplay={FindFirstChild=function(_,name)
 if not events[name] then return end
 return {IsA=function() return true end,OnClientEvent=events[name]}
end}
target.Character=character(targetHum)
local view=AineRuntime.createSpectator()
local ready=false
AineRuntime.attachRoundPeek(view,gameplay,function() if ready then return target end end)
roundStart:fire();heartbeat:fire();assert(view.target==nil)
ready=true;clock=0.2;heartbeat:fire()
assert(view.target==target and jobs[#jobs][1]==2)
local count=#jobs
heartbeat:fire();roundStart:fire();heartbeat:fire();assert(#jobs==count)
jobs[#jobs][2]();assert(view.target==nil and workspace.CurrentCamera.CameraSubject==localHum)
roundEnd:fire();roundStart:fire();view.stop();heartbeat:fire();assert(view.target==nil)
roundEnd:fire();roundStart:fire();roundEnd:fire();heartbeat:fire();assert(view.target==nil)
ready=false;roundStart:fire();view.start(target);ready=true;heartbeat:fire()
assert(jobs[#jobs][1]==2)
roundEnd:fire();assert(view.target==target)
view.stop();roundStart:fire();heartbeat:fire();assert(view.target==target)
roundEnd:fire();assert(view.target==nil)
ready=false;roundStart:fire();clock=20;heartbeat:fire()
ready=true;heartbeat:fire();assert(view.target==nil)
roundEnd:fire();ready=false;roundStart:fire();AineRuntime.closed=true;ready=true;heartbeat:fire();assert(view.target==nil)
AineRuntime.closed=false
""")
print("PASS: round-start waits for ready murderer, peeks once for two seconds, preserves manual viewing, supports cancellation, and clears pending/automatic views on round end or timeout/close.")

start = source.index('\t\tAineRuntime.attachRoundPeek(spectator, gameplay, function()')
end = source.index('\n\t\tend, function()', start)
resolver = source[start:end] + '\nend)'
lua.execute("""
local used=false
local function findRole(tool,exported)
 assert(tool=='Knife' and exported=='YARHM_findMurderer');used=true
 return target
end
local spectator={}
local function assertResolver(view,gameplay,resolve)
 assert(view==spectator and resolve()==target)
end
local original=AineRuntime.attachRoundPeek
AineRuntime.attachRoundPeek=assertResolver
""" + resolver + """
assert(used)
AineRuntime.attachRoundPeek=original
local round=signal()
local gameplay={FindFirstChild=function(_,name)
 if name=='RoundStart' then return {IsA=function() return true end,OnClientEvent=round} end
end}
local view=AineRuntime.createSpectator()
AineRuntime.attachRoundPeek(view,gameplay,function() return target end)
round:fire()
assert(view.target==target and jobs[#jobs][1]==2)
view.stop()
""")
print("PASS: round-start role resolver does not require a knife; ready role data begins the peek inside the round-start callback without waiting for a heartbeat.")

start = source.index('\t\tlocal function resolvePeekTarget(arg)')
end = source.index('\t\tlocal function commandFling(target, keepGoing)', start)
helper = source[start:end]
lua.execute("""
game.Players=players
local murderer={};local gunHolder={};local sheriff={};local hero={}
local function findRole(tool)
 if tool=='Knife' then return murderer end
 return gunHolder
end
local function resolveCommandTarget(arg,allowProtected)
 assert(allowProtected);return arg
end
""" + helper + """
assert(resolvePeekTarget('')==murderer)
murderer=players.LocalPlayer;gunHolder=sheriff
assert(resolvePeekTarget('')==sheriff)
gunHolder=hero
assert(resolvePeekTarget('')==hero)
assert(resolvePeekTarget('-m')=='-m' and resolvePeekTarget('-s')=='-s' and resolvePeekTarget('someone')=='someone')
gunHolder=nil;assert(resolvePeekTarget('')==nil)
""")
print("PASS: bare peek targets murderer normally, current sheriff/hero when local player is murderer, and preserves explicit role/name targets without falling back to self when no gun holder exists.")

lua.execute("""
local roles=signal();local roundStart=signal();local roundEnd=signal()
local events={PlayerDataChanged=roles,RoundStart=roundStart,RoundEndFade=roundEnd}
local gameplay={FindFirstChild=function(_,name)
 if events[name] then return {IsA=function() return true end,OnClientEvent=events[name]} end
end}
function players:FindFirstChild(name) if name=='EarlyMurderer' then return target end end
target.Character=character(targetHum)
local view=AineRuntime.createSpectator()
AineRuntime.attachRoundPeek(view,gameplay,function() return nil end)
local count=#jobs
roles:fire({EarlyMurderer={Role='Murderer'}})
assert(view.target==target and #jobs==count+1 and jobs[#jobs][1]==2)
jobs[#jobs][2]();assert(view.target==nil)
roundStart:fire();roles:fire({EarlyMurderer={Role='Murderer'}})
assert(view.target==nil and #jobs==count+1)
roundEnd:fire();roundStart:fire();assert(view.target==nil)
roles:fire({EarlyMurderer={Role='Murderer'}})
assert(view.target==target and #jobs==count+2)
view.stop();roundEnd:fire();roundStart:fire();view.stop()
roles:fire({EarlyMurderer={Role='Murderer'}});assert(view.target==nil)
roundEnd:fire()
roles:fire({EarlyMurderer={Role='Murderer',Dead=true}})
roles:fire({EarlyMurderer={Role='Innocent'}})
roles:fire('invalid');assert(view.target==nil)
""")
print("PASS: role data triggers immediate two-second peek before RoundStart and without any weapon; late data wakes a pending peek immediately; repeated role/start events do not double-peek; cancellation and dead/invalid role payloads are respected.")

lua.execute("""
local roundStart=signal();local roleData=signal()
local gameplay={FindFirstChild=function(_,name)
 local s=name=='RoundStart' and roundStart or name=='PlayerDataChanged' and roleData
 if s then return {IsA=function() return true end,OnClientEvent=s} end
end}
local calls=0
local view={generation=0,start=function() calls=calls+1 end}
AineRuntime.attachRoundPeek(view,gameplay,function() return target end,function() return false end)
roundStart:fire();roleData:fire({EarlyMurderer={Role='Murderer'}});heartbeat:fire()
assert(calls==0)
""")
print("PASS: active native camera modes suppress automatic spectating from round-start and role-data events.")
