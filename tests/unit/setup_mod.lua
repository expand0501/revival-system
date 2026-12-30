-- The whole mod in the fake game (tools\lua-test\world.lua) with an actor that dies as in the engine; used by
-- review_201_full_test.lua. From the probes of docs\reviews\2026-12-29-full-review-2.0.1.md.
local world = require("world")
local U = {}
function U.up(fn, name, value)
  for i=1,250 do local n,v = debug.getupvalue(fn,i) if not n then break end
    if n==name then if value~=nil then debug.setupvalue(fn,i,value) end return v end end
end
-- find local reachable from module functions
function U.find(m, name, seen)
  seen = seen or {}
  local function walk(f)
    if seen[f] then return end seen[f]=true
    for i=1,250 do local n,v=debug.getupvalue(f,i) if not n then break end
      if n==name then return v,f,i end
      if type(v)=="function" and debug.getinfo(v,"S").source==debug.getinfo(f,"S").source then local r,a,b=walk(v) if a then return r,a,b end end
    end
  end
  for _,f in pairs(m) do if type(f)=="function" then local r,a,b=walk(f) if a then return r,a,b end end end
end
local S = { find = U.find, up = U.up }
-- a world with the real mod; the actor's kill follows Entity.cpp:265 + bind_stalker_ext, NPC kills are queued (GE_DIE)
function S.new(o)
  o = o or {}
  local queue = {}
  local ev = { nearest = function() end }
  local W
  local L = o.level or {}
  L.iterate_nearest = L.iterate_nearest or function(pos, r, f)
    for id, e in pairs(W.ids) do if e.online and e.go ~= nil or (e.online and W:handle(id)) then
      local u = W:handle(id)
      if u and u:position():distance_to(pos) <= r then if f(u) then break end end end end
  end
  for _,k in ipairs{"show_weapon","disable_hit","set_snd_volume","set_music_volume","remove_cam_effector","add_cam_effector2","show_indicators","hide_indicators","hide_indicators_safe","add_complex_effector","remove_complex_effector","set_pp_effector_factor","iterate_online_objects","map_change_spot_hint","prefetch_sound"} do L[k] = L[k] or function() end end
  L.is_input_captured = L.is_input_captured or function() return W.input == false end
  L.get_snd_volume = function() return 1 end
  L.get_music_volume = function() return 1 end
  L.vertex_in_direction = function(v) return v end
  L.vertex_position = function() return W.G.vector():set(0,0,0) end
  local w = world.new{ mcm = o.mcm or {}, engine = { level = L, game = o.game or {} }, globals = o.globals, start = o.start, dirs = o.dirs }
  W = w
  w.G.modxml_revival_system.ready = function() return true end
  w.killq = queue if w.G.actor_menu then w.G.actor_menu.set_msg = function(_, s) w.msgs = w.msgs or {} w.msgs[#w.msgs+1] = s end end
  local a = w:e(0)
  a.health = 1
  local f = a.fake
  f.set_health_ex = function(_, v) a.health = v end
  f.change_health = function(_, v) a.health = math.max(0, math.min(1, a.health + v)) end
  f.kill = function(u, k, bypass)
    w.kills = (w.kills or 0) + 1
    if not bypass then
      local fl = { ret_value = true }
      w.G.SendScriptCallback("actor_on_before_death", k and k:id() or 0, fl)
      if fl.ret_value ~= true then w.cancelled = (w.cancelled or 0) + 1 return end
    end
    a.alive = false w.dead_at = w.now
  end
  for k, v in pairs{ disable_hit_marks = function() return false end, is_talking = function() return false end, active_slot = function() return 0 end,
    activate_slot = function() end, item_in_slot = function() end, set_actor_position = function() end, set_actor_direction = function() end,
    is_on_belt = function() return false end, iterate_inventory = function(_, fn) for _, id in ipairs(a.items) do fn(nil, w:handle(id)) end end,
    cast_Actor = function() return { conditions = function() return a.conditions end } end } do f[k] = f[k] or v end
  function w:stalker(o2)
    local n = self:npc(o2) local e = self:e(n) e.health = 1
    local g = e.fake
    g.kill = function(u, k) queue[#queue+1] = { u, k } end
    g.set_health_ex = function(_, v) e.health = v end
    local def = { rank = function() return e.rank or 100 end, wounded = function() return e.wounded or false end, critically_wounded = function() return false end, memory_time = function(_, x) return e.seen_t or w.now end,
      enable_memory_object = function() end, memory_remove_links = function() e.enemy = nil end, best_enemy = function() return e.enemy and w:handle(e.enemy) or nil end,
      best_danger = function() end, active_sound_count = function() return 0 end, in_smart_cover = function() return false end, critically_wounded = function() return false end, animation_count = function() return 0 end, is_body_turning = function() return false end, movement_type = function() return 0 end, target_movement_type = function() return 0 end, path_type = function() return 0 end, memory_visible_objects = function() return {} end, wounded = function() return e.wounded or false end, hit = function() end, invulnerable = function() return e.invulnerable or false end, best_weapon = function() return e.gun and w:handle(e.gun) end,
      motivation_action_manager = function() end, path_completed = function() return true end, get_enemy = function() end, hit = function() end, active_item = function() end,
      relation = function(_, x) local r = e.rel and e.rel[x:id()] if r then return r end local xe = w.ids[x:id()] if xe.side and e.side then return xe.side == e.side and 0 or 2 end return 1 end }
    for k, v in pairs(def) do g[k] = g[k] or v end
    return n
  end
  S.last = w
  function w:flush() local q = queue for i = #q, 1, -1 do end for i = 1, #q do self:kill(q[i][1], q[i][2]) end for i = #q,1,-1 do q[i]=nil end end
  function w:run(ms, step) step = step or 100 for _ = 1, math.ceil(ms/step) do self:flush() self:frame(step) end end
  function w:core(n) return (U.find(self.G.aaa_revival_system, n)) end
  function w:seq() return (U.find(self.G.revival_system_rescue, "seq")) end
  return w
end
return S
