# SLF.Mine — runs on world load

# --- Class & Progression ---
scoreboard objectives add slf.class dummy
scoreboard objectives add slf.choose_class trigger
scoreboard objectives add slf.focus_choose trigger
scoreboard objectives add slf.level dummy
scoreboard objectives add slf.exp dummy
# How many times all EXP counts (admin/exp_rate): #exp_rate, 1 unless an admin sets it. slf.exp_seen: a player's EXP when it was last looked at
scoreboard objectives add slf.exp_seen dummy
execute unless score #exp_rate slf.exp_seen matches 1.. run scoreboard players set #exp_rate slf.exp_seen 1
scoreboard objectives add slf.sp_points dummy
scoreboard objectives add slf.boss_kills dummy

# --- Stat Attributes (9 spendable) ---
scoreboard objectives add slf.stat.hp dummy
scoreboard objectives add slf.stat.mp dummy
scoreboard objectives add slf.stat.str dummy
scoreboard objectives add slf.stat.dex dummy
scoreboard objectives add slf.stat.vit dummy
scoreboard objectives add slf.stat.agi dummy
scoreboard objectives add slf.stat.tec dummy
scoreboard objectives add slf.stat.lck dummy
scoreboard objectives add slf.stat.stm dummy

# --- Stat spend triggers (clickable from /function slf:stats/menu) ---
scoreboard objectives add slf.stat_hp trigger
scoreboard objectives add slf.stat_mp trigger
scoreboard objectives add slf.stat_str trigger
scoreboard objectives add slf.stat_dex trigger
scoreboard objectives add slf.stat_vit trigger
scoreboard objectives add slf.stat_agi trigger
scoreboard objectives add slf.stat_tec trigger
scoreboard objectives add slf.stat_lck trigger
scoreboard objectives add slf.stat_stm trigger

# --- Motion Trace: vanilla criterion objectives ---
scoreboard objectives add slf.raw.dmg minecraft.custom:minecraft.damage_dealt
scoreboard objectives add slf.raw.move minecraft.custom:minecraft.sprint_one_cm
scoreboard objectives add slf.raw.evade minecraft.custom:minecraft.jump
scoreboard objectives add slf.raw.def minecraft.custom:minecraft.damage_taken

# --- Motion Trace: delta computation ---
scoreboard objectives add slf.dmg_prev dummy
scoreboard objectives add slf.dmg_delta dummy
scoreboard objectives add slf.move_prev dummy
scoreboard objectives add slf.move_delta dummy
scoreboard objectives add slf.evade_prev dummy
scoreboard objectives add slf.evade_delta dummy
scoreboard objectives add slf.def_prev dummy
scoreboard objectives add slf.def_delta dummy

# --- Skill Focus System ---
scoreboard objectives add slf.focus dummy
scoreboard objectives add slf.focus_stat dummy
scoreboard objectives add slf.sp dummy
scoreboard objectives add slf.threshold dummy

# --- Level 99 Extend (slf.standby = 1) ---
scoreboard objectives add slf.exp_extend dummy
scoreboard objectives add slf.standby dummy
scoreboard objectives add slf.boss_gate dummy
scoreboard objectives add slf.awakened dummy

# --- Mask Data ---
scoreboard objectives add slf.vorpal_soul dummy
scoreboard objectives add slf.karma dummy
scoreboard objectives add slf.karma_timer dummy
scoreboard objectives add slf.bt_kills dummy

# --- Knight Quest ---
scoreboard objectives add slf.knight_quest dummy
scoreboard objectives add slf.knight_trials dummy

