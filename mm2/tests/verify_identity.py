from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source = (Path(__file__).resolve().parents[1] / "updYarhm.txt").read_text(encoding="utf-8")
start = source.index("AineRuntime.isMM2 =")
code = source[start:source.index("function AineRuntime.remember", start)]
ast.parse(code)
lua = LuaRuntime()
lua.execute("""
files = {}; writes = 0; lookups = 0
players = {}
function players:GetPlayerByUserId(id) return self[id] end
function players:GetUserIdFromNameAsync(name)
 lookups = lookups + 1
 if name == 'ExampleAccount' then return 42 end
 error('not found')
end
game = {GameId=66654135, GetService=function() return players end}
function readfile(path) if failRead then error('read failed') end; return files[path] end
function writefile(path, value)
 if failWrite then error('write failed') end
 writes = writes + 1
 files[path] = corruptWrite and 'invalid' or value
end
function isfile(path) return files[path] ~= nil end
AineRuntime = {}
""")
load = lua.eval("function(code) AineRuntime={}; assert(load(code))() end")
load(code)
lua.execute("""
local other={UserId=11}; local owner={UserId=42}
players[42] = owner
assert(AineRuntime.isMM2)
assert(AineRuntime.identityStatus.state=='unconfigured')
assert(AineRuntime.protectedPlayer()==nil)
assert(AineRuntime.isProtectedPlayer(other))
local ok = AineRuntime.saveProtectedIdentity(' @ExampleAccount ')
assert(ok and writes==1 and lookups==1)
assert(files['YARHM-protected-user.txt']=='42')
assert(AineRuntime.protectedPlayer()==owner)
assert(not AineRuntime.isProtectedPlayer(other))
AineRuntime.whitelistPlayer(other)
assert(AineRuntime.isProtectedPlayer(other))
players[42]=nil; AineRuntime.clearProtectedPlayer(owner)
assert(AineRuntime.protectedPlayer()==nil)
players[42]={UserId=42,Name='RenamedAccount'}
assert(AineRuntime.protectedPlayer()==players[42])
""")
load(code)
lua.execute("""
assert(AineRuntime.identityStatus.state=='ready')
assert(AineRuntime.protectedPlayer()==players[42])
assert(not AineRuntime.isProtectedPlayer({UserId=11}))
assert(writes==1 and lookups==1)
assert(not AineRuntime.saveProtectedIdentity(''))
assert(not AineRuntime.saveProtectedIdentity('MissingAccount'))
failWrite=true
assert(not AineRuntime.saveProtectedIdentity('99'))
assert(AineRuntime.protectedPlayer()==players[42])
failWrite=false; corruptWrite=true
assert(not AineRuntime.saveProtectedIdentity('99'))
assert(AineRuntime.protectedPlayer()==players[42])
corruptWrite=false
""")
load(code)
lua.execute("""
assert(AineRuntime.identityStatus.state=='unconfigured')
assert(AineRuntime.protectedPlayer()==nil)
assert(AineRuntime.saveProtectedIdentity('42'))
AineRuntime.closed=true
assert(not AineRuntime.saveProtectedIdentity('99'))
files['YARHM-protected-user.txt']=nil
writefile=nil
""")
load(code)
lua.execute("""
local ok,message=AineRuntime.saveProtectedIdentity('42')
assert(not ok and message:find('support'))
assert(AineRuntime.protectedPlayer()==nil)
game.GameId=123
""")
load(code)
lua.execute("assert(not AineRuntime.isMM2)")
print("PASS: local save/reload, no repeated username lookup, rename/rejoin, whitelist, missing/corrupt files, failed writes/readback, unavailable storage, cancellation and game detection.")
