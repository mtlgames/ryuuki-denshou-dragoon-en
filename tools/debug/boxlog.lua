-- Log the window of every string drawn (after warp.lua, needs --debugger):
--   TEXT <script id> <offset> <left> <top> <width> <height> <cursor x> <cursor y> frame <n>
--   WRAP <script id> <x> <y>    a glyph past the window's edge moved to the next line by itself
--   SCROLL <script id> <y>      a line below the window's bottom scrolled it
-- A shot b<script id>_<offset>.png is taken once the window has been quiet for SETTLE frames.
local SETTLE = 40
local ram = PCSX.getMemPtr()
local function u16(a) a = a % 0x200000 return ram[a] + 256 * ram[a + 1] end
local WIN = 0x80131558 -- cursor x, y, left, top, width, height
local seen, last, last_frame = {}, nil, 0

local function script() return u16(0x80131556) end

L.on_exec(0x8001C27C, function() -- textInterpreter(start, end)
  local off = PCSX.getRegisters().GPR.n.a0 % 0x200000 - 0x1129A8
  if off < 0 or off > 0xFFFF then return end
  local id = string.format("%d %04X", script(), off)
  if seen[id] then return end
  seen[id], last, last_frame = true, id, L.frame
  L.log(string.format("TEXT %s %d %d %d %d %d %d frame %d", id, u16(WIN + 4), u16(WIN + 6), u16(WIN + 8), u16(WIN + 10),
    u16(WIN), u16(WIN + 2), L.frame))
end)
L.on_exec(0x8001C110, function() L.log(string.format("WRAP %d %d %d", script(), u16(WIN), u16(WIN + 2))) end)
L.on_exec(0x8001C25C, function() L.log(string.format("SCROLL %d %d", script(), u16(WIN + 2))) end)

L.on_frame(function(n)
  if last and n - last_frame >= SETTLE and u16(0x800A1F50 + 0x12) == u16(0x800A1F50 + 0x16) then -- queue drawn out
    L.shot("b" .. last:gsub(" ", "_") .. ".png")
    last = nil
  end
end)
