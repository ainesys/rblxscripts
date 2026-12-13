from pathlib import Path
from lupa import LuaRuntime
from luaparser import ast

source=(Path(__file__).resolve().parents[1]/"updYarhm.txt").read_text(encoding="utf-8")
start=source.index("function AineRuntime.createChatRelay()")
code=source[start:source.index("function AineRuntime.clone",start)]
ast.parse(code)
lua=LuaRuntime()
lua.execute("""
table.clear=function(t) for k in pairs(t) do t[k]=nil end end
local function signal() return {Connect=function() end} end
players={LocalPlayer={UserId=10}}
owner={UserId=20,Parent=players};recipient={UserId=30,Name='Example',Parent=players}
publicMessages={};privateMessages={};errors={};notices={};cleanups={}
local clock=0;os.clock=function() return clock end
local general={SendAsync=function(_,text) publicMessages[#publicMessages+1]=text end}
local private={SendAsync=function(_,text) privateMessages[#privateMessages+1]=text end}
local folder={RBXGeneral=general,['RBXWhisper:30_10']=private}
function folder:FindFirstChild(name) return self[name] end
local command={Enabled=true,PrimaryAlias='whisper'}
local commands={FindFirstChild=function(_,name) if name=='RBXWhisperCommand' then return command end end}
input={TargetTextChannel=private}
chat={MessageReceived=signal(),FindFirstChild=function(_,name)
 if name=='TextChannels' then return folder elseif name=='TextChatCommands' then return commands end
end,FindFirstChildOfClass=function() return input end}
game={GetService=function(_,name) if name=='Players' then return players else return chat end end}
NativeTask={wait=function(seconds) clock=clock+seconds end}
AineRuntime={connect=function() end,onClose=function(fn) cleanups[#cleanups+1]=fn end,
 spawn=function(fn) fn() end,protectedPlayer=function() return owner end}
"""+code+"""
local relay=AineRuntime.createChatRelay()
relay.send('Hello WORLD!')
assert(publicMessages[1]=='Hello WORLD!' and input.TargetTextChannel==general)
relay.priv(recipient,'Private Case!')
assert(privateMessages[1]=='Private Case!' and input.TargetTextChannel==private)
relay.send('Still private');assert(privateMessages[2]=='Still private' and #publicMessages==1)
recipient.Parent=nil
assert(not pcall(relay.send,'No public fallback') and #publicMessages==1)
recipient.Parent=players;relay.unpriv()
relay.send('Public again');assert(publicMessages[2]=='Public again' and input.TargetTextChannel==general)
folder['RBXWhisper:30_10']=nil
NativeTask.wait=function(seconds)
 clock=clock+seconds
 folder['RBXWhisper:10_30']=private
end
relay.priv(recipient,'New channel message')
assert(publicMessages[3]=='/whisper @Example' and privateMessages[3]=='New channel message')
assert(input.TargetTextChannel==private)
folder['RBXWhisper:10_30']=nil;NativeTask.wait=function(seconds) clock=clock+seconds end
assert(not pcall(relay.priv,recipient,'Never public'))
assert(publicMessages[#publicMessages]=='/whisper @Example')
relay.unpriv()
local previousPrivateCount=#privateMessages
NativeTask.wait=function(seconds)
 clock=clock+seconds;relay.unpriv();folder['RBXWhisper:10_30']=private
end
relay.priv(recipient,'Cancelled private message')
assert(relay.recipient==nil and input.TargetTextChannel==general and #privateMessages==previousPrivateCount)
local commandCalls={}
local c=AineRuntime.attachPrivateCommands({
 chat=relay.send,
 priv=function(prefix,text) assert(prefix=='exa');relay.priv(recipient,text) end,
 unpriv=relay.unpriv,
 error=function(message) errors[#errors+1]=message end,
 notice=function(message) notices[#notices+1]=message end,
 k=function(arg) commandCalls[#commandCalls+1]=arg end
})
local function receive(text,id,who,channel)
 return c.receive(who or 20,text,channel or 'RBXWhisper:10_20',id)
end
assert(receive('chat','toggle-on') and c.relay[20])
assert(receive('MiXeD  Spacing!','echo-1'))
assert(publicMessages[#publicMessages]=='MiXeD  Spacing!')
local count=#publicMessages
assert(not receive('MiXeD  Spacing!','echo-1') and #publicMessages==count)
assert(receive('..','dots') and publicMessages[#publicMessages]=='..')
assert(receive('k someone','literal-command') and publicMessages[#publicMessages]=='k someone')
assert(#commandCalls==0)
local echoCount=#publicMessages
assert(receive('/K Someone','escaped-command') and commandCalls[1]=='someone')
assert(c.relay[20] and #publicMessages==echoCount)
assert(receive('/..','escaped-repeat') and commandCalls[2]=='someone')
assert(not receive('/doesnotexist','unknown-command') and #publicMessages==echoCount)
assert(not receive('/','empty-command') and #publicMessages==echoCount)
assert(not receive('/k someone','bad-escape',99,'RBXWhisper:10_99'))
assert(not receive('/k someone','wrong-escape',20,'RBXWhisper:20_30'))
assert(#commandCalls==2)
assert(receive('Normal TEXT','after-command') and publicMessages[#publicMessages]=='Normal TEXT')
assert(not receive('PUBLIC MUST NOT ECHO','public',20,'RBXGeneral'))
assert(not receive('Wrong whisper','wrong',20,'RBXWhisper:20_30'))
assert(not receive('Unauthorized','unauthorized',99,'RBXWhisper:10_99'))
assert(not receive('Local loop','self',10))
c.public=true
assert(not receive('chat','public-toggle',20,'RBXGeneral'))
assert(not receive('unpriv','public-reset',20,'RBXGeneral'))
assert(not receive('priv exa SECRET','public-priv',20,'RBXGeneral'))
folder['RBXWhisper:10_30']=private
assert(receive('/priv ExA Keep THIS Case!','private-send'))
assert(privateMessages[#privateMessages]=='Keep THIS Case!')
assert(receive('Private follow-up','private-follow') and privateMessages[#privateMessages]=='Private follow-up')
assert(receive('/unpriv','reset') and input.TargetTextChannel==general)
assert(receive('Back to PUBLIC','public-follow') and publicMessages[#publicMessages]=='Back to PUBLIC')
assert(receive('priv exa','missing-body') and #errors==1)
assert(receive('/chat','toggle-off') and not c.relay[20])
assert(not receive('No longer echoed','disabled'))
assert(receive('chat','toggle-on-again'))
players.LocalPlayer.Name='ScriptAccount'
local greeting=AineRuntime.attachPrivateCommands({ready=relay.public})
local function greet(text,id,sender,channel)
 return greeting.receive(sender or 20,text,channel or 'RBXGeneral',id)
end
relay.priv(recipient,'Keep private mode')
local recipientBefore=relay.recipient
local inputBefore=input.TargetTextChannel
local privateCount=#privateMessages
local publicCount=#publicMessages
greeting.busy=true
assert(not greeting.public)
assert(greet('Hey @SCRIPTACCOUNT!','mention'))
assert(publicMessages[#publicMessages]=='ScriptAccount ready at your service!!!')
assert(relay.recipient==recipientBefore and input.TargetTextChannel==inputBefore and #privateMessages==privateCount)
assert(not greet('Hey @SCRIPTACCOUNT!','mention') and #publicMessages==publicCount+1)
assert(not greet('ScriptAccountExtra','substring'))
assert(not greet('ScriptAccount','unauthorized',99))
assert(not greet('ScriptAccount','self',10))
assert(not greet('ScriptAccount','whisper',20,'RBXWhisper:10_20'))
assert(greet('scriptaccount','plain'))
greeting.admins[30]=true
assert(greet('ScriptAccount','admin',30))
greeting.denied[30]=true
assert(not greet('ScriptAccount','revoked',30))
for _,fn in ipairs(cleanups) do fn() end
assert(not c.relay[20])
""")
print("PASS: whisper-only relay toggle, original case/spacing, literal text versus slash commands/repeat while relaying, duplicates/auth/loop rejection, private prefix routing, whisper creation, no public fallback, unpriv resets input/output to general, missing arguments and close cleanup.")
