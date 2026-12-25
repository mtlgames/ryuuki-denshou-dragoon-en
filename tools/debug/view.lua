-- String viewer (after warp.lua, needs --debugger): each dialogue box the warped scene opens shows the next VIEW
-- string instead of its own. VIEW = { {"<file id>:<hex offset>", "<hex bytes>"}, ... } (tools/debug/view.py).
-- shortcut: one string per box the scene opens; pick a longer scene (view.py --scene) for more per boot.
local SCRATCH = 0x1129A8 + 0xF000 -- script RAM; scripts are all < 0xF000 bytes
local ram = PCSX.getMemPtr()
local i, last = 0, nil

local function shoot()
  if last then L.shot("v" .. last:gsub(":", "_") .. ".png"); last = nil end
end

L.on_exec(0x8001C27C, function() -- textInterpreter(start, end)
  local r = PCSX.getRegisters().GPR.n
  if ram[r.a0 % 0x200000] == 0x21 then return end -- "!..." strings set the speaker, not the box text
  if L.frame < 2700 or i >= #VIEW then return end
  i = i + 1
  local id, hex = VIEW[i][1], VIEW[i][2]
  local n = #hex / 2
  for k = 0, n - 1 do ram[SCRATCH + k] = tonumber(hex:sub(2 * k + 1, 2 * k + 2), 16) end
  r.a0, r.a1 = 0x80000000 + SCRATCH, 0x80000000 + SCRATCH + n
  L.log("VIEW " .. id .. " frame " .. L.frame)
  last = id
end)

L.on_frame(function(n)
  if n > 2700 and n % 200 == 0 and i > 0 then
    shoot()
    if i >= #VIEW then L.stop() else L.press("circle", 6) end
  end
end)
