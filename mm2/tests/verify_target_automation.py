from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source=(Path(__file__).resolve().parents[1]/"updYarhm.txt").read_text(encoding="utf-8")
a=source.index('function AineRuntime.createHackerList()')
code=source[a:source.index('function AineRuntime.huntKnifeAttack',a)]
ast.parse(code)
lua=LuaRuntime()
lua.execute("""
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
local function signal()
 local s={callbacks={}}
 function s:Connect(fn) self.callbacks[#self.callbacks+1]=fn;return {Disconnect=function() end} end
 function s:fire() for _,fn in ipairs(self.callbacks) do fn() end end
 return s
end
local hb=signal();local players={members={},LocalPlayer={UserId=1}}
local lp=players.LocalPlayer;lp.Parent=players;lp.Character={}
local function player(id,name)
 local h={Health=100}
 local who={UserId=id,Name=name,DisplayName=name,Parent=players}
 who.Character={FindFirstChildOfClass=function() return h end,FindFirstChild=function() return {} end}
 who.h=h;players.members[id]=who;return who
end
local alpha=player(20,'Alpha');local beta=player(30,'Beta')
function players:GetPlayerByUserId(id) return self.members[id] end
game={GetService=function(_,name) if name=='Players' then return players else return {Heartbeat=hb} end end}
local clock=0;os.clock=function() return clock end
local jobs={};local cleanup={}
AineRuntime={connect=function(s,fn) return s:Connect(fn) end,onClose=function(fn) cleanup[#cleanup+1]=fn end,
 spawn=function(fn) jobs[#jobs+1]=fn end,isProtectedPlayer=function(p) return p.protected end}
NativeTask={wait=function() end}
"""+code+"""
local hackerList=AineRuntime.createHackerList()
local role='Innocent';local inRound=true;local localAlive=true
local tools={};local drop=false;local murderer=alpha;local holder=beta
local calls={};local notices={};local stows=0;local prepared=0;local duringFling
local options={alive=function(p) return p==lp and localAlive or p.h and p.h.Health>0 end,
 inRound=function(p) return inRound and (p==lp and localAlive or p.h and p.h.Health>0) end,
 isMurderer=function() return role=='Murderer' end,murderer=function() return role=='Murderer' and lp or murderer end,
 holder=function() return holder end,role=function() return role end,
 hasTool=function(name) return tools[name] end,hasDrop=function() return drop end,busy=function() return false end,
 prepare=function() prepared=prepared+1 end,
 fling=function(target,valid)
  assert(valid());calls[#calls+1]={'fling',target}
  if duringFling then duringFling(valid) end
 end,
 grab=function(valid) assert(valid());calls[#calls+1]={'grab'};tools.Gun=true;drop=false end,
 shoot=function(target,valid) assert(valid());calls[#calls+1]={'shoot',target} end,
 kill=function(target) calls[#calls+1]={'kill',target} end,
 unequip=function() stows=stows+1 end,
 notice=function(text) notices[#notices+1]=text end}
local state=AineRuntime.createTargetAutomation(hackerList,options)
local function drain() assert(#jobs==1);table.remove(jobs,1)() end
local function step() clock=clock+3;hb:fire() end
state.add(alpha);hb:fire();state.add(beta);drain()
assert(calls[1][2]==alpha)
step();drain();assert(calls[2][2]==beta)
step();drain();assert(calls[3][2]==alpha)
state.remove('al');step();drain();assert(calls[4][2]==beta)
state.remove();step();assert(#jobs==0 and not state.looping)
state.add(alpha)
duringFling=function(valid) state.remove('alpha');assert(not valid()) end
step();drain();duringFling=nil
-- Protection preempts an annoy fling when a listed murderer appears.
state.add(beta);state.toggleProtect();step()
hackerList.add(alpha)
drain();step();drain();assert(calls[#calls][2]==beta)
-- Innocent: fling the gun holder, then collect the drop, then shoot the listed murderer.
drop=true;step();drain();assert(calls[#calls][1]=='grab')
step();drain();assert(calls[#calls][1]=='shoot' and calls[#calls][2]==alpha)
alpha.h.Health=0;state.remove();step();assert(#jobs==0)
-- Sheriff/hero: shoot immediately, no preliminary fling or pickup.
alpha.h.Health=100;role='Sheriff';tools.Gun=true
step();drain();assert(calls[#calls][1]=='shoot' and calls[#calls][2]==alpha)
-- Murderer: retain knife until observed death, then stow it and process the next listed player.
role='Murderer';tools.Gun=false;tools.Knife=true;hackerList.add(beta)
step();drain();assert(calls[#calls][1]=='kill' and calls[#calls][2]==alpha and stows==0)
alpha.h.Health=0;step();assert(stows==1);drain();assert(calls[#calls][2]==beta)
beta.h.Health=0;step();assert(stows==2 and #jobs==0)
-- Disabling protection cancels an in-flight validity predicate.
alpha.h.Health=100;role='Innocent';tools.Knife=false;tools.Gun=false;drop=false;holder=beta;beta.h.Health=100
step()
duringFling=function(valid) state.toggleProtect();assert(not valid()) end
drain();duringFling=nil;assert(not state.protect)
state.add(alpha);localAlive=false;step();assert(#jobs==0)
localAlive=true;step();assert(#jobs==1)
state.remove();drain();assert(not state.looping)
for _,fn in ipairs(cleanup) do fn() end
assert(not state.protect and not state.looping)
""")

