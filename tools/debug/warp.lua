-- Debug warp: cold boot, New Game, with the game's first scene load patched in RAM to load any scene.
--   emu.py build/dragoon_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='m1001'" --frames 6000
-- SCENE: m<id> map + script (loadScene), s<id> script only, e<id> second script group (311xxx). id = file id - 390000
-- (e: - 310000). Proof flag: the current script id at 0x80131556 (docs/re/scenes.md).
local ram = PCSX.getMemPtr()
local function word(a) a = a % 0x200000 return ram[a] + 256 * ram[a + 1] + 65536 * ram[a + 2] + 16777216 * ram[a + 3] end
local function setword(a, v)
  a = a % 0x200000
  for i = 0, 3 do ram[a + i] = math.floor(v / 256 ^ i) % 256 end
end

local SITE = 0x80017570 -- New Game: jal loadScript / andi $a0, $s1, 0xffff (delay slot)
local ORIG = { 0x0C004C48, 0x3224FFFF }
local TARGET = { m = 0x80012E54, s = 0x80013120, e = 0x80013168 }
local EVENT_SITE, EVENT_ORIG = 0x8001757C, 0x3244FFFF -- delay slot of jal runEvent: andi $a0, $s2, 0xffff

local kind, id, event, choice
local keys, warped_at = {}, nil -- "+key.key": pressed one per 90 frames once the scene has settled (menus)
if SCENE and SCENE ~= "" then
  local name, route = SCENE:match("^([^+]*)+?(.*)$")
  for k in route:gmatch("[^.]+") do keys[#keys + 1] = k end
  kind, id, event, choice = name:match("^([mse])(%d+)_?(%d*)c?(%d*)$")
  if not kind then error("warp.lua: no scene " .. tostring(SCENE)) end
  id, event, choice = tonumber(id), tonumber(event) or 0, tonumber(choice)
end
local CHOICE = 0x80131544 + 2 * 499 -- VM variable 499: the facility a town script shows

local warped, patched, last, reached = not kind, false, nil, false
L.on_frame(function(n)
  if kind and not patched and word(SITE) == ORIG[1] and word(SITE + 4) == ORIG[2] and word(EVENT_SITE) == EVENT_ORIG then
    setword(EVENT_SITE, 0x34040000 + event) -- ori $a0, $zero, event
    setword(SITE, 0x0C000000 + math.floor(TARGET[kind] / 4) % 0x4000000)
    setword(SITE + 4, 0x34040000 + id) -- ori $a0, $zero, id
    patched = true
  end
  if warped and ADVANCE and n % ADVANCE == 0 then L.press("circle", 6) end
  if choice and patched and not warped then
    ram[CHOICE % 0x200000], ram[CHOICE % 0x200000 + 1] = choice % 256, math.floor(choice / 256)
  end
  if patched and not warped then -- VARS='960=7500,300=90': VM variables, e.g. a shop (docs/re/scenes.md)
    for var, v in (VARS or ""):gmatch("(%d+)=(%d+)") do
      local a = (0x80131544 + 2 * tonumber(var)) % 0x200000
      ram[a], ram[a + 1] = v % 256, math.floor(v / 256)
    end
  end
  if not warped then
    if n == 2100 or n == 2406 then L.press("start", 6) end
    if n > 2700 and n % 60 == 0 then L.press("circle", 6) end
    local cur = ram[0x131556] + 256 * ram[0x131557]
    if patched and n > 2700 and cur == id + (kind == "e" and 10000 or 0) then
      warped, warped_at = true, n
      setword(SITE, ORIG[1]) -- op 65 (call another script) runs through the same code
      setword(SITE + 4, ORIG[2])
      setword(EVENT_SITE, EVENT_ORIG)
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
  end
  if warped_at then
    local k = keys[(n - warped_at - 600) / 90 + 1]
    if k then L.press(k, 6) end
  end
  if SCENE_FLAG then
    -- latched: a battle or cutscene script chains on to the next script, which is still a reached scene
    local ok = reached or (warped and ram[SCENE_FLAG % 0x200000] == SCENE_VAL)
    reached = ok
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
