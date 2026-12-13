from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source=(Path(__file__).resolve().parents[1]/"updYarhm.txt").read_text(encoding="utf-8")
a=source.index("function AineRuntime.createHackerList()")
code=source[a:source.index("function AineRuntime.huntKnifeAttack",a)]
ast.parse(code)
lua=LuaRuntime()
lua.execute("""
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
players={LocalPlayer={UserId=10},members={}}
function players:GetPlayerByUserId(id) return self.members[id] end
local function player(id,name)
 local h={Health=100}
 local c={FindFirstChildOfClass=function() return h end,FindFirstChild=function() return {} end}
 local p={UserId=id,Name=name,DisplayName=name,Parent=players,Character=c,humanoid=h}
 players.members[id]=p;return p
end
local alpha=player(20,'Alpha');local alpine=player(30,'Alpine');local beta=player(40,'Beta')
local protected=player(50,'Protected');local protectedIds={[50]=true}
game={GetService=function() return players end}
local cleanups={};local waits={};local waitHook
NativeTask={wait=function(seconds) waits[#waits+1]=seconds;if waitHook then waitHook() end end}
AineRuntime={onClose=function(fn) cleanups[#cleanups+1]=fn end,isProtectedPlayer=function(p) return protectedIds[p.UserId] end}
"""+code+"""
local list=AineRuntime.createHackerList()
assert(list.describe()=='Hacker list is empty.')
assert(list.add(alpha) and not list.add(alpha))
assert(not pcall(list.add,protected) and not pcall(list.add,players.LocalPlayer))
assert(list.add(alpine));assert(not pcall(list.remove,'al'))
assert(list.remove('@ALPHA')=='Alpha' and not list.contains(alpha))
assert(list.remove('alpi')=='Alpine')
assert(not pcall(list.each,function() error('must never run') end))
list.add(alpha);list.add(beta)
local calls={}
list.each(function(p)
 calls[#calls+1]=p
 if p==alpha then list.remove('be');list.add(alpine) end
end,0.55)
assert(#calls==1 and calls[1]==alpha and waits[1]==0.55)
list.remove('alpi');list.add(beta)
local errors={};calls={}
list.each(function(p) calls[#calls+1]=p;if p==alpha then error('target error') end end,0.1,nil,
 function(p,errorText) errors[#errors+1]=p end)
assert(#calls==2 and calls[1]==alpha and calls[2]==beta and errors[1]==alpha)
beta.Parent=nil;assert(#list.targets()==1)
local rejoined=player(40,'Beta');assert(list.targets()[2]==rejoined)
rejoined.humanoid.Health=0;assert(#list.targets()==1)
rejoined.humanoid.Health=100
protectedIds[40]=true;assert(#list.targets()==1);protectedIds[40]=nil
calls={};waitHook=function() AineRuntime.closed=true end
list.each(function(p) calls[#calls+1]=p end,0.1)
assert(#calls==1);waitHook=nil;AineRuntime.closed=false
calls={};local allowed=false
list.each(function(p) calls[#calls+1]=p end,0.1,function() return allowed end)
assert(#calls==0)
rejoined.Parent=nil;assert(list.remove('be')=='Beta')
for _,fn in ipairs(cleanups) do fn() end
assert(list.describe()=='Hacker list is empty.' and not list.contains(alpha))
""")

a=source.index('function AineRuntime.attachPrivateCommands')
dispatch=source[a:source.index('function AineRuntime.clone',a)]
lua=LuaRuntime()
lua.execute("""
local owner={UserId=20};local lp={UserId=10};local players={LocalPlayer=lp};owner.Parent=players
local signal={Connect=function() end}
game={GetService=function(_,name) if name=='Players' then return players else return {MessageReceived=signal} end end}
AineRuntime={protectedPlayer=function() return owner end,connect=function() end,onClose=function() end,spawn=function(fn) fn() end}
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
"""+dispatch+"""
local calls={};local handlers={}
for _,key in ipairs({'hl','k','fling','shoot'}) do handlers[key]=function(arg) calls[#calls+1]={key,arg} end end
local c=AineRuntime.attachPrivateCommands(handlers)
for i,text in ipairs({'hl alpha','hl -r alpha','hl -remove alpha','hl','k -hl','fl -hl','shoot -hl'}) do
 assert(c.receive(20,text,'RBXWhisper:10_20',tostring(i)))
end
assert(#calls==7 and calls[6][1]=='fling' and calls[6][2]=='-hl')
c.busy=true;assert(c.receive(20,'hl -r alpha','RBXWhisper:10_20','busy-edit'))
assert(not c.receive(99,'hl alpha','RBXWhisper:10_99','unauthorized'))
assert(not c.receive(20,'hl alpha','RBXGeneral','public'))
""")
print("PASS: session-only UserId list, duplicate/self/protected checks, unique prefix removal including departed users, ordered batches with removals/errors/departures/deaths/protection and cancellation, rejoin identity, empty-list rejection, close cleanup, hl/-r/-remove and k/fl/shoot -hl dispatch.")
