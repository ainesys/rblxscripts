from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source=(Path(__file__).resolve().parents[1]/"updYarhm.txt").read_text(encoding="utf-8")
a=source.index("function AineRuntime.createFollowNavigator()")
code=source[a:source.index("function AineRuntime.createFollowCamera",a)]
ast.parse(code)
lua=LuaRuntime()
lua.execute("""
local vm={}
function V(x,y,z) return setmetatable({X=x or 0,Y=y or 0,Z=z or 0},vm) end
vm.__sub=function(a,b) return V(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
vm.__index=function(v,k) if k=='Magnitude' then return math.sqrt(v.X*v.X+v.Y*v.Y+v.Z*v.Z) end end
Vector3={new=V}
Enum={PathStatus={Success='Success'},PathWaypointAction={Jump='Jump'},Material={Air='Air'}}
local function signal()
 local s={}
 function s:Connect(fn) local c={active=true};function c:Disconnect() self.active=false end;self.fn=fn;self.c=c;return c end
 function s:fire(index) if self.c and self.c.active then self.fn(index) end end
 return s
end
local mode='success';local clock=0
os.clock=function() return clock end
local paths={};local jobs={};local cleanups={}
local service={}
function service:CreatePath(options)
 assert(options.AgentCanJump and options.AgentCanClimb and options.WaypointSpacing==3)
 local path={Blocked=signal()};paths[#paths+1]=path
 function path:ComputeAsync(origin,goal)
  if mode=='error' then error('path error') end
  self.Status=mode=='success' and 'Success' or 'NoPath'
  self.points={{Position=origin},{Position=V(0,0,12)},
   {Position=V(12,0,12),Action='Jump'},{Position=goal}}
 end
 function path:GetWaypoints() return self.points end
 function path:Destroy() self.destroyed=true end
 return path
end
game={GetService=function() return service end}
AineRuntime={spawn=function(fn) jobs[#jobs+1]=fn end,onClose=function(fn) cleanups[#cleanups+1]=fn end}
"""+code+"""
local nav=AineRuntime.createFollowNavigator()
local root={Position=V(0,3,0)};local target={Position=V(20,3,20)}
local hum={FloorMaterial='Ground',Jump=false}
assert(nav.step(hum,root,target)==nil and #jobs==1)
nav.step(hum,root,target);assert(#jobs==1)
table.remove(jobs,1)()
local first=paths[#paths]
local goal=nav.step(hum,root,target)
assert(goal.X==0 and goal.Z==12 and goal~=target.Position)
root.Position=V(0,3,11)
goal=nav.step(hum,root,target)
assert(goal.X==12 and goal.Z==12 and hum.Jump)
hum.Jump=false;nav.step(hum,root,target);assert(not hum.Jump)
first.Blocked:fire(2);assert(nav.path==first)
first.Blocked:fire(3);assert(nav.path==nil and first.destroyed)
assert(nav.step(hum,root,target)==nil and #jobs==1)
table.remove(jobs,1)();assert(nav.path)
clock=0.6;target.Position=V(40,3,20);nav.step(hum,root,target)
assert(#jobs==1)
table.remove(jobs,1)();assert(nav.goal==target.Position)
clock=2.2;hum.Jump=false;nav.step(hum,root,target)
assert(hum.Jump and #jobs==1)
local pending=table.remove(jobs,1)
nav.stop();pending()
assert(nav.waypoints==nil and paths[#paths].destroyed)
mode='no-path';nav.step(hum,root,target);table.remove(jobs,1)()
assert(nav.waypoints==nil)
clock=2.5;nav.step(hum,root,target);assert(#jobs==0)
clock=3.3;nav.step(hum,root,target);assert(#jobs==1)
mode='error';table.remove(jobs,1)();assert(nav.waypoints==nil)
clock=5;mode='success';nav.step(hum,root,target)
local oldJob=table.remove(jobs,1)
local replacement={Position=V(50,3,20)}
nav.step(hum,root,replacement);assert(#jobs==1)
oldJob();assert(nav.waypoints==nil)
table.remove(jobs,1)();assert(nav.goal==replacement.Position)
local active=nav.path
cleanups[1]();assert(active.destroyed and not nav.waypoints and not active.Blocked.c.active)
""")
print("PASS: obstacle waypoints, floor-height tolerance, one jump per waypoint, blocked-ahead replan, target-movement replan, stalled recovery, no-path/error backoff, one active plan, cancelled/outdated async results and close cleanup.")