# --- Mob Level (set on mob entities at spawn) ---
scoreboard objectives add slf.mob_level dummy
# Level of the SLF mob a player just killed (mob/lv_bit/*, read by mob/kill_process)
scoreboard objectives add slf.kill_lv dummy
# Mahni, the currency (design doc V9). Purses picked up turn into Mahni (mahni/pickup)
scoreboard objectives add slf.mahni dummy
# Quests (quest/*): the accept trigger, and one score per quest (see quest/log)
scoreboard objectives add slf.quest trigger
scoreboard objectives add slf.q.awaken dummy
scoreboard objectives add slf.q.outskirts dummy
scoreboard objectives add slf.q.goblins dummy
scoreboard objectives add slf.q.brute dummy
scoreboard objectives add slf.q.orcs dummy
scoreboard objectives add slf.q.herd dummy
scoreboard objectives add slf.q.daughter dummy
scoreboard objectives add slf.q.cows dummy
scoreboard objectives add slf.q.serpent dummy
scoreboard objectives add slf.q.guardian dummy
scoreboard objectives add slf.q.snake dummy
scoreboard objectives add slf.q.delivery dummy
# A number per player (player/assign_pid). Quest scenes carry their player's number, so each player has their own camp.
scoreboard objectives add slf.pid dummy
# The title of whoever beat the Mud Digger alone, shown before their name (mob/boss/mud_digger/solo)
team add slf.solo_killer
team modify slf.solo_killer prefix {text:"[Solo Killer] ",color:"gold"}
team modify slf.solo_killer seeFriendlyInvisibles false
scoreboard objectives add slf.q.bed dummy
scoreboard objectives add slf.q.antidote dummy
scoreboard objectives add slf.q.watch dummy
scoreboard objectives add slf.q.watch_t dummy
scoreboard objectives add slf.q.bar dummy
scoreboard objectives add slf.q.pickaxe dummy
scoreboard objectives add slf.q.splitblade dummy
scoreboard objectives add slf.q.miner dummy
scoreboard objectives add slf.q.reeds dummy
scoreboard objectives add slf.q.wave dummy
scoreboard objectives add slf.q.thirdrema dummy
# Origin choice at character creation (wanderer/*): 1 Average Joe, 2 Wanderer (shows the warning), 3 confirm Wanderer, 4 show the choice
scoreboard objectives add slf.origin trigger
scoreboard objectives add slf.q.letter dummy
scoreboard objectives add slf.q.book dummy
scoreboard objectives add slf.q.soul dummy
scoreboard objectives add slf.q.horn dummy
scoreboard objectives add slf.wtry dummy
# Shop buy buttons (shop/buy)
scoreboard objectives add slf.shop trigger
# Boss bars (mob/boss/bars); adding one that exists already just fails quietly on /reload
# Bosses that are no longer in the pack (removed from worlds made with older versions)
bossbar remove slf:nightclaw
bossbar remove slf:bilac
bossbar remove slf:oriana
bossbar add slf:lycagon {text:"Lycagon the Nightslayer",color:"dark_purple"}
bossbar set slf:lycagon color purple
bossbar set slf:lycagon style notched_10
bossbar add slf:wethermon {text:"Wethermon the Tombguard",color:"dark_red"}
bossbar set slf:wethermon color red
bossbar set slf:wethermon style notched_10
bossbar add slf:ravenous_snake {text:"Ravenous Snake",color:"gold"}
bossbar set slf:ravenous_snake color yellow
bossbar set slf:ravenous_snake style notched_10
bossbar add slf:humming_lich {text:"Humming Lich",color:"dark_purple"}
bossbar set slf:humming_lich color purple
bossbar set slf:humming_lich style notched_10
bossbar add slf:mud_digger {text:"Mud Digger",color:"dark_green"}
bossbar set slf:mud_digger color green
bossbar set slf:mud_digger style notched_10
bossbar add slf:ctarnidd {text:"Ctarnidd of the Abyss",color:"dark_blue"}
bossbar set slf:ctarnidd color blue
bossbar set slf:ctarnidd style notched_10
bossbar add slf:siegwurm {text:"Siegwurm the Sky Ruler",color:"aqua"}
bossbar set slf:siegwurm color white
bossbar set slf:siegwurm style notched_10

# --- Ignition detection (separate from def_prev) ---
scoreboard objectives add slf.ign.prev dummy

# --- Menus and evolution (triggers work without OP) ---
scoreboard objectives add slf.menu trigger
scoreboard objectives add slf.evolve trigger

# --- Join / death detection ---
scoreboard objectives add slf.leave minecraft.custom:minecraft.leave_game
scoreboard objectives add slf.deaths minecraft.custom:minecraft.deaths

# --- Derived stats: mana pool (MP), max-health bonus (HP), EXP needed for the next level ---
scoreboard objectives add slf.mana dummy
scoreboard objectives add slf.mana_max dummy
scoreboard objectives add slf.hp_applied dummy
scoreboard objectives add slf.exp_next dummy

# --- Temp scratch ---
scoreboard objectives add slf.tmp dummy
scoreboard objectives add slf.lck_save_cd dummy

