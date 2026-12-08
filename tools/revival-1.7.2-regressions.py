import sys
from pathlib import Path
sys.path.insert(0, str(Path("reports/revival-review-lua").resolve()))
from lupa.luajit20 import LuaRuntime

scripts = Path("mods/revival-system/src/gamedata/scripts")
lua = LuaRuntime()
check = lua.eval("function(code, path) assert(loadstring(code, path)) end")
for asset in sorted(scripts.parent.parent.parent.rglob("*.script")):
    check(asset.read_text(), str(asset))
print("PASS LuaJIT 2.0 compiles all 28 shipped scripts")
lua.globals().source = lambda name: (scripts / (name + ".script")).read_text()
lua.execute(r"""
local function nothing() end
local function load_mod(name, env)
    env = setmetatable(env or {}, {__index = _G})
    local chunk = assert(loadstring(source(name), "@" .. name))
    setfenv(chunk, env)()
    return env
end
local function upvalue(fn, name, replacement)
    for i = 1, 60 do
        local key, value = debug.getupvalue(fn, i)
        if key == name then
            if replacement then debug.setupvalue(fn, i, replacement) end
            return value
        end
    end
    error("missing upvalue " .. name)
end
local function equal(a, b, label)
    assert(a == b, label .. ": " .. tostring(a) .. " ~= " .. tostring(b))
    print("PASS " .. label)
end
local function pos(x, y, z)
    return {x=x, y=y, z=z, distance_to_sqr=function(self, other)
        return (self.x-other.x)^2 + (self.y-other.y)^2 + (self.z-other.z)^2
    end}
end
function vector() return {set=function(_, x,y,z) return pos(x,y,z) end} end
function IsStalker(o, c) return c == 1 or (o and o.stalker) end
function IsWounded() return false end
local ons, servers = {}, {}
local failed_move, failed_debit = nil, false
local now = 0
function time_global() return now end
local sim = {
    object = function(_, id) return servers[id] end,
    teleport_object = function(_, id, gv, lv, v)
        local target = servers[id]
        if target and failed_move ~= gv then
            target.m_game_vertex_id, target.m_level_vertex_id, target.position = gv, lv, v
        end
    end,
    set_switch_online = function(_, id, enable) servers[id].visible = enable end,
}
function alife() return sim end
function alife_object(id) return servers[id] end
level = {
    object_by_id=function(id) return ons[id] end,
    name=function() return "test" end,
    map_remove_object_spot=nothing, map_add_object_spot_ser=nothing,
    get_time_hours=function() return 0 end, get_time_minutes=function() return 0 end
}
game = {translate_string=function(s) return s end, get_game_time=nothing}
dialogs = {who_is_npc=function(_, npc) return npc end}
news_manager = {relocate_money=nothing}
game_object = {enemy=1}
strformat = string.format
revival_system_log = {log=nothing, errf=nothing, err=nothing, dbg=nothing, ctime=nothing, CAUSES={'stalker'}}
db = {actor={
    health=0.01, wallet=1000, money=function(self) return self.wallet end,
    transfer_money=function(self, amount)
        if not failed_debit then self.wallet = self.wallet - amount end
    end,
    set_health_ex=function(self, hp) self.health=hp end
}}
revival_system_dialog = {busy_with=function() return false end, restore_start_dialog=nothing}
revival_system_stash = load_mod("revival_system_stash")
revival_system_theft = load_mod("revival_system_theft")
revival_system_buyback = load_mod("revival_system_buyback")
local buy = revival_system_buyback
buy.set_options({buy_nobeacon=false})
local thief = {
    stalker=true, id=function() return 7 end, character_name=function() return "thief" end,
    alive=function() return true end, is_talking=function(self) return self.talking end,
    relation=function() return 0 end, set_start_dialog=nothing,
    position=function() return pos(80, 0, 0) end,
    level_vertex_id=function() return 4 end, game_vertex_id=function() return 8 end
}
ons[7] = thief
local function bag(id, signal, price)
    servers[id] = {position=pos(60,0,0), m_game_vertex_id=3, m_level_vertex_id=2,
        section_name=function() return "inv_backpack" end}
    return {id=id, x=0, y=0, z=0, t0={}, em=0, stolen={
        id=7, name="thief", signal=signal, price=price, x=60, y=0, z=0, gv=3, lv=2, em=0
    }}
end
local first, second = bag(1,false,100), bag(2,true,200)
local list = {first, second}
upvalue(revival_system_stash.on_game_start, 'load_state')({revival_system_stash={v=1, list=list}})
buy.update(list)
thief.talking = true
buy.text_open(db.actor, thief)
first.stolen.signal = true
buy.update(list)
failed_move = 8
buy.on_pay(db.actor, thief)
equal(db.actor.wallet, 1000, "unverified drop never debits")
assert(second.stolen)
failed_move = nil
failed_debit = true
buy.on_pay(db.actor, thief)
equal(servers[2].m_game_vertex_id, 3, "rejected debit restores hidden box")
assert(second.stolen)
failed_debit = false
buy.on_pay(db.actor, thief)
equal(db.actor.wallet, 800, "pinned second stash charged even after first becomes eligible")
equal(second.stolen, nil, "paid bag returned")
assert(first.stolen and servers[2].visible)
buy.on_pay(db.actor, thief)
equal(db.actor.wallet, 800, "repeating payment never charges again")
equal(buy.text_payment_result(db.actor, thief), "st_revival_system_buy_done", "success reply")
thief.talking = false
buy.update(list)
thief.talking = true
buy.text_open(db.actor, thief)
servers[1] = nil
buy.on_pay(db.actor, thief)
equal(db.actor.wallet, 800, "missing backpack after quote leaves balance alone")
equal(buy.text_payment_result(db.actor, thief), "st_revival_system_buy_unavailable", "failed payment reply")

local rescue = load_mod("revival_system_rescue")
local seq = {savior=12, rescuers={12}}
rescue.set_seq(seq)
equal(rescue.road_savior(), false, "missing sole carrier rejects arrival")
servers[12] = {
    clsid=function() return 1 end, alive=function() return true end,
    character_name=function() return "offline rescuer" end, section_name=function() return "npc" end
}
seq.savior = 12
equal(rescue.road_savior(), true, "living offline carrier survives")
ons[13] = {
    stalker=true, alive=function() return true end, character_name=function() return "replacement" end,
    section=function() return "npc" end
}
equal(rescue.road_savior({dead={[12]=true}, carriers={13}}), true, "ambush replacement carries")
equal(seq.savior, 13, "replacement chosen as savior")

local draw = 0.0001
math.random = function(n) return n and 1 or 1-draw end
CUIScriptWnd = {Update=nothing}
GetARGB = nothing
local road_env
function class(name)
    return function()
        local c = {}
        road_env[name] = setmetatable(c, {__call=function(t)
            return setmetatable({Build=nothing, Say=nothing, Place=nothing,
                fade={Show=nothing, SetTextureColor=nothing}}, {__index=t})
        end})
    end
end
function get_hud() return {AddDialogToRender=nothing, RemoveDialogToRender=nothing} end
function game_ini() return {section_exist=function() return false end} end
function device() return {height=768,width=1024} end
road_env = {}
local road = load_mod("revival_system_road", road_env)
upvalue(road.begin, "full_way", function(_, way) return way end)
upvalue(road.begin, "project", function(_, p) return p.x, p.y end)
local function start_road(f)
    now = 0
    assert(road.begin({way={{x=0,y=0},{x=100,y=0}}}, {secs=3, chance=f}))
    road.update(now)
end
local function finish_road()
    for i = 1, 60 do
        now = now+200
        road_env.RevivalSystemRoad():Update()
        local result = road.update(now)
        if result then return result end
    end
    error("road never finished")
end
start_road(function() return 0 end)
equal(finish_road(), "died", "zero road probability")
start_road(function() return 0.0002 end)
equal(finish_road(), "done", "small positive road probability passes low draw")
start_road(function() return 0.00005 end)
equal(finish_road(), "died", "small positive road probability fails higher draw")
start_road(function(extra) return extra > 0 and 0.00005 or 0.0004 end)
local delay = upvalue(road.update, "delay")
local journey = upvalue(road.update, "J")
journey.delay = 10
for i = 1, 7 do
    now = now+200
    road_env.RevivalSystemRoad():Update()
end
delay(journey)
equal(finish_road(), "died", "ambush delay lowers a tiny positive final chance")
draw = 1
start_road(function() return 1 end)
equal(finish_road(), "done", "100 percent survival includes top draw")
start_road(function() return 0.5 end)
equal(road.update(22001), "died", "watchdog uses final rather than partial chance")

function AddScriptCallback() end
hit = setmetatable({}, {__index=function(_, key) return key end})
bind_stalker_ext = {invulnerable_time=0}
local functions = {
    af_serofim=function(actor, _, _, _, _, flags)
        bind_stalker_ext.invulnerable_time = 10000
        actor.health, flags.ret_value = 0.5, false
    end
}
perk_based_artefacts = {artefact_on_before_death_functions=functions}
grok_actor_damage_balancer = {shit_booster=function(trigger)
    if trigger then functions.af_serofim(db.actor, nil, nil, nil, 42, {ret_value=false}) end
    db.actor.health = -0.01
    return 9, nil, 7
end}
local core = load_mod("aaa_revival_system")
local callbacks = upvalue(core.on_game_start, 'actor_on_first_update')
upvalue(callbacks, 'wrap_revive_artefacts')()
local a,b,c = grok_actor_damage_balancer.shit_booster(true)
equal(db.actor.health, 0.5, "Seraphim health repaired for matching lethal hit")
assert(a == 9 and b == nil and c == 7)
grok_actor_damage_balancer.shit_booster(false)
equal(db.actor.health, -0.01, "subsequent hit gets no Seraphim health")
local before_death = upvalue(upvalue(core.late_start, "register_death"), "actor_on_before_death")
local called = 0
upvalue(before_death, "try_revive", function() called = called+1 return true end)
before_death(42,{ret_value=true})
equal(called, 1, "subsequent death reaches normal rescue decision")
""")

