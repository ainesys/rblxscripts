from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

root=Path(__file__).resolve().parents[2]
source=(root/"mm2/updYarhm.txt").read_text(encoding="utf-8")
a=source.index("function AineRuntime.huntKnifeAttack(")
code=source[a:source.index("function AineRuntime.createFollowNavigator",a)]
ast.parse(code)
lua=LuaRuntime()
lua.execute((root/"search for needle/tests/mock.lua").read_text(encoding="utf-8"))
lua.execute("""
local players=services.Players;players.children={};game.Players=players;p.Parent=players
function p:GetNetworkPing() return 0.05 end
local function player(name,x)
 local who=O('Player',name,players);who.Character=O('Model',name..'Char',workspace)
 local h=O('Humanoid','Humanoid',who.Character);h.Health=100;h.WalkSpeed=16;h.MoveDirection=V(1,0,0)
 local r=O('Part','HumanoidRootPart',who.Character);r.CFrame=C(x,0,0);r.AssemblyLinearVelocity=V(10,0,0)
 return who,h,r
end
local target,targetHum,targetRoot=player('First',100)
local other,otherHum,otherRoot=player('Second',140)
local protected=player('Protected',10)
local sheriff=player('Sheriff',5)
function players:GetPlayers() return {p,target,other,protected,sheriff} end
local roles={[target]='Innocent',[other]='Innocent',[sheriff]='Sheriff',[protected]='Innocent'}
local pack=O('Backpack','Backpack',p)
local knife=O('Tool','Knife',pack)
local stab=O('RemoteEvent','Stab',knife)
local events=O('Folder','Events',knife);local thrown=O('RemoteEvent','KnifeThrown',events)
function hum:EquipTool(tool) tool.Parent=char;table.insert(char.children,tool) end
hum.WalkSpeed=22;hum.MoveDirection=V()
root.CFrame=C();root.AssemblyLinearVelocity=V()
local wall=false
RaycastParams={new=function() return {} end}
function workspace:Raycast() if wall then return {Instance={IsDescendantOf=function() return false end}} end end
local env={};function getgenv() return env end
local clock=10;os.clock=function() return clock end
local cleanups={};local noticed={}
AineRuntime={connect=function(s,fn) return s:Connect(fn) end,onClose=function(fn) cleanups[#cleanups+1]=fn end,
 isProtectedPlayer=function(who) return who==protected end,remember=function() end}
local following={calls={}}
function following.follow(who) following.target=who;following.calls[#following.calls+1]=who end
function following.unfollow() following.target=nil end
local murderer=true;local busy=false;local interrupted=false
local function alive(who)
 local h=who.Character and who.Character:FindFirstChildOfClass('Humanoid')
 return who.Parent==players and h and h.Health>0
end
"""+code+"""
local cooldown=AineRuntime.huntKnifeAttack(knife,char,root,target)
assert(cooldown==1 and #thrown.calls==1)
local nearLead=thrown.calls[1][2].Position.X-100
assert(nearLead>6 and nearLead<8)
targetRoot.CFrame=C(200,0,0)
AineRuntime.huntKnifeAttack(knife,char,root,target)
assert(thrown.calls[2][2].Position.X-200>nearLead)
knife.attr.ThrowSpeed=300
AineRuntime.huntKnifeAttack(knife,char,root,target)
assert(thrown.calls[3][2].Position.X-200<thrown.calls[2][2].Position.X-200)
wall=true;assert(AineRuntime.huntKnifeAttack(knife,char,root,target)==nil and #thrown.calls==3)
wall=false;targetRoot.CFrame=C(5,0,0)
assert(AineRuntime.huntKnifeAttack(knife,char,root,target)==0.35 and #stab.calls==1)
local hunter=AineRuntime.createKnifeHunter(following,{
 alive=alive,role=function(who) return roles[who] end,isMurderer=function() return murderer end,
 busy=function() return busy end,interrupted=function() return interrupted end,
 prepare=function() end,notice=function(text) noticed[#noticed+1]=text end})
hunter.start(target);assert(hum.WalkSpeed==18)
hb:Fire();assert(following.target==target and knife.Parent==char)
clock=10.2;hb:Fire();assert(#stab.calls==2)
clock=10.3;hb:Fire();assert(#stab.calls==2 and #following.calls==1)
clock=10.7;hb:Fire();assert(#stab.calls==3)
hunter.stop();assert(hum.WalkSpeed==22 and not following.target)
assert(not pcall(hunter.start,protected))
murderer=false;assert(not pcall(hunter.start,target));murderer=true
busy=true;assert(not pcall(hunter.start,target));busy=false
hunter.start();clock=11;hb:Fire();assert(hunter.target==target)
-- A successful attack request alone does not advance the target.
clock=12;hb:Fire();assert(hunter.target==target)
targetHum.Health=0;clock=12.2;hb:Fire();assert(hunter.target==other)
roles[other]='Hero';clock=12.4;hb:Fire();assert(not hunter.active and hum.WalkSpeed==22)
roles[other]='Innocent';otherHum.Health=100
hunter.start(other);clock=13;hb:Fire();assert(hunter.target==other)
other.Parent=nil;following.target=nil;clock=13.2;hb:Fire();assert(not hunter.active)
other.Parent=players;hunter.start(other);clock=14;hb:Fire()
hum.Health=0;clock=14.2;hb:Fire();assert(not hunter.active and hum.WalkSpeed==22)
hum.Health=100;hunter.start(other);clock=15;hb:Fire()
interrupted=true;clock=15.2;hb:Fire();assert(not hunter.active and hum.WalkSpeed==22)
interrupted=false;hunter.start(other);clock=16;hb:Fire()
following.target=sheriff;clock=16.2;hb:Fire();assert(not hunter.active and following.target==sheriff)
hunter.start(other);clock=17;hb:Fire()
for _,fn in ipairs(cleanups) do fn() end
assert(not hunter.active and hum.WalkSpeed==22 and not following.target)
""")
print("PASS: distance/velocity/ping throw lead, tool-speed calibration, line-of-sight checks, close slashes, knife equip/cooldowns, follow reuse, speed 18/restoration, innocent sequencing only after observed death, hero/protected exclusion, named target, death/leave/interruption/close cleanup.")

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
local calls={}
local c=AineRuntime.attachPrivateCommands({hunt=function(arg) calls[#calls+1]={'hunt',arg} end,
 unhunt=function() calls[#calls+1]={'unhunt'} end})
assert(c.receive(20,'hunt','RBXWhisper:10_20','all'))
assert(c.receive(20,'hunt example','RBXWhisper:10_20','named'))
c.busy=true;assert(c.receive(20,'unhunt','RBXWhisper:10_20','stop'))
assert(#calls==3 and calls[1][2]=='' and calls[2][2]=='example' and c.busy)
assert(not c.receive(99,'hunt','RBXWhisper:10_99','unauthorized'))
assert(not c.receive(20,'hunt','RBXGeneral','public'))
assert(not c.receive(20,'unhunt example','RBXWhisper:10_20','extra'))
""")
print("PASS: named and all-innocent hunt commands authenticate normally; unhunt remains available during a busy command.")
