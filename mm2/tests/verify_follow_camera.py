from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source=(Path(__file__).resolve().parents[1]/"updYarhm.txt").read_text(encoding="utf-8")
a=source.index("function AineRuntime.createFollowCamera(")
code=source[a:source.index("function AineRuntime.attachRoundPeek",a)]
ast.parse(code)
lua=LuaRuntime()
lua.execute("""
local vm={}
function V(x,y,z) return setmetatable({X=x or 0,Y=y or 0,Z=z or 0},vm) end
vm.__add=function(a,b) return V(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end
vm.__sub=function(a,b) return V(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
vm.__index=function(a,key) if key=='Magnitude' then return math.sqrt(a.X*a.X+a.Y*a.Y+a.Z*a.Z) end end
Vector3={zero=V(),new=V}
CFrame={lookAt=function(position,focus) return {Position=position,direction=focus-position} end}
Enum={RenderPriority={Camera={Value=200}},CameraType={Custom='Custom'}}
local function character(x)
 local h={Health=100,AutoRotate=true,moves={},stops=0}
 function h:MoveTo(position) self.moves[#self.moves+1]=position end
 function h:Move(direction) assert(direction==Vector3.zero);self.stops=self.stops+1 end
 local frameMeta={__add=function(frame,offset) return setmetatable({Position=frame.Position+offset},getmetatable(frame)) end}
 local r={Position=V(x),CFrame=setmetatable({Position=V(x),unchanged=true},frameMeta)}
 local c={FindFirstChildOfClass=function() return h end,
 FindFirstChild=function(_,name) if name=='HumanoidRootPart' then return r elseif name=='Head' then return {Position=V(x,2,0)} end end}
 function c:GetPivot() return r.CFrame end
 function c:PivotTo(frame) self.teleports=(self.teleports or 0)+1;r.CFrame=frame;r.Position=frame.Position end
 return c,h,r
end
players={LocalPlayer={}}
local lp=players.LocalPlayer
lp.Character,hum,root=character(0)
target={Parent=players};target.Character,targetHum,targetRoot=character(20)
sheriff={Parent=players};sheriff.Character=character(30)
hero={Parent=players};hero.Character=character(40)
local murderer=target;local gunHolder=sheriff
local alive=true;local busy=false
local blocked={}
local runService={}
function runService:BindToRenderStep(name,priority,fn)
 assert(priority==199);self.name=name;self.update=fn
end
function runService:UnbindFromRenderStep(name) assert(name==self.name);self.update=nil end
workspace={CurrentCamera={CFrame={Position=V(-10,5,0)},CameraType='Custom',CameraSubject=hum}}
game={GetService=function(_,name) return name=='Players' and players or runService end}
local clock=0;os.clock=function() return clock end
local cleanup
local routeReady=true;local routeStops=0
AineRuntime={onClose=function(fn) cleanup=fn end,createFollowNavigator=function()
 return {stop=function() routeStops=routeStops+1 end,step=function(_,_,targetRoot) if routeReady then return targetRoot.Position end end}
end}
local spectator={}
function spectator.stop() spectator.target=nil end
"""+code+"""
local controller=AineRuntime.createFollowCamera(function()
 return murderer==lp and gunHolder or murderer
end,function(who) return alive and not blocked[who] end,spectator,function() return busy end)
local camera=workspace.CurrentCamera
local position=camera.CFrame.Position
local rootFrame=root.CFrame
controller.follow(target)
local beforeWait=routeStops
routeReady=false;runService.update();assert(routeStops==beforeWait and #hum.moves==0)
routeReady=true;runService.update()
assert(hum.moves[1]==targetRoot.Position and camera.CFrame.direction.X==20)
assert(camera.CFrame.Position==position and camera.CameraSubject==hum and camera.CameraType=='Custom')
assert(root.CFrame==rootFrame and hum.AutoRotate==true)
clock=0.2;targetRoot.Position=V(25);runService.update();assert(hum.moves[2]==targetRoot.Position)
targetRoot.Position=V(2);clock=0.4;runService.update();assert(hum.stops==1)
controller.unfollow();camera.CFrame={Position=position};runService.update();assert(camera.CFrame.direction==nil)
assert(controller.toggleAuto());runService.update();assert(camera.CFrame.direction.X==20)
murderer=lp;runService.update();assert(camera.CFrame.direction.X==30)
gunHolder=hero;runService.update();assert(camera.CFrame.direction.X==40)
alive=false;camera.CFrame={Position=position};runService.update()
assert(controller.auto and camera.CFrame.direction==nil and controller.target==nil)
alive=true;runService.update();assert(camera.CFrame.direction.X==40)
controller.follow(target);runService.update();assert(camera.CFrame.direction.X==20)
controller.unfollow();runService.update();assert(camera.CFrame.direction.X==40)
spectator.target=target;camera.CFrame={Position=position};runService.update();assert(camera.CFrame.direction==nil)
spectator.target=nil;busy=true;runService.update();assert(camera.CFrame.direction==nil and controller.auto)
busy=false;runService.update();assert(camera.CFrame.direction.X==40)
controller.unauto();camera.CFrame={Position=position};runService.update();assert(not controller.auto and camera.CFrame.direction==nil)
controller.follow(target);target.Parent=nil;runService.update();assert(controller.target==nil)
target.Parent=players;controller.follow(target)
lp.Character=character(0);runService.update();assert(controller.target==nil)
alive=false;assert(pcall(controller.follow,target));runService.update()
assert(controller.target==target)
controller.unfollow();alive=true
local currentRoot=lp.Character:FindFirstChild('HumanoidRootPart')
targetRoot.Position=V(300);controller.follow(target)
assert(not lp.Character.teleports)
controller.unfollow();targetRoot.Position=V(301);controller.follow(target)
assert(lp.Character.teleports==1 and currentRoot.Position.X==301 and currentRoot.Position.Z==4)
runService.update();assert(lp.Character.teleports==1)
controller.unfollow()
controller.toggleAuto();cleanup();assert(not controller.auto and not runService.update)
""")

