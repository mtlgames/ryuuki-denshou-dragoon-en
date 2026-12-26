-- Bulk text viewer (after warp.lua, needs --debugger; run by gallery.py). The warped scene's script is replaced by a
-- small loop of the game's own bytecode; each page (window + strings of the built disc) is written behind it and drawn
-- by the game. PAGES = path of a Lua file returning { {"<page name>", "<hex bytecode for offset 0x100>", <shoot?>}, .. }.
--   SAY <page> <offset>    a string of the page reached the text interpreter
--   WRAP / SCROLL <page>   a glyph wrapped by itself / the window scrolled
--   PAGE <page>            drawn out (shot <page>.png)
local ram = PCSX.getMemPtr()
local SCRIPT, VARS_AT, PAGE_AT = 0x1129A8, 0x131544, 0x100
local DONE, NEXT = 998, 999 -- VM variables: page drawn, page wanted (the loop in gallery.py HEAD)
local SETTLE = 6 -- frames after the last glyph, so that the shot shows the finished buffer
local pages = dofile(ROOT .. PAGES)
local started, k, quiet, current = false, 0, 0, "-"

local function u16(a) return ram[a] + 256 * ram[a + 1] end
local function setvar(n, v) ram[VARS_AT + 2 * n], ram[VARS_AT + 2 * n + 1] = v % 256, math.floor(v / 256) end
local function put(at, hex)
  for i = 0, #hex / 2 - 1 do ram[SCRIPT + at + i] = tonumber(hex:sub(2 * i + 1, 2 * i + 2), 16) end
end

L.on_exec(0x8001B69C, function() -- runEvent(event)
  if started or L.frame < 2700 or u16(0x131556) ~= CARRIER then return end
  put(0, HEAD)
  setvar(DONE, 0)
  setvar(NEXT, 0)
  PCSX.getRegisters().GPR.n.a0 = 0
  started = true
  L.log("GALLERY frame " .. L.frame .. " speed " .. u16(VARS_AT + 38))
end)
L.on_exec(0x8001C27C, function() -- textInterpreter(start, end)
  if k > 0 then
    L.log(string.format("SAY %s %X", current, PCSX.getRegisters().GPR.n.a0 % 0x200000 - SCRIPT))
  end
end)
L.on_exec(0x8001C110, function() if k > 0 then L.log("WRAP " .. current) end end)
L.on_exec(0x8001C25C, function() if k > 0 then L.log("SCROLL " .. current) end end)
-- [Nxxx] looks up the unit on the map, and there is none here: the variable's value is taken as its name record
local unit = 0
L.on_exec(0x80038448, function() unit = PCSX.getRegisters().GPR.n.a0 end)
L.on_exec(0x8001C4C0, function() if k > 0 then PCSX.getRegisters().GPR.n.v0 = unit end end)

L.on_frame(function(n)
  if not started or n < 3000 then return end
  setvar(19, 0) -- text delay: none (line breaks and wraps are the same code at every speed)
  if u16(VARS_AT + 2 * DONE) ~= k or u16(0x0A1F62) ~= u16(0x0A1F66) then quiet = 0 return end
  quiet = quiet + 1
  if quiet < SETTLE then return end
  quiet = 0
  if k > 0 then
    if pages[k][3] then L.shot(current .. ".png") end
    L.log("PAGE " .. current)
  end
  if k == #pages then L.log("GALLERY done") L.stop() return end
  k = k + 1
  current = pages[k][1]
  put(PAGE_AT, pages[k][2])
  setvar(NEXT, k)
end)
