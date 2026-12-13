from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

root = Path(__file__).resolve().parents[2]
source = (root / "mm2/updYarhm.txt").read_text(encoding="utf-8")
def section(start, end):
    a = source.index(start)
    return source[a:source.index(end, a)]
knife = section("\tlocal lastKillAll =", "\tlocal autoHunt = false")
shot = section("\tlocal lastShoot =", "\tlocal autoGunGate =")
for code in (knife, shot):
    ast.parse(code)
lua = LuaRuntime()
lua.execute((root / "search for needle/tests/mock.lua").read_text(encoding="utf-8"))
lua.execute("""
unpack=table.unpack
local mt=getmetatable(char);local originalIndex=mt.__index
mt.__index=function(o,k) return originalIndex(o,k) or o:FindFirstChild(k) end
local players=services.Players;players.children={};game.Players=players
p.Name='Local';p.Parent=players
local function player(name,x)
 local who=O('Player',name,players)
 who.Character=O('Model',name..'Character',workspace)
 local h=O('Humanoid','Humanoid',who.Character);h.Health=100;h.MoveDirection=V()
 local r=O('Part','HumanoidRootPart',who.Character);r.CFrame=C(x,0,0);r.AssemblyLinearVelocity=V()
 return who,r,h
end
local target,targetRoot,targetHum=player('Selected',100)
local other,otherRoot=player('Bystander',200)
function players:GetPlayers() return {p,target,other} end
root.CFrame=C(10,0,0);root.CFrame.LookVector=V(0,0,-1)
char.CFrame=C(10,0,0)
function char:PivotTo(cf) self.CFrame=cf end
local pack=O('Backpack','Backpack',p);p.Backpack=pack
function hum:EquipTool(tool) tool.Parent=char;table.insert(char.children,tool) end
local knifeTool=O('Tool','Knife',pack)
local stab=O('RemoteEvent','Stab',knifeTool);knifeTool.Stab=stab
local gun=O('Tool','Gun',pack);local shoot=O('RemoteEvent','Shoot',gun);gun.Shoot=shoot
local env={YARHM_findMurderer=function() return p end,YARHM_findSheriff=function() return p end}
function getgenv() return env end
local clock=10
local function tick() return clock end
local notices={}
local function getNotify() return function(text) notices[#notices+1]=text end end
local function releaseFarm() end
local farmPauseUntil=0;local rs2={Heartbeat=sig()}
local protected=false
AineRuntime={remember=function() end,isProtectedPlayer=function(who) return protected and who==target end,
 connect=function(s,fn) return s:Connect(fn) end,onClose=function() end}
local delays={};local onWait
local task={delay=function(_,fn) delays[#delays+1]=fn end,wait=function(t)
 clock=clock+t;if onWait then onWait() end
end}
CFrame.lookAt=function(position) return C(position) end
local vm=getmetatable(V())
vm.__mul=function(a,b)
 if type(b)=='table' then return V(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end
 return V(a.X*b,a.Y*b,a.Z*b)
end
""" + knife + shot + """
runKnifeKill(target)
assert(#stab.calls==1 and targetRoot.CFrame.Position.X==10 and otherRoot.CFrame.Position.X==200)
assert(knifeTool.Parent==char)
clock=clock+1;protected=true;runKnifeKill(target);assert(#stab.calls==1)
clock=clock+1;protected=false;targetHum.Health=0;runKnifeKill(target);assert(#stab.calls==1)
targetHum.Health=100;clock=clock+1
env.YARHM_findMurderer=function() return other end
runKnifeKill(target);assert(#stab.calls==1)
env.YARHM_findMurderer=function() return p end
clock=clock+1;onKillAllClick()
assert(#stab.calls==2 and otherRoot.CFrame.Position.X==10)
targetRoot.CFrame=C(100,0,0);otherRoot.CFrame=C(200,0,0)
onShootClick(true,target)
assert(#shoot.calls==1 and shoot.calls[1][2].Position.X==100)
assert(gun.Parent==char and char.CFrame.Position.X==10 and not teleportShotBusy)
assert(targetRoot.CFrame.Position.X==100 and otherRoot.CFrame.Position.X==200)
clock=clock+1;protected=true;onShootClick(true,target);assert(#shoot.calls==1)
clock=clock+1;protected=false;targetHum.Health=0;onShootClick(true,target);assert(#shoot.calls==1)
targetHum.Health=100;clock=clock+1
gun.Parent=nil;env.YARHM_findSheriff=function() return other end
onShootClick(true,target);assert(#shoot.calls==1)
gun.Parent=char;env.YARHM_findSheriff=function() return p end
clock=clock+1
local original=target.Character
onWait=function() target.Character=O('Model','Respawn',workspace);onWait=nil end
onShootClick(true,target)
assert(#shoot.calls==1 and char.CFrame.Position.X==10 and not teleportShotBusy)
target.Character=original
clock=clock+1
local keepShooting=true
onWait=function() keepShooting=false;onWait=nil end
onShootClick(true,target,function() return keepShooting end)
assert(#shoot.calls==1 and char.CFrame.Position.X==10 and not teleportShotBusy)
""")

dispatch = section("function AineRuntime.attachPrivateCommands", "function AineRuntime.clone")
lua = LuaRuntime()
lua.execute("""
local owner={UserId=20};local lp={UserId=10};local players={LocalPlayer=lp};owner.Parent=players
local signal={Connect=function() end}
game={GetService=function(_,name) if name=='Players' then return players else return {MessageReceived=signal} end end}
AineRuntime={protectedPlayer=function() return owner end,connect=function() end,onClose=function() end,spawn=function(fn) fn() end}
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
""" + dispatch + """
local calls={}
local c=AineRuntime.attachPrivateCommands({k=function(arg) calls[#calls+1]={'k',arg} end,
 shoot=function(arg) calls[#calls+1]={'shoot',arg} end})
assert(c.receive(20,'k selected','RBXWhisper:10_20','1'))
assert(c.receive(20,'shoot selected','RBXWhisper:10_20','2'))
assert(#calls==2 and calls[1][1]=='k' and calls[2][1]=='shoot' and calls[2][2]=='selected')
assert(c.receive(20,'s selected','RBXWhisper:10_20','shoot-alias'))
assert(#calls==3 and calls[3][1]=='shoot' and calls[3][2]=='selected')
assert(not c.receive(20,'s','RBXWhisper:10_20','missing-shoot-target'))
assert(not c.receive(20,'k','RBXWhisper:10_20','3'))
assert(not c.receive(20,'shoot','RBXWhisper:10_20','4'))
assert(not c.receive(99,'k selected','RBXWhisper:10_99','5'))
assert(not c.receive(20,'shoot selected','RBXGeneral','6'))
""")
helper = section('\t\tlocal function resolveAttackTarget(arg)', '\t\tlocal function commandFling(target, keepGoing)')
lua.execute("""
local function resolveCommandTarget(arg) if arg=='selected' then return arg end end
""" + helper + """
assert(resolveAttackTarget('selected')=='selected')
assert(not pcall(resolveAttackTarget,'-s'))
""")
print("PASS: selected knife attack moves only its target; Kill All still handles all; role/protection/death checks; selected swipe-up shooting equips gun, aims at selected target, restores position and cancels after target respawn; command authentication and missing-target rejection.")