a=source.index('function AineRuntime.attachPrivateCommands')
dispatch=source[a:source.index('function AineRuntime.clone',a)]
lua.execute("""
local owner={UserId=20};local lp={UserId=10};local players={LocalPlayer=lp};owner.Parent=players
local signal={Connect=function() end}
game={GetService=function(_,name) if name=='Players' then return players else return {MessageReceived=signal} end end}
AineRuntime={protectedPlayer=function() return owner end,connect=function() end,onClose=function() end,spawn=function(fn) fn() end}
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
"""+dispatch+"""
local calls={}
local c=AineRuntime.attachPrivateCommands({follow=function(arg) calls[#calls+1]={'follow',arg} end,
 unfollow=function() calls[#calls+1]={'unfollow'} end,auto=function() calls[#calls+1]={'auto'} end,
 unauto=function() calls[#calls+1]={'unauto'} end})
assert(c.receive(20,'follow exa','RBXWhisper:10_20','1'))
c.busy=true
for i,command in ipairs({'auto','unauto','unfollow'}) do assert(c.receive(20,command,'RBXWhisper:10_20','stop-'..i)) end
assert(c.busy and #calls==4 and calls[1][2]=='exa')
assert(not c.receive(99,'auto','RBXWhisper:10_99','unauthorized'))
assert(not c.receive(20,'auto','RBXGeneral','public'))
assert(not c.receive(20,'follow','RBXWhisper:10_20','missing'))
assert(not c.receive(20,'auto exa','RBXWhisper:10_20','extra'))
""")
print("PASS: follow works outside active rounds, teleports only beyond 300 studs then walks; native camera priority/subject/type preserved without character rotation; auto selects murderer then sheriff/hero, pauses dead and resumes alive; follow priority, spectator/action pauses, respawn/departure/close cleanup and command authorization.")