# --- Misc ---
scoreboard objectives add slf.timer dummy
scoreboard objectives add slf.npc_yaw dummy
scoreboard objectives add slf.hp dummy
scoreboard objectives add slf.venom dummy
scoreboard objectives add slf.marsh_t dummy
scoreboard objectives add slf.marsh_n dummy
scoreboard objectives add slf.hurt dummy
scoreboard objectives add slf.pose dummy
scoreboard objectives add slf.frame dummy
# Where a Goblin Chief is in its war cry (mob/goblin_chief/tick), who has been told about it, and the goblin camps (mob/camp)
scoreboard objectives add slf.cry dummy
scoreboard objectives add slf.cry_told dummy
scoreboard objectives add slf.camp dummy
scoreboard objectives add slf.camp_t dummy
# Where an Almiraj is in its charge (mob/almiraj/tick), and who has been told about its horn
scoreboard objectives add slf.alm dummy
scoreboard objectives add slf.alm_told dummy
# Where a Ground Sheep is in its charge (mob/ground_sheep/tick)
scoreboard objectives add slf.sheep dummy
# Where a Quad Beetle is in its flight, and how many blows its shell still takes (mob/quad_beetle/tick)
scoreboard objectives add slf.beetle dummy
scoreboard objectives add slf.shell dummy
# Empire Bees: ticks until one looks for prey again; a Queen's command and how often she can still call new Hunters
scoreboard objectives add slf.bee dummy
scoreboard objectives add slf.call dummy
scoreboard objectives add slf.brood dummy
# Where General Dullahan is in its charge (mob/general_dullahan/tick)
scoreboard objectives add slf.ride dummy
# Where a Wyvern Zombie is in its pounce or its heap (mob/wyvern_zombie/tick), and which landing spot is its own
scoreboard objectives add slf.wyv dummy
scoreboard objectives add slf.wyv_id dummy
# Which special attack a Crystal Scorpion is in (mob/crystal_scorpion/tick)
scoreboard objectives add slf.scorp dummy
# Holy Water and the curse of the miasma: seconds left (holy/second). The Humming Lich's bodies: ten times their health a tick ago
scoreboard objectives add slf.holy dummy
scoreboard objectives add slf.hex dummy
scoreboard objectives add slf.hp_was dummy
# A Golden Scorpion: what its stuck stinger can still take, its health a tick ago, ticks until it may heal again
scoreboard objectives add slf.gold dummy
scoreboard objectives add slf.gold_hp dummy
scoreboard objectives add slf.moon dummy
# Wild Herbs carried, for the quest tracker
scoreboard objectives add slf.q.herbs dummy
# The white room (start/*)
scoreboard objectives add slf.start_t dummy
scoreboard objectives add slf.start_x dummy
scoreboard objectives add slf.start_y dummy
scoreboard objectives add slf.start_z dummy
# Resting at an inn: seconds since the last hit, from -5
scoreboard objectives add slf.inn_calm dummy
# STR as damage (stats/apply_str), the bites of STM, the shield of VIT (stats/shield)
scoreboard objectives add slf.str_was dummy
scoreboard objectives add slf.stm dummy
scoreboard objectives add slf.stm_max dummy
scoreboard objectives add slf.stm_w dummy
scoreboard objectives add slf.stm_f dummy
scoreboard objectives add slf.dash dummy
scoreboard objectives add slf.fed dummy
scoreboard objectives add slf.shield dummy
scoreboard objectives add slf.calm dummy
scoreboard objectives add slf.dmg_in minecraft.custom:minecraft.damage_taken
scoreboard objectives add slf.dmg_abs minecraft.custom:minecraft.damage_absorbed

tellraw @a[gamemode=creative] {"text":"[SLF] Shangri-La Frontier pack loaded.","color":"gold"}
# An alpha world made before admin/own_monsters existed gets it now
execute if score #alpha slf.exp_seen matches 1 unless score #own slf.mob_level matches -2147483648..2147483647 run scoreboard players set #own slf.mob_level 1
# An alpha world made while EXP still counted 15 times goes back to the normal pace, once (an admin can still set admin/exp_rate afterwards)
execute if score #alpha slf.exp_seen matches 1 unless score #pace slf.exp_seen matches 1 run scoreboard players set #exp_rate slf.exp_seen 1
scoreboard players set #pace slf.exp_seen 1
