-- Stress party (after warp.lua): everyone joined, longest class name, level 99, highest stats, long items in every slot.
-- The menus read this RAM, so no save file is needed:
--   --script tools/debug/warp.lua --script tools/debug/stress.lua --var "SCENE='m2012_0+triangle.circle.circle'"
-- STRESS_CLASS / STRESS_ITEMS: other ids (position in the exe-class-item names of script/exe.json).
-- Party record (stride 76, RAM 0x8007A73C): 0 id, 1 name[21], 0x17 class, 0x18 level, 0x23 and 0x2F ten stats (now, max),
-- 0x3C four u16 items. VM variables 190..: 0 the member has joined, 128 not yet (nobody joined hangs the menu).
local ram = PCSX.getMemPtr()
local PARTY, VARS_AT = 0x7A73C, 0x131544
local ITEMS = STRESS_ITEMS or { 133, 89, 67, 65 }
local function u16(a, v) ram[a], ram[a + 1] = v % 256, math.floor(v / 256) end

L.on_frame(function(n)
  if n ~= (STRESS_AT or 3600) then return end
  for k = 0, 14 do
    local r = PARTY + 76 * k
    ram[r + 0x17], ram[r + 0x18] = STRESS_CLASS or 21, 99
    for i = 0, 9 do
      local v = i == 0 and 255 or 99
      ram[r + 0x23 + i], ram[r + 0x2F + i] = v, v
    end
    for i, id in ipairs(ITEMS) do u16(r + 0x3A + 2 * i, id) end
    if k < 13 then u16(VARS_AT + 2 * (190 + k), 0) end
  end
  for i = 0, 133 do -- the bag, 0x8001FFEC: item id * 256 + how many
    u16(VARS_AT + 2 * (600 + i), i < #ITEMS and ITEMS[i + 1] * 256 + 99 or (i + 1) * 256 + 99)
  end
end)
