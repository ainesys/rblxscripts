from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source=(Path(__file__).resolve().parents[1]/"updYarhm.txt").read_text(encoding="utf-8")
a=source.index("function AineRuntime.createAutoGunGate(")
gate_code=source[a:source.index("function AineRuntime.createHackerList",a)]
a=source.index("\tlocal autoGrab = false\n\tlocal autoGrabElapsed")
loop_code=source[a:source.index("\n\tlocal function farmCombatActive",a)]
ast.parse(gate_code);ast.parse(loop_code)
lua=LuaRuntime()
lua.execute("""
function signal()
 local s={callbacks={}}
 function s:Connect(fn) self.callbacks[#self.callbacks+1]=fn;return {Disconnect=function() end} end
 function s:fire(...) for _,fn in ipairs(self.callbacks) do fn(...) end end
 return s
end
local start=signal();local finish=signal();local heartbeat=signal()
local events={RoundStart=start,RoundEndFade=finish}
local gameplay={FindFirstChild=function(_,name) return {IsA=function() return true end,OnClientEvent=events[name]} end}
local function humanoid() return {Health=100,Died=signal()} end
local hum=humanoid()
local char={FindFirstChildOfClass=function() return hum end,FindFirstChild=function() end}
local bag={FindFirstChild=function() end}
local lp={Character=char,FindFirstChildOfClass=function() return bag end}
local players={LocalPlayer=lp}
game={Players=players,GetService=function() return players end}
local recordDead=false;local inRound=true
function getgenv() return {YARHM_isDeadInRound=function() return recordDead end,
 YARHM_isAliveInRound=function() return inRound and not recordDead end} end
local cleanups={}
AineRuntime={connect=function(s,fn) return s:Connect(fn) end,onClose=function(fn) cleanups[#cleanups+1]=fn end}
"""+gate_code+"""
local autoGunGate=AineRuntime.createAutoGunGate(gameplay)
local changed=0;autoGunGate.changed=function() changed=changed+1 end
assert(autoGunGate.ready())
local firstGeneration=autoGunGate.generation
hum.Health=0;hum.Died:fire();assert(not autoGunGate.ready() and autoGunGate.paused)
assert(autoGunGate.generation>firstGeneration)
hum=humanoid();recordDead=false;inRound=false
assert(not autoGunGate.ready()) -- lobby respawn must not clear the death latch
start:fire();recordDead=true;inRound=false
assert(not autoGunGate.ready() and autoGunGate.waiting)
recordDead=false;inRound=true
assert(autoGunGate.ready() and not autoGunGate.paused)
recordDead=true;assert(not autoGunGate.ready()) -- MM2 can report death with humanoid health still 100
recordDead=false;assert(not autoGunGate.ready())
start:fire();assert(autoGunGate.ready())
finish:fire();assert(not autoGunGate.ready())
start:fire();assert(autoGunGate.ready())
assert(changed>=6)
local rs2={Heartbeat=heartbeat}
local autoHunt,autoGrabBusy,flingBusy,teleportShotBusy=false,false,false,false
local farmCombat={busy=false}
local function tick() return 10 end
local jobs={};local attempts=0
local task={spawn=function(fn) jobs[#jobs+1]=fn end,wait=function() end}
local function onGrabGunClick(_,guard) if not guard or guard() then attempts=attempts+1 end end
workspace={FindFirstChild=function() return true end}
"""+loop_code+"""
autoGrab=true;heartbeat:fire(0.5);assert(#jobs==1)
hum.Health=0;hum.Died:fire()
table.remove(jobs,1)();assert(attempts==0 and not autoGrabBusy and autoGrab)
hum=humanoid();recordDead=false;inRound=false
heartbeat:fire(1);assert(#jobs==0)
start:fire();heartbeat:fire(1);assert(#jobs==0)
inRound=true;heartbeat:fire(0.5);assert(#jobs==1)
table.remove(jobs,1)();assert(attempts==1)
-- New round invalidates an already queued pickup even with the same character.
heartbeat:fire(0.5);assert(#jobs==1)
start:fire();table.remove(jobs,1)();assert(attempts==1)
heartbeat:fire(0.5);table.remove(jobs,1)();assert(attempts==2)
-- Turning the feature off while paused must survive future round starts.
hum.Health=0;hum.Died:fire();autoGrab=false
hum=humanoid();start:fire();heartbeat:fire(1)
assert(#jobs==0 and not autoGrab)
autoGrab=true;heartbeat:fire(0.5);table.remove(jobs,1)();assert(attempts==3)
for _,fn in ipairs(cleanups) do fn() end
AineRuntime.closed=true;assert(not autoGunGate.ready())
""")
print("PASS: repeated death/round resume, lobby respawn remains paused, health and MM2 death flags, delayed round data, enabled intent versus manual off, old-round queued pickup cancellation, close cleanup and pickup loop integration.")