start=source.index('\t\t\thl = function(arg)')
end=source.index('\t\t\tka = function()',start)
handler=source[start:end]
lua=LuaRuntime()
lua.execute("""
local antiFlingActive=false;local enables=0
local function setAntiFlingState(value) antiFlingActive=value;enables=enables+1 end
local player={Name='Example'}
local function resolveCommandTarget() return player end
local seen={};local hackerList={describe=function() return 'list' end,
 add=function(p) if seen[p] then return false end;seen[p]=true;return true end,
 remove=function() return 'Example' end}
local enabled=false;local targetAutomation={toggleProtect=function() enabled=not enabled;return enabled end}
local function getNotify() return function() end end
local h={
"""+handler+"""
}
h.hl('exa');assert(enables==1 and antiFlingActive)
h.hl('exa');assert(enables==1)
h.hl('-p');assert(enabled)
h.hl('-protect');assert(not enabled)
assert(not pcall(h.hl,'-p exa'))
h.hl('-r exa');h.hl('-remove exa')
""")
print("PASS: rotating/additive annoy list, removal/all-stop cancellation, protection priority, innocent fling/pickup/shot sequence, sheriff shot, murderer kill/death-confirmed knife stow, protection disable, death/close cleanup and default anti-fling on hacker-list additions.")

mini_start=source.index('\tfunction miniFling(playerToFling, keepGoing)')
mini=source[mini_start:source.index('\n\tlocal function getCoinContainer',mini_start)]
ast.parse(mini)
assert 'or (keepGoing and not keepGoing())' in mini
assert 'Magnitude>500 and not keepGoing then fu.dialog' in mini
start=source.index('\tlocal function flingTarget(target, aliveOnly, keepGoing)')
fling=source[start:source.index('\n\tlocal function runFling',start)]
lua=LuaRuntime()
lua.execute("""
local lp={};local calls=0;local predicate
local target={Character={FindFirstChildOfClass=function() return {Health=100} end,
 FindFirstChild=function() return {AssemblyLinearVelocity={Magnitude=0}} end}}
game={Players={LocalPlayer=lp}}
AineRuntime={isProtectedPlayer=function() return false end}
local function getgenv() return {YARHM_miniFling=function(who,valid) assert(who==target);calls=calls+1;predicate=valid end} end
local function getNotify() return function() end end
"""+fling+"""
flingTarget(target,false,function() return false end);assert(calls==0)
local keep=function() return true end
flingTarget(target,false,keep);assert(calls==1 and predicate==keep)
""")
start=source.index('function AineRuntime.attachPrivateCommands')
dispatch=source[start:source.index('function AineRuntime.clone',start)]
lua=LuaRuntime()
lua.execute("""
local owner={UserId=20};local lp={UserId=10};local players={LocalPlayer=lp};owner.Parent=players
local signal={Connect=function() end}
game={GetService=function(_,name) if name=='Players' then return players else return {MessageReceived=signal} end end}
AineRuntime={protectedPlayer=function() return owner end,connect=function() end,onClose=function() end,spawn=function(fn) fn() end}
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
"""+dispatch+"""
local calls={};local handlers={}
for _,key in ipairs({'annoy','unannoy','hl'}) do handlers[key]=function(arg) calls[#calls+1]={key,arg} end end
local c=AineRuntime.attachPrivateCommands(handlers)
c.busy=true
for i,text in ipairs({'annoy alpha','annoy beta','annoy -r alpha','unannoy beta','unannoy','hl -p','hl -protect'}) do
 assert(c.receive(20,text,'RBXWhisper:10_20',tostring(i)))
end
assert(#calls==7 and c.busy)
assert(not c.receive(99,'annoy alpha','RBXWhisper:10_99','unauthorized'))
assert(not c.receive(20,'hl -p','RBXGeneral','public'))
""")
print("PASS: automation commands remain usable during busy actions; cancellation reaches the fling routine; automatic flings skip confirmation dialogs; unauthorized/public commands stay blocked.")
