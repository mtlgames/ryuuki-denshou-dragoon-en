-- Run a system event (menu, save screen, battle message..) over a visible field (after warp.lua, needs --debugger):
--   --var "SCENE='m1001_0'" --var "CALL='98_7'" [--var "CALLKEYS='down.circle'"] [--var "CALLVARS='214=55,211=99'"]
-- CALL='@E0' runs the warped script itself from that offset (a battle script's victory banner: SCENE='e1000_0').
-- A cold warp straight into those scripts stays black: they expect a scene that has already faded in. CALLKEYS presses
-- a key every 60 frames once the event runs ("-": none), with a shot c<n>.png before each.
local ram = PCSX.getMemPtr()
local SCRIPT, VARS_AT = 0x1129A8, 0x131544
local id, event = CALL:match("^(%d+)_(%d+)$")
local started

local function u16(v) return string.char(v % 256, math.floor(v / 256) % 256) end
local function lit(v) return u16(v) .. "\0\0" end

L.on_exec(0x8001B69C, function() -- runEvent(event)
  local scene = tonumber(SCENE:match("%d+")) + (SCENE:sub(1, 1) == "e" and 10000 or 0)
  if started or L.frame < 2700 or ram[0x131556] + 256 * ram[0x131557] ~= scene then return end
  local s = u16(4) .. u16(4) .. "\x9B\xFF\xFF\xFF\xFF" .. lit(20) .. "\x8C\x8A" .. lit(30)
  for var, v in (CALLVARS or ""):gmatch("(%d+)=(%d+)") do
    s = s .. "\x7C" .. u16(tonumber(var)) .. "\1\0" .. lit(tonumber(v))
  end
  if id then
    s = s .. "\x67" .. lit(tonumber(id)) .. lit(tonumber(event)) -- not 65: it goes through the code warp.lua patched
  else
    s = s .. "\x64" .. u16(tonumber(CALL:match("^@(%x+)$"), 16))
  end
  for i = 1, #s do ram[SCRIPT + i - 1] = s:byte(i) end
  PCSX.getRegisters().GPR.n.a0 = 0
  started = L.frame
  L.log("CALL " .. CALL .. " frame " .. L.frame)
end)

local keys = {}
for k in (CALLKEYS or ""):gmatch("[^.]+") do keys[#keys + 1] = k end
L.on_frame(function(n)
  if not started then return end
  local t = n - started - 200
  if t >= 0 and t % 60 == 0 and keys[t / 60 + 1] and keys[t / 60 + 1] ~= "-" then L.press(keys[t / 60 + 1], 6) end
  if t >= 0 and t % 60 == 50 and t / 60 <= #keys + 1 then L.shot(string.format("c%02d.png", math.floor(t / 60))) end
end)
