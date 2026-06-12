import argparse
import asyncio
import logging
import os
import re
import secrets
import sqlite3
import struct
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def server_path(*parts: str) -> str:
    return os.path.join(BASE_DIR, *parts)


def runtime_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return BASE_DIR


def default_db_path() -> str:
    if getattr(sys, "frozen", False):
        return os.path.join(runtime_dir(), "server", "data.sqlite3")
    return os.path.join(runtime_dir(), "data.sqlite3")


def server_res_path(*parts: str) -> str:
    return server_path("res", *parts)


def client_core_config_path(filename: str) -> str:
    return server_res_path("config", "client_core", filename)


CMD_GET_AUTH_PIC = 101
CMD_MAIN_LOGIN_IN = 103
CMD_COMMEND_ONLINE = 105
CMD_RANGE_ONLINE = 106
CMD_CREATE_ROLE = 107
CMD_LOGIN_IN = 1001
CMD_LIST_MAP_PLAYER = 1002
CMD_LEAVE_MAP = 1003
CMD_ENTER_MAP = 1004
CMD_GET_MORE_USERINFO = 1006
CMD_WALK = 1009
CMD_SET_ROLE_FLAG = 1012
CMD_INIT_USER_INFO = 1015
CMD_CHECK_STRING = 1018
CMD_CAREER_RESELECTED = 1019
CMD_CHANGE_NICK_NAME = 1023
CMD_AUTO_ALLOCATE_ATTRPOINTS = 1024
CMD_ALLOCATE_ATTRPOINTS = 1027
CMD_USER_LEVELUP = 1028
CMD_SEEPLAYER_SERVER_ID = 1016
CMD_PERSON_STATUS_CHANGE_NOTICE = 1030
CMD_SET_NOT_ADD_POINT = 1031
CMD_RESET_WALK_INFO = 1034
CMD_EXP_TREE_STATUS = 1036
CMD_VIP_GET_SESSION = 1040
CMD_CHANGE_CLOTH = 1105
CMD_BAG_GETEDRESSEDCLOTH = 1106
CMD_BAG_GETEQUIP = 1102
CMD_BAG_GET_ITEMLIST = 1109
CMD_BAG_RESET_ATTR_POINT = 1115
CMD_TASK_GET_ALL_TASK_INFO = 1161
CMD_TASK_SUBMIT_BUFFER_AND_ACCEPT_TASK = 1162
CMD_TASK_SUBMIT_BUFFER_AND_NODE = 1163
CMD_TASK_SUBMIT_BUFFER = 1165
CMD_TASK_GET_SERVER_BUFFER = 1166
CMD_TASK_GET_LOOP_TASK = 1169
CMD_ACTIVITY_GET_BUFF = 1167
CMD_TITLE_LIST_REQUEST = 1200
CMD_TITLE_EQUIP = 1201
CMD_BATTLE_INVITE = 1300
CMD_BATTLE_ACCEPT = 1301
CMD_BATTLE_TRIGGER = 1304
CMD_BATTLE_START = 1305
CMD_BATTLE_RES_LOAD_PROGRESS = 1306
CMD_BATTLE_RES_LOAD_PROGRESS_NOTICE = 1316
CMD_BATTLE_BEGIN_NOTICE = 1307
CMD_BATTLE_INIT_STATE = 1317
CMD_BATTLE_ROUND_ACTION = 1308
CMD_BATTLE_ROUND_USE_ITEM = 1309
CMD_BATTLE_ROUND_ACTION_RETURN = 1310
CMD_BATTLE_ROUND_SYNC_INFO_RETURN = 1311
CMD_BATTLE_ROUND_ACT_NOTICE = 1313
CMD_PERSON_SET_WALK_STEP = 1314
CMD_BATTLE_OVER_DATA_PVE = 1318
CMD_BATTLE_OVER_NOTICE = 1319
CMD_BATTLE_REFUSE = 1320
CMD_BATTLE_CANCEL = 1336
CMD_BATTLE_ROUND_USE_CAPTURE_ITEM = 1338
CMD_BATTLE_ROUND_CALL_PET = 1339
CMD_BATTLE_MODULE_EXIT_REPORT = 1344
CMD_MAP_GET_MONSTERS = 1350
CMD_MAP_MONSTER_BATTLE = 1351
CMD_PET_CHANGE_FLAG = 1551
CMD_PET_CHANGE_NICK = 1552
CMD_PET_GETINFO = 1553
CMD_PET_GETLIST = 1554
CMD_PET_FOLLOW = 1558
CMD_STORAGE_PET_LIST = 1559
CMD_GET_HOUSE_PET_COUNT = 1564
CMD_PET_RESET_ATTR_POINT = 1565
CMD_PERSON_PET_RESET_ATTRIBUTE = 1586
CMD_SET_PET_ATTRIBUTE_FLAG = 1587
CMD_SKILL_ADD = 1600
CMD_SKILL_PET_ADD = 1601
CMD_SKILL_GETLIST = 1602
CMD_AUTO_PET_ALLOCATE_ATTRPOINTS = 1603
CMD_SKILL_DEL = 1604
CMD_SKILL_PET_DEL = 1605
CMD_PET_ALLOCATE_ATTRPOINTS = 1606
CMD_SKILL_UNLOCK_PET = 1607
CMD_BATTLE_SET_SKILL_LEVEL = 1608
CMD_SKILL_EXP_SHARE = 1609
CMD_GET_XING = 1610
CMD_PET_LIST_CHANGE_FLAG = 1611
CMD_GET_RAND_RANGE = 1706
CMD_TREASURE_GET_SERVER_TREASURES = 1904
CMD_MAZE_GET_STATE = 1909
CMD_MAIL_GETLIST = 1952
CMD_GET_NEW_VIP_REWARD_STATUS = 1974
CMD_HOUSE_GET_INFO = 2000
CMD_HOUSE_EXP_CHANGE = 2001
CMD_HERO_GETMAPCUT_SERVER = 2100
CMD_GET_MALL_MONEY = 3200
CMD_GET_MALL_ITEMSINFO = 3201
CMD_GET_MALL_ITEMINFO = 3202
CMD_BUY_MALL_ITEM = 3203
CMD_DO_PET_REINCARNATION = 4003

HEADER_LEN = 18
MAX_PACKET_LEN = 8 * 1024 * 1024
TASK_BUFFER_LEN = 128
INITIAL_TASK_ID = 1
INITIAL_TASK_END_NODE_ID = 1
CREATE_ROLE_MAP_ID = 11101
CREATE_ROLE_POS_X = 351
CREATE_ROLE_POS_Y = 335
INITIAL_MAP_ID = 11102
INITIAL_POS_X = 400
INITIAL_POS_Y = 200
POST_TUTORIAL_MAP_ID = 11104
POST_TUTORIAL_POS_X = 554
POST_TUTORIAL_POS_Y = 253
TASK_STATE_DISABLE_FINISH = 2
TASK_SUMMARY_XML_PATH = server_res_path("task", "summary.xml")
TASK_XML_DIR = server_res_path("task", "xml2")
TASK_BUFFER_MAX_STEPS = 10
TASK_BUFFER_MONSTER_ID_OFFSET = 1 + TASK_BUFFER_MAX_STEPS + 36
TASK_BUFFER_MONSTER_COUNT_OFFSET = 1 + TASK_BUFFER_MAX_STEPS + 40
TASK_BUFFER_MONSTER_TARGET_COUNT_OFFSET = 1 + TASK_BUFFER_MAX_STEPS + 41
TASK_OUTPUT_TYPE_PERSON_PROPERTY = 1
TASK_OUTPUT_TYPE_ITEM = 2
TASK_OUTPUT_TYPE_PET = 3
TASK_OUTPUT_TYPE_EQUIP = 4
TASK_OUTPUT_TYPE_ROLE_SKILL = 5
TASK_OUTPUT_TYPE_HONOR = 6
TASK_OUTPUT_TYPE_APPLICATION = 7
TASK_OUTPUT_TYPE_TEMP_ITEM = 10
TASK_REWARD_ALWAYS_OUTPUT_ID = 255
TASK_PERSON_PROP_XIAOMEE = 50001
TASK_PERSON_PROP_EXP_UNASSIGN = 50002
TASK_PERSON_PROP_EXP_ASSIGN = 50003
TASK_PERSON_PROP_SKILL_EXP_UNASSIGN = 50004
ROLE_FLAG_CREATE = 1 << 1
ROLE_FLAG_NORMAL = 1 << 3
ROLE_FLAG_DRESS_MODE = 1 << 15
DEFAULT_ROLE_FLAG = ROLE_FLAG_NORMAL
DEFAULT_PROFESSION = 1
UNSELECTED_PROFESSION = 0
CREATE_STONE_ITEM_IDS = (120001, 120002, 120003, 120004)
INITIAL_CLOTH_EQUIP_PARTS = (1, 2, 3, 4)
PROFESSION_EXTRA_INITIAL_CLOTHES = {
    1: (130013,),
}
DEFAULT_HONOR_ID = 0
LEGACY_DEFAULT_HONOR_IDS = (1, 2, 3)
PROFESSION_INITIAL_HONOR_IDS = {
    1: 1,
    2: 7,
    3: 13,
    4: 19,
    5: 25,
}
LEGACY_PROFESSION_INITIAL_HONOR_IDS = {
    1: 2,
    2: 8,
    3: 14,
    4: 20,
    5: 26,
}
INITIAL_ATTR_POINTS = 30
ATTR_POINTS_PER_LEVEL = 4
AUTO_ATTR_POINT_WEIGHTS = (1, 1, 1, 1, 1)
BASE_STAMINA = 0
BASE_STRENGTH = 0
BASE_ENDURANCE = 0
BASE_AGILITY = 0
BASE_INTELLIGENCE = 0
BASE_HEALTH = 100
BASE_MANA = 20
BASE_ATTACK = 20
BASE_DEFENSE = 20
BASE_MAGIC_DEFENSE = 1
BASE_SPEED = 20
BASE_SPIRIT = 100
BASE_RECOVERY = 100
BASE_HIT = 0
BASE_DODGE = 0
BASE_CRITICAL = 0
BASE_COUNTER = 0
DEFAULT_MALL_PRICE = 100
DEFAULT_MALL_VIP_PRICE = 80
DEFAULT_MALL_MAX_LIMIT = 99
DEFAULT_MALL_TOTAL_COUNT = 9999
PET_STATUS_DEPOT = 0
PET_STATUS_IDLE = 1
PET_STATUS_WAIT = 2
PET_STATUS_BATTLE = 3
PET_STATUS_ASSIST = 4
PET_STOREHOUSE_LIST_LOCATION = 10000
PET_BAG_STATUSES = (
    PET_STATUS_IDLE,
    PET_STATUS_WAIT,
    PET_STATUS_BATTLE,
    PET_STATUS_ASSIST,
)
PET_REINCARNATION_BASE_LEVEL = 50
PET_REINCARNATION_LEVEL_STEP = 5
PET_REINCARNATION_MAX_REQUIRED_LEVEL = 95
PET_REINCARNATION_MAX_DEGREE = 10
PET_REINCARNATION_GROWTH_NUMERATOR = 103
PET_REINCARNATION_GROWTH_DENOMINATOR = 100
PET_REINCARNATION_SKILL_LEVEL = 1
PET_REINCARNATION_ROLE_SKILL_ID = 100009
PET_TALENT_SKILL_DB_LEVEL = 99
PET_TALENT_SKILL_MARKER_EXP = 1
PET_TALENT_SKILL_MAX_LEVEL = 10
PET_INITIAL_ATTR_POINTS = 0
PET_ATTR_POINTS_PER_LEVEL = 1
PET_RESET_ATTRIBUTE_FLAG_INDEX = 8
PET_RESET_ATTRIBUTE_FLAG_DIRECT = PET_RESET_ATTRIBUTE_FLAG_INDEX
PET_RESET_ATTRIBUTE_FLAG_MASK = 1 << PET_RESET_ATTRIBUTE_FLAG_INDEX
PET_RESET_ATTRIBUTE_FLAG = PET_RESET_ATTRIBUTE_FLAG_DIRECT | PET_RESET_ATTRIBUTE_FLAG_MASK
PET_MAX_LEVEL = 99
PET_STAT_POINT_SCALE = 5
PET_LEVEL_GROWTH_POINTS_NUMERATOR = 45
PET_LEVEL_GROWTH_POINTS_DENOMINATOR = 1000
MALL_MODULE_XML_PATH = server_res_path("config", "mallmodule.xml")
COMMODITY_XML_PATH = server_res_path("config", "commodity.xml")
EQUIP_XML_PATH = server_res_path("config", "equip.xml")
PROFESSION_XML_PATH = server_res_path("config", "professtion.xml")
TITLE_XML_PATH = server_res_path("config", "titles.xml")
PET_XML_PATH = client_core_config_path("pet.xml")
MYMAPS_XML_PATH = server_res_path("config", "mymaps.xml")
MAP_XML_INFO_XML_PATH = server_res_path("config", "map_xml_info.xml")
MAP_XML_DIR = server_res_path("map")
MONSTERS_XML_PATH = server_res_path("config", "monsters.xml")
BEAST_GROUP_XML_PATH = client_core_config_path("beast_group.xml")
NPC_SKILLS_XML_PATH = server_res_path("config", "npcSkills.xml")
SKILL_XML_PATH = client_core_config_path("skill.xml")
BATTLE_ACTION_LIST_XML_PATH = client_core_config_path("battle_action_list.xml")
DEFAULT_ROLE_SKILL_LEVEL = 1
DEFAULT_ROLE_SKILL_EXP = 0
DEFAULT_TASK_REWARD_PET_LEVEL = 1
DEFAULT_TASK_REWARD_PET_GROW_VALUE = 200
DEFAULT_TASK_REWARD_PET_TALENT_SKILL_COUNT = 2
DEFAULT_SKILL_BASE_EXP = 1800
MAX_ROLE_SKILL_LEVEL = 10
SKILL_LEVEL_EXP_RATIOS = (0, 1, 4, 11, 25, 46, 74, 102, 137, 179)
PET_STYLE_MAGIC = 2
BATTLE_TYPE_PVE = 1
BATTLE_RESULT_WIN = 1
BATTLE_RESULT_LOSE = 2
DEFAULT_BATTLE_BGM_ID = 1
DEFAULT_BATTLE_MONSTER_TYPE_ID = 5
DEFAULT_BATTLE_MONSTER_GROUP_ID = 5
DEFAULT_BATTLE_MONSTER_REFRESH_ID = 1
DEFAULT_BATTLE_MONSTER_COUNT = 1
MAP_MONSTER_TYPE_NO_MONSTER = -1
MAP_MONSTER_TYPE_SHOW_MONSTER = 0
MAP_MONSTER_TYPE_UNVISIBLE_MONSTER = 1
PERSON_STATUS_TYPE_TEAM = 0
PERSON_STATUS_TYPE_NORMAL = 1
PERSON_STATUS_TYPE_PK = 2
PERSON_NORMAL_STATUS_FREE = 1
PERSON_NORMAL_STATUS_BATTLE = 2
RANDOM_MAP_BATTLE_ENCOUNTER_RATE = 10
DEFAULT_BATTLE_REWARD_EXP = 20
DEFAULT_BATTLE_SKILL_REWARD_EXP = 10
DEFAULT_BATTLE_MONSTER_HP = 120
DEFAULT_BATTLE_MONSTER_ATTACK_DAMAGE = 18
DEFAULT_BATTLE_MONSTER_SPEED = 55
DEFAULT_BATTLE_ROUND_SYNC_DELAY_SECONDS = 4.5
MAX_BATTLE_ROUND_SYNC_DELAY_SECONDS = 15.0
BATTLE_ROUND_SYNC_BASE_DELAY_SECONDS = 1.8
BATTLE_ROUND_SYNC_ACTION_DELAY_SECONDS = 1.35
BATTLE_ROUND_SYNC_LOOP_DELAY_SECONDS = 0.75
BATTLE_AUTO_ACTION_ID = 1000000
BATTLE_ROLE_DOUQI_SKILL_ID = 107
BATTLE_ROLE_CHASE_SKILL_ID = 102
BATTLE_ROLE_POHUN_SKILL_ID = 501
BATTLE_PET_CHASE_SKILL_ID = 5102
BATTLE_PET_BENGYA_SKILL_ID = 5103
BATTLE_PET_POHUN_SKILL_ID = 5501
BATTLE_SINGLE_MAGIC_SKILL_IDS = (
    2001, 2002, 2003, 2004,
    7001, 7002, 7003, 7004,
)
BATTLE_T_SHAPE_MAGIC_SKILL_IDS = (
    2005, 2006, 2007, 2008,
    7005, 7006, 7007, 7008,
)
BATTLE_ALL_MAGIC_SKILL_IDS = (
    2009, 2010, 2011, 2012,
    7009, 7010, 7011, 7012,
)
BATTLE_MAGIC_SKILL_IDS = (
    BATTLE_SINGLE_MAGIC_SKILL_IDS
    + BATTLE_T_SHAPE_MAGIC_SKILL_IDS
    + BATTLE_ALL_MAGIC_SKILL_IDS
)
BATTLE_MAGIC_SHAPE_NONE = 0
BATTLE_MAGIC_SHAPE_SINGLE = 1
BATTLE_MAGIC_SHAPE_T_SHAPE = 2
BATTLE_MAGIC_SHAPE_ALL = 3
BATTLE_MAGIC_CASTER_NORMAL = 0
BATTLE_MAGIC_CASTER_STAFF_MAGE_PRIEST = 1
BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY = 2
BATTLE_WEAPON_STAFF = 3
BATTLE_PROFESSION_MAGE = 3
BATTLE_PROFESSION_PRIEST = 4
BATTLE_PROFESSION_BLACK_MAGE_VALUES = (7, 128)
BATTLE_PROFESSION_HOLY_WORD_VALUES = (8, 256)
BATTLE_RACE_UNDEAD = 7
BATTLE_MAGIC_BASE_DAMAGE_TABLES: Dict[Tuple[int, int], Tuple[int, ...]] = {
    (BATTLE_MAGIC_SHAPE_SINGLE, BATTLE_MAGIC_CASTER_NORMAL): (
        415, 715, 1015, 1315, 1615, 1915, 2215, 2515, 2815, 3115,
    ),
    (BATTLE_MAGIC_SHAPE_SINGLE, BATTLE_MAGIC_CASTER_STAFF_MAGE_PRIEST): (
        524, 904, 1283, 1663, 2042, 2422, 2801, 3181, 3560, 3940,
    ),
    (BATTLE_MAGIC_SHAPE_SINGLE, BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY): (
        620, 1068, 1517, 1965, 2414, 2862, 3311, 3759, 4208, 4656,
    ),
    (BATTLE_MAGIC_SHAPE_T_SHAPE, BATTLE_MAGIC_CASTER_NORMAL): (
        249, 429, 609, 789, 969, 1149, 1329, 1509, 1689, 1869,
    ),
    (BATTLE_MAGIC_SHAPE_T_SHAPE, BATTLE_MAGIC_CASTER_STAFF_MAGE_PRIEST): (
        314, 542, 770, 998, 1225, 1453, 1681, 1908, 2136, 2364,
    ),
    (BATTLE_MAGIC_SHAPE_T_SHAPE, BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY): (
        372, 641, 910, 1179, 1448, 1717, 1986, 2255, 2525, 2794,
    ),
    (BATTLE_MAGIC_SHAPE_ALL, BATTLE_MAGIC_CASTER_NORMAL): (
        166, 286, 406, 526, 646, 766, 886, 1006, 1126, 1246,
    ),
    (BATTLE_MAGIC_SHAPE_ALL, BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY): (
        248, 427, 606, 786, 965, 1145, 1324, 1503, 1683, 1862,
    ),
}
BATTLE_MAGIC_ATTACK_BOOST_DENOMINATORS: Dict[int, Tuple[int, ...]] = {
    BATTLE_MAGIC_CASTER_STAFF_MAGE_PRIEST: (
        11, 44, 77, 110, 143, 176, 209, 242, 275, 308,
    ),
    BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY: (
        100, 390, 685, 975, 1270, 1560, 1855, 2145, 2440, 2730,
    ),
}
BATTLE_MAGIC_SPIRIT_BOOST_DENOMINATORS = (
    123, 143, 163, 183, 203, 223, 243, 263, 283, 303,
)
BATTLE_HOLY_UNDEAD_MULTIPLIERS = (
    1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4, 1.45, 1.5, 1.55,
)
BATTLE_PET_HP_SUCK_ATTACK_SKILL_ID = 8701
BATTLE_ROLE_BASE_SKILL_ID = 10
BATTLE_ROLE_STANDBY_SKILL_ID = 8
BATTLE_PET_STANDBY_SKILL_ID = 5008
BATTLE_ROLE_DEFENSE_SKILL_ID = 701
BATTLE_PET_DEFENSE_SKILL_ID = 5701
BATTLE_PET_BASE_SKILL_IDS = (5010, BATTLE_PET_DEFENSE_SKILL_ID)
BATTLE_ACTION_TYPE_PHYSICS_ATTACK = 1
BATTLE_ACTION_TYPE_MP_ATTACK = 2
BATTLE_ACTION_TYPE_DEFENSE = 3
BATTLE_ACTION_TYPE_HP_RECOVER = 4
BATTLE_ACTION_TYPE_STATE_DEFENSE = 5
BATTLE_ACTION_TYPE_HP_SUCK_MAGIC = 6
BATTLE_ACTION_TYPE_MAGIC = 7
BATTLE_ACTION_TYPE_INVALID_STATE = 8
BATTLE_ACTION_TYPE_DEFENSE_STATE = 9
BATTLE_ACTION_TYPE_STANDBY = 14
BATTLE_ACTION_TYPE_HP_SUCK_ATTACK = 15
BATTLE_ACTION_TYPE_ESCAPE = 16
BATTLE_ACTION_APPLY_TARGET_SELF = 1
BATTLE_UNIT_ROLE = 1
BATTLE_UNIT_PET = 2
BATTLE_UNIT_MONSTER = 3
BATTLE_SIDE_PLAYER = 1
BATTLE_SIDE_MONSTER = 2
BATTLE_POS_FRONT_CENTER = 0
BATTLE_POS_FRONT_RIGHT = 1
BATTLE_POS_FRONT_LEFT = 2
BATTLE_POS_BACK_CENTER = 5
BATTLE_T_SHAPE_NEARBY_POSITIONS = {
    0: (1, 2, 5),
    1: (3, 0, 6),
    2: (0, 4, 7),
    3: (1, 8),
    4: (2, 9),
    5: (6, 7, 0),
    6: (8, 5, 1),
    7: (5, 9, 2),
    8: (6, 3),
    9: (7, 4),
}
BATTLE_OPPONENT_FRONT_POSITIONS = (0, 1, 2, 3, 4)
BATTLE_OPPONENT_BACK_POSITIONS = (5, 6, 7, 8, 9)
BATTLE_OPPONENT_POSITIONS = BATTLE_OPPONENT_FRONT_POSITIONS + BATTLE_OPPONENT_BACK_POSITIONS
BATTLE_PROTECTOR_NONE = 0
BATTLE_STATE2_ESCAPE_SUCCESS = 0x01
BATTLE_STATE2_INJURED = 0x08
BATTLE_STATE2_DEFENSE = 0x10
BATTLE_STATE2_CRITICAL = 0x0400
BATTLE_REAL_STAT_BASE = 1500.0
BATTLE_REAL_STAT_SCALE = 0.3
BATTLE_NORMAL_ATTACK_FACTOR = 3.5
BATTLE_DEFENSE_FACTOR = 3.1
BATTLE_CRITICAL_CRYSTAL_MULTIPLIER = 1.15
BATTLE_CRITICAL_RATE_MAX = 100
BATTLE_RACE_MULTIPLIERS: Dict[Tuple[int, int], float] = {}
LEVEL_EXP_XML_PATH = client_core_config_path("level_exp.xml")
MAX_MAP_POS = 5000
POLICY_RESPONSE = (
    b'<?xml version="1.0"?>'
    b'<!DOCTYPE cross-domain-policy SYSTEM '
    b'"http://www.adobe.com/xml/dtds/cross-domain-policy.dtd">'
    b"<cross-domain-policy>"
    b'<allow-access-from domain="*" to-ports="*" />'
    b"</cross-domain-policy>\x00"
)


@dataclass(frozen=True)
class Packet:
    cmd: int
    user_id: int
    seq: int
    error: int
    body: bytes


@dataclass(frozen=True)
class MallCommodityInfo:
    commodity_id: int
    item_ids: Tuple[int, ...]
    item_counts: Tuple[int, ...]
    item_type: int = 0
    category: int = 0
    price: int = DEFAULT_MALL_PRICE
    vip_price: int = DEFAULT_MALL_VIP_PRICE
    novip_price: int = DEFAULT_MALL_PRICE
    gift_money_num: int = 0
    must_vip: int = 0
    max_limit: int = DEFAULT_MALL_MAX_LIMIT
    total_count: int = DEFAULT_MALL_TOTAL_COUNT
    current_count: int = 0
    is_valid: int = 1
    flag: int = 0


@dataclass(frozen=True)
class GameServer:
    online_id: int
    ip: str
    port: int
    user_count: int = 1
    friends: int = 0


@dataclass
class TaskState:
    task_id: int
    cur_node_id: int = 0
    finish_count: int = 0
    first_finish_time: int = 0
    expend_item_id: int = 0
    expend_item_count: int = 0
    opt_time: int = 0
    buffer: bytes = b"\x00" * TASK_BUFFER_LEN


@dataclass(frozen=True)
class TaskReward:
    role_exp: int = 0
    exp_tree: int = 0
    skill_tree_exp: int = 0
    xiaomee: int = 0
    item_counts: Tuple[Tuple[int, int], ...] = ()
    equip_counts: Tuple[Tuple[int, int], ...] = ()
    pet_counts: Tuple[Tuple[int, int], ...] = ()
    role_skill_levels: Tuple[Tuple[int, int], ...] = ()
    honor_ids: Tuple[int, ...] = ()
    application_flags: int = 0


@dataclass(frozen=True)
class PetMetadata:
    nick: str
    race: int
    physique: int
    strength: int
    endurance: int
    quick: int
    intelligence: int
    earth: int
    water: int
    fire: int
    wind: int
    grow_value: int
    talent_skill_ids: Tuple[int, ...] = ()
    battle_skill_weights: Tuple[Tuple[int, int], ...] = ()


@dataclass(frozen=True)
class TaskBattleCondition:
    task_id: int
    node_id: int
    parent_node_ids: Tuple[int, ...]
    battle_id: int
    target_count: int


@dataclass(frozen=True)
class BattleResultTaskInfo:
    task_id: int
    node_id: int
    monster_type_id: int
    monster_count: int
    monster_target_count: int
    opponent_count: int = 0
    opponent_target_count: int = 0
    target_skill_used_times: int = 0


TaskParentNodeMap = Dict[int, Dict[int, Tuple[int, ...]]]


@dataclass
class ItemStack:
    good_id: int
    grid_id: int
    count: int


@dataclass
class EquipItem:
    unique_id: int
    good_id: int
    grid_id: int
    level: int = 1
    equipped: bool = False
    fashion_equipped: bool = False


@dataclass
class PetSkill:
    skill_id: int
    level: int = 1
    experience: int = 0


@dataclass
class RoleSkill:
    skill_id: int
    level: int = DEFAULT_ROLE_SKILL_LEVEL
    experience: int = DEFAULT_ROLE_SKILL_EXP


@dataclass
class RoleSkillState:
    user_id: int
    skill_tree_exp: int = 0


@dataclass(frozen=True)
class SkillMetadata:
    base_exp: int
    phase_levels_by_job: Dict[int, Tuple[int, ...]]
    mp_cost_by_job: Dict[int, Tuple[int, int]]
    damage_ratios: Tuple[float, ...] = ()


@dataclass(frozen=True)
class BattleActionMetadata:
    action_type: int
    apply_target: int
    apply_avatar: int
    earth: int = 0
    water: int = 0
    fire: int = 0
    wind: int = 0


@dataclass
class PetInfo:
    pet_id: int
    type_id: int
    race: int
    nick: str
    level: int
    status: int
    flag: int = 0
    experience: int = 0
    physique: int = 0
    strength: int = 0
    endurance: int = 0
    quick: int = 0
    intelligence: int = 0
    attr_point_remain: int = 0
    attr_point_applied: int = 0
    attr_point_physique: int = 0
    attr_point_strength: int = 0
    attr_point_endurance: int = 0
    attr_point_quick: int = 0
    attr_point_intelligence: int = 0
    hp: int = 0
    mp: int = 0
    earth: int = 0
    water: int = 0
    fire: int = 0
    wind: int = 0
    injury_lv: int = 0
    hp_max: int = 0
    mp_max: int = 0
    attack_value: int = 0
    defense_value: int = 0
    speed: int = 0
    spirit: int = 0
    resume: int = 0
    hit_rate: int = 0
    avoid_rate: int = 0
    bisha: int = 0
    fight_back: int = 0
    grow_value: int = 0
    reincarnation_degree: int = 0
    additional_growth: int = 0
    skills: Tuple[PetSkill, ...] = ()


@dataclass
class HouseState:
    user_id: int
    tree_exp: int = 0
    experience: int = 0


@dataclass(frozen=True)
class MapMonsterSpawn:
    refresh_id: int
    group_id: int
    type_id: int
    pos_x: int
    pos_y: int
    count: int


@dataclass(frozen=True)
class BeastGroupMonster:
    type_id: int
    pos_idx: int
    level: int = 1
    nick: str = ""
    hp_coefficient: int = 1000


@dataclass(frozen=True)
class BattleRoundAction:
    pet_id: int
    apt_is_opponent: int
    apt_pos: int
    action_type: int
    action_level: int


@dataclass(frozen=True)
class BattleTurnEntry:
    action: Optional[BattleRoundAction] = None
    monster: Optional["BattleMonsterState"] = None


@dataclass
class BattleMonsterState:
    pet_id: int
    type_id: int
    pos_idx: int
    nick: str = ""
    level: int = 1
    hp: int = DEFAULT_BATTLE_MONSTER_HP
    hp_max: int = DEFAULT_BATTLE_MONSTER_HP
    mp: int = 0
    mp_max: int = 0


@dataclass(frozen=True)
class BattleUnit:
    side: int
    unit_type: int
    user_id: int
    pet_id: int
    pos_idx: int
    level: int
    speed: int
    attack_value: int
    defense_value: int
    race: int
    earth: int
    water: int
    fire: int
    wind: int
    critical: int
    base_damage: int
    base_skill_id: int
    standby_skill_id: int
    profession: int = 1
    magic_attack: int = 0
    magic_defense: int = 0
    spirit: int = BASE_SPIRIT
    weapon_type: int = 0
    monster: Optional[BattleMonsterState] = None


@dataclass(frozen=True)
class BattleTarget:
    side: int
    user_id: int
    pet_id: int
    pos_idx: int
    level: int
    defense_value: int
    race: int
    earth: int
    water: int
    fire: int
    wind: int
    magic_defense: int = 0
    spirit: int = BASE_SPIRIT
    monster: Optional[BattleMonsterState] = None


@dataclass(frozen=True)
class BattleDamageResult:
    damage: int
    critical: bool = False


@dataclass(frozen=True)
class BattleActionLoopResult:
    attacker_user_id: int
    attacker_pet_id: int
    target_user_id: int
    target_pet_id: int
    action_type: int
    action_level: int
    state1: int = 0
    state2: int = 0
    change_hp: int = 0
    change_mp: int = 0
    increase_hp: int = 0
    rebound_state: int = 0
    rebound_hp: int = 0
    rebound_mp: int = 0
    use_item_id: int = 0
    display_action_type: int = 0


@dataclass(frozen=True)
class BattleActionResult:
    loops: Tuple[BattleActionLoopResult, ...]
    split_loops_as_same_sequence: bool = False
    actor_hp_change: int = 0
    actor_mp_change: int = 0


@dataclass(frozen=True)
class BattleRoleSkillReward:
    skill: RoleSkill
    experience: int


@dataclass
class BattleState:
    user_id: int
    battle_user_id: int
    timestamp: int
    group_id: int = DEFAULT_BATTLE_MONSTER_GROUP_ID
    refresh_id: int = DEFAULT_BATTLE_MONSTER_REFRESH_ID
    monster_type_id: int = DEFAULT_BATTLE_MONSTER_TYPE_ID
    initialized: bool = False
    completed: bool = False
    escaped: bool = False
    monster_hp: int = DEFAULT_BATTLE_MONSTER_HP
    monsters: List[BattleMonsterState] = field(default_factory=list)
    round_actions: List[BattleRoundAction] = field(default_factory=list)
    role_action_skill_counts: Dict[int, int] = field(default_factory=dict)
    last_released_skill_by_pet_id: Dict[int, Tuple[int, int]] = field(default_factory=dict)
    selected_skill_by_pet_id: Dict[int, Tuple[int, int]] = field(default_factory=dict)
    defending_pet_ids: Set[int] = field(default_factory=set)
    defending_unit_keys: Set[Tuple[int, int]] = field(default_factory=set)
    awaiting_round_sync: bool = False
    pending_round_sync_delay_seconds: float = DEFAULT_BATTLE_ROUND_SYNC_DELAY_SECONDS


@dataclass
class RoleProfile:
    user_id: int
    nick: str
    flag: int = DEFAULT_ROLE_FLAG
    flag2: int = 0
    vip_level: int = 0
    vip_energy: int = 0
    vip_begin: int = 0
    vip_end: int = 0
    hero_cup_team_id: int = 0
    color: int = 0xFFFFFF
    reg_time: int = 0
    race: int = 1
    profession: int = DEFAULT_PROFESSION
    profession_pharse: int = 0
    honor_id: int = DEFAULT_HONOR_ID
    xiaomee: int = 1000
    pk_point: int = 0
    energy: int = 100
    level: int = 1
    experience: int = 0
    stamina: int = BASE_STAMINA
    strength: int = BASE_STRENGTH
    endurance: int = BASE_ENDURANCE
    agility: int = BASE_AGILITY
    intelligence: int = BASE_INTELLIGENCE
    remaining_points: int = INITIAL_ATTR_POINTS
    health: int = BASE_HEALTH
    mana: int = BASE_MANA
    earth: int = 0
    water: int = 0
    fire: int = 0
    wind: int = 0
    injured_level: int = 0
    change_body_id: int = 0
    map_id: int = INITIAL_MAP_ID
    map_type: int = 0
    pos_x: int = INITIAL_POS_X
    pos_y: int = INITIAL_POS_Y
    base_action: int = 0
    adv_action: int = 0
    direction: int = 0
    battle_in_front: int = 0
    team_id: int = 0
    team_member_index: int = 0
    is_team_registered: int = 0
    team_status: int = 0
    pk_status: int = 0
    status: int = PERSON_NORMAL_STATUS_FREE
    auto_hp: int = 0
    auto_mp: int = 0
    max_health: int = BASE_HEALTH
    max_mana: int = BASE_MANA
    attack: int = BASE_ATTACK
    defense: int = BASE_DEFENSE
    magic_defense: int = BASE_MAGIC_DEFENSE
    speed: int = BASE_SPEED
    spirit: int = BASE_SPIRIT
    recovery: int = BASE_RECOVERY
    hit: int = BASE_HIT
    dodge: int = BASE_DODGE
    critical: int = BASE_CRITICAL
    counter: int = BASE_COUNTER
    poison_resist: int = 0
    stone_resist: int = 0
    sleep_resist: int = 0
    curse_resist: int = 0
    confusion_resist: int = 0
    forget_resist: int = 0
    continue_login_days: int = 1
    follow_pet_id: int = 0


@dataclass(frozen=True)
class EquipStats:
    level: int = 1
    color_id: int = 0
    valid_day: int = 0
    duration_max: int = 100
    duration: int = 100
    hp_max: int = 0
    mp_max: int = 0
    attack: int = 0
    mattact: int = 0
    defense: int = 0
    mdefense: int = 0
    speed: int = 0
    spirit: int = 0
    resume: int = 0
    hit: int = 0
    dodge: int = 0
    crit: int = 0
    fightback: int = 0
    rpoison: int = 0
    rlithification: int = 0
    rlethargy: int = 0
    rinebriation: int = 0
    rconfusion: int = 0
    roblivion: int = 0
    earth: int = 0
    water: int = 0
    fire: int = 0
    wind: int = 0
    crystal_attr: int = 0
    bless_type: int = 0
    activated: int = 0
    add_bless_value: int = 0
    equip_kind_identified: int = 1
    equip_level_identify: int = 1


@dataclass(frozen=True)
class TitleStats:
    hp_max: int = 0
    mp_max: int = 0
    attack: int = 0
    mattact: int = 0
    defense: int = 0
    mdefense: int = 0
    speed: int = 0
    spirit: int = 0
    resume: int = 0
    hit: int = 0
    dodge: int = 0
    crit: int = 0
    fightback: int = 0


@dataclass
class PersonStatBonus:
    hp_max: int = 0
    mp_max: int = 0
    attack: int = 0
    mattact: int = 0
    defense: int = 0
    mdefense: int = 0
    speed: int = 0
    spirit: int = 0
    resume: int = 0
    hit: int = 0
    dodge: int = 0
    crit: int = 0
    fightback: int = 0
    earth: int = 0
    water: int = 0
    fire: int = 0
    wind: int = 0


ROLE_PROFILE_COLUMNS = (
    "user_id",
    "nick",
    "flag",
    "flag2",
    "vip_level",
    "vip_energy",
    "vip_begin",
    "vip_end",
    "hero_cup_team_id",
    "color",
    "reg_time",
    "race",
    "profession",
    "profession_pharse",
    "honor_id",
    "xiaomee",
    "pk_point",
    "energy",
    "level",
    "experience",
    "stamina",
    "strength",
    "endurance",
    "agility",
    "intelligence",
    "remaining_points",
    "health",
    "mana",
    "earth",
    "water",
    "fire",
    "wind",
    "injured_level",
    "change_body_id",
    "map_id",
    "map_type",
    "pos_x",
    "pos_y",
    "base_action",
    "adv_action",
    "direction",
    "battle_in_front",
    "team_id",
    "team_member_index",
    "is_team_registered",
    "team_status",
    "pk_status",
    "status",
    "auto_hp",
    "auto_mp",
    "max_health",
    "max_mana",
    "attack",
    "defense",
    "magic_defense",
    "speed",
    "spirit",
    "recovery",
    "hit",
    "dodge",
    "critical",
    "counter",
    "poison_resist",
    "stone_resist",
    "sleep_resist",
    "curse_resist",
    "confusion_resist",
    "forget_resist",
    "continue_login_days",
    "follow_pet_id",
)

PET_ATTR_POINT_COLUMNS = (
    "attr_point_physique",
    "attr_point_strength",
    "attr_point_endurance",
    "attr_point_quick",
    "attr_point_intelligence",
)
PET_ATTR_STAT_COLUMNS = (
    "physique",
    "strength",
    "endurance",
    "quick",
    "intelligence",
)

PET_COLUMNS = (
    "pet_id",
    "type_id",
    "race",
    "nick",
    "level",
    "status",
    "flag",
    "experience",
    "physique",
    "strength",
    "endurance",
    "quick",
    "intelligence",
    "attr_point_remain",
    "attr_point_applied",
    "attr_point_physique",
    "attr_point_strength",
    "attr_point_endurance",
    "attr_point_quick",
    "attr_point_intelligence",
    "hp",
    "mp",
    "earth",
    "water",
    "fire",
    "wind",
    "injury_lv",
    "hp_max",
    "mp_max",
    "attack_value",
    "defense_value",
    "speed",
    "spirit",
    "resume",
    "hit_rate",
    "avoid_rate",
    "bisha",
    "fight_back",
    "grow_value",
    "reincarnation_degree",
    "additional_growth",
)


class ServerDatabase:
    def __init__(self, path: str):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.init_schema()
        logging.info("using sqlite db %s", os.path.abspath(path))

    def init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                created INTEGER NOT NULL DEFAULT 0,
                updated_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                user_id INTEGER NOT NULL,
                task_id INTEGER NOT NULL,
                cur_node_id INTEGER NOT NULL,
                finish_count INTEGER NOT NULL,
                first_finish_time INTEGER NOT NULL,
                expend_item_id INTEGER NOT NULL,
                expend_item_count INTEGER NOT NULL,
                opt_time INTEGER NOT NULL,
                buffer BLOB NOT NULL,
                PRIMARY KEY (user_id, task_id)
            );

            CREATE TABLE IF NOT EXISTS task_reward_claims (
                user_id INTEGER NOT NULL,
                task_id INTEGER NOT NULL,
                node_id INTEGER NOT NULL,
                output_id INTEGER NOT NULL,
                claimed_at INTEGER NOT NULL,
                PRIMARY KEY (user_id, task_id, node_id, output_id)
            );

            CREATE TABLE IF NOT EXISTS item_stacks (
                user_id INTEGER NOT NULL,
                good_id INTEGER NOT NULL,
                grid_id INTEGER NOT NULL,
                count INTEGER NOT NULL,
                PRIMARY KEY (user_id, good_id)
            );

            CREATE TABLE IF NOT EXISTS equip_items (
                user_id INTEGER NOT NULL,
                unique_id INTEGER NOT NULL,
                good_id INTEGER NOT NULL,
                grid_id INTEGER NOT NULL,
                level INTEGER NOT NULL,
                equipped INTEGER NOT NULL,
                fashion_equipped INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, unique_id)
            );

            CREATE TABLE IF NOT EXISTS pets (
                user_id INTEGER NOT NULL,
                pet_id INTEGER NOT NULL,
                type_id INTEGER NOT NULL,
                race INTEGER NOT NULL,
                nick TEXT NOT NULL,
                level INTEGER NOT NULL,
                status INTEGER NOT NULL,
                flag INTEGER NOT NULL,
                experience INTEGER NOT NULL,
                physique INTEGER NOT NULL,
                strength INTEGER NOT NULL,
                endurance INTEGER NOT NULL,
                quick INTEGER NOT NULL,
                intelligence INTEGER NOT NULL,
                attr_point_remain INTEGER NOT NULL,
                attr_point_applied INTEGER NOT NULL,
                attr_point_physique INTEGER NOT NULL DEFAULT 0,
                attr_point_strength INTEGER NOT NULL DEFAULT 0,
                attr_point_endurance INTEGER NOT NULL DEFAULT 0,
                attr_point_quick INTEGER NOT NULL DEFAULT 0,
                attr_point_intelligence INTEGER NOT NULL DEFAULT 0,
                hp INTEGER NOT NULL,
                mp INTEGER NOT NULL,
                earth INTEGER NOT NULL,
                water INTEGER NOT NULL,
                fire INTEGER NOT NULL,
                wind INTEGER NOT NULL,
                injury_lv INTEGER NOT NULL,
                hp_max INTEGER NOT NULL,
                mp_max INTEGER NOT NULL,
                attack_value INTEGER NOT NULL,
                defense_value INTEGER NOT NULL,
                speed INTEGER NOT NULL,
                spirit INTEGER NOT NULL,
                resume INTEGER NOT NULL,
                hit_rate INTEGER NOT NULL,
                avoid_rate INTEGER NOT NULL,
                bisha INTEGER NOT NULL,
                fight_back INTEGER NOT NULL,
                grow_value INTEGER NOT NULL,
                reincarnation_degree INTEGER NOT NULL,
                additional_growth INTEGER NOT NULL,
                PRIMARY KEY (user_id, pet_id)
            );

            CREATE TABLE IF NOT EXISTS pet_skills (
                user_id INTEGER NOT NULL,
                pet_id INTEGER NOT NULL,
                skill_id INTEGER NOT NULL,
                level INTEGER NOT NULL,
                experience INTEGER NOT NULL,
                PRIMARY KEY (user_id, pet_id, skill_id)
            );

            CREATE TABLE IF NOT EXISTS pet_battle_skill_states (
                user_id INTEGER NOT NULL,
                pet_id INTEGER NOT NULL,
                skill_id INTEGER NOT NULL,
                skill_level INTEGER NOT NULL,
                updated_at INTEGER NOT NULL,
                PRIMARY KEY (user_id, pet_id)
            );

            CREATE TABLE IF NOT EXISTS role_skills (
                user_id INTEGER NOT NULL,
                skill_id INTEGER NOT NULL,
                level INTEGER NOT NULL,
                experience INTEGER NOT NULL,
                PRIMARY KEY (user_id, skill_id)
            );

            CREATE TABLE IF NOT EXISTS role_skill_states (
                user_id INTEGER PRIMARY KEY,
                skill_tree_exp INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS role_battle_skill_states (
                user_id INTEGER PRIMARY KEY,
                skill_id INTEGER NOT NULL,
                skill_level INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS role_profiles (
                user_id INTEGER PRIMARY KEY,
                nick TEXT NOT NULL,
                flag INTEGER NOT NULL,
                flag2 INTEGER NOT NULL,
                vip_level INTEGER NOT NULL,
                vip_energy INTEGER NOT NULL,
                vip_begin INTEGER NOT NULL,
                vip_end INTEGER NOT NULL,
                hero_cup_team_id INTEGER NOT NULL,
                color INTEGER NOT NULL,
                reg_time INTEGER NOT NULL,
                race INTEGER NOT NULL,
                profession INTEGER NOT NULL,
                profession_pharse INTEGER NOT NULL,
                honor_id INTEGER NOT NULL,
                xiaomee INTEGER NOT NULL,
                pk_point INTEGER NOT NULL,
                energy INTEGER NOT NULL,
                level INTEGER NOT NULL,
                experience INTEGER NOT NULL,
                stamina INTEGER NOT NULL,
                strength INTEGER NOT NULL,
                endurance INTEGER NOT NULL,
                agility INTEGER NOT NULL,
                intelligence INTEGER NOT NULL,
                remaining_points INTEGER NOT NULL,
                health INTEGER NOT NULL,
                mana INTEGER NOT NULL,
                earth INTEGER NOT NULL,
                water INTEGER NOT NULL,
                fire INTEGER NOT NULL,
                wind INTEGER NOT NULL,
                injured_level INTEGER NOT NULL,
                change_body_id INTEGER NOT NULL,
                map_id INTEGER NOT NULL,
                map_type INTEGER NOT NULL,
                pos_x INTEGER NOT NULL,
                pos_y INTEGER NOT NULL,
                base_action INTEGER NOT NULL,
                adv_action INTEGER NOT NULL,
                direction INTEGER NOT NULL,
                battle_in_front INTEGER NOT NULL,
                team_id INTEGER NOT NULL,
                team_member_index INTEGER NOT NULL,
                is_team_registered INTEGER NOT NULL,
                team_status INTEGER NOT NULL,
                pk_status INTEGER NOT NULL,
                status INTEGER NOT NULL,
                auto_hp INTEGER NOT NULL,
                auto_mp INTEGER NOT NULL,
                max_health INTEGER NOT NULL,
                max_mana INTEGER NOT NULL,
                attack INTEGER NOT NULL,
                defense INTEGER NOT NULL,
                magic_defense INTEGER NOT NULL,
                speed INTEGER NOT NULL,
                spirit INTEGER NOT NULL,
                recovery INTEGER NOT NULL,
                hit INTEGER NOT NULL,
                dodge INTEGER NOT NULL,
                critical INTEGER NOT NULL,
                counter INTEGER NOT NULL,
                poison_resist INTEGER NOT NULL,
                stone_resist INTEGER NOT NULL,
                sleep_resist INTEGER NOT NULL,
                curse_resist INTEGER NOT NULL,
                confusion_resist INTEGER NOT NULL,
                forget_resist INTEGER NOT NULL,
                continue_login_days INTEGER NOT NULL,
                follow_pet_id INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS user_titles (
                user_id INTEGER NOT NULL,
                honor_id INTEGER NOT NULL,
                created_at INTEGER NOT NULL,
                PRIMARY KEY (user_id, honor_id)
            );

            CREATE TABLE IF NOT EXISTS title_state (
                user_id INTEGER PRIMARY KEY,
                current_honor_id INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS house_states (
                user_id INTEGER PRIMARY KEY,
                tree_exp INTEGER NOT NULL,
                experience INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            """
        )
        self.conn.commit()
        self.migrate_equip_item_columns()
        self.migrate_role_profile_columns()
        self.migrate_pet_columns()

    def migrate_equip_item_columns(self) -> None:
        rows = self.conn.execute("PRAGMA table_info(equip_items)").fetchall()
        existing_columns = {str(row[1]) for row in rows}
        if "fashion_equipped" not in existing_columns:
            self.conn.execute(
                "ALTER TABLE equip_items ADD COLUMN fashion_equipped INTEGER NOT NULL DEFAULT 0"
            )
            self.conn.commit()

    def migrate_role_profile_columns(self) -> None:
        rename_columns = {
            "physique": "stamina",
            "quick": "agility",
            "intelligen": "intelligence",
            "attr_add": "remaining_points",
            "hp": "health",
            "mp": "mana",
            "hp_max": "max_health",
            "mp_max": "max_mana",
            "attack_power": "attack",
            "defense_power": "defense",
            "magic_defense_power": "magic_defense",
            "restore": "recovery",
            "hit_rate": "hit",
            "avoid_rate": "dodge",
            "bisha": "critical",
            "attack_back": "counter",
            "anti_poison": "poison_resist",
            "anti_stone": "stone_resist",
            "anti_sleep": "sleep_resist",
            "anti_curse": "curse_resist",
            "anti_confusion": "confusion_resist",
            "anti_forget": "forget_resist",
        }
        rows = self.conn.execute("PRAGMA table_info(role_profiles)").fetchall()
        existing_columns = {str(row[1]) for row in rows}
        for old_name, new_name in rename_columns.items():
            if old_name in existing_columns and new_name not in existing_columns:
                self.conn.execute(
                    "ALTER TABLE role_profiles RENAME COLUMN {old_name} TO {new_name}".format(
                        old_name=old_name,
                        new_name=new_name,
                    )
                )
                existing_columns.remove(old_name)
                existing_columns.add(new_name)
        if "follow_pet_id" not in existing_columns:
            self.conn.execute(
                "ALTER TABLE role_profiles ADD COLUMN follow_pet_id INTEGER NOT NULL DEFAULT 0"
            )
        self.conn.commit()

    def migrate_pet_columns(self) -> None:
        rename_columns = {
            "stamina": "physique",
            "agility": "quick",
            "remaining_points": "attr_point_remain",
            "applied_points": "attr_point_applied",
            "health": "hp",
            "mana": "mp",
            "injured_level": "injury_lv",
            "max_health": "hp_max",
            "max_mana": "mp_max",
            "attack": "attack_value",
            "defense": "defense_value",
            "recovery": "resume",
            "hit": "hit_rate",
            "dodge": "avoid_rate",
            "critical": "bisha",
            "counter": "fight_back",
        }
        rows = self.conn.execute("PRAGMA table_info(pets)").fetchall()
        existing_columns = {str(row[1]) for row in rows}
        if "reincarnation_enabled" in existing_columns:
            self.conn.execute("ALTER TABLE pets DROP COLUMN reincarnation_enabled")
            existing_columns.remove("reincarnation_enabled")
        for old_name, new_name in rename_columns.items():
            if old_name in existing_columns and new_name not in existing_columns:
                self.conn.execute(
                    "ALTER TABLE pets RENAME COLUMN {old_name} TO {new_name}".format(
                        old_name=old_name,
                        new_name=new_name,
                    )
                )
                existing_columns.remove(old_name)
                existing_columns.add(new_name)
        for column in PET_ATTR_POINT_COLUMNS:
            if column not in existing_columns:
                self.conn.execute(
                    "ALTER TABLE pets ADD COLUMN {column} INTEGER NOT NULL DEFAULT 0".format(
                        column=column
                    )
                )
                existing_columns.add(column)
        self.conn.commit()

    def load_role_profile(self, user_id: int) -> Optional[RoleProfile]:
        rows = ", ".join(ROLE_PROFILE_COLUMNS)
        row = self.conn.execute(
            "SELECT " + rows + " FROM role_profiles WHERE user_id=?",
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        data = {}
        for index, column in enumerate(ROLE_PROFILE_COLUMNS):
            value = row[index]
            if column != "nick":
                value = int(value)
            data[column] = value
        return RoleProfile(**data)

    def save_role_profile(self, profile: RoleProfile) -> None:
        columns = ROLE_PROFILE_COLUMNS
        placeholders = ", ".join("?" for _column in columns)
        update_columns = [column for column in columns if column != "user_id"]
        update_clause = ", ".join(
            column + "=excluded." + column for column in update_columns
        )
        values = [getattr(profile, column) for column in columns]
        self.conn.execute(
            """
            INSERT INTO role_profiles ({columns})
            VALUES ({placeholders})
            ON CONFLICT(user_id) DO UPDATE SET {update_clause}
            """.format(
                columns=", ".join(columns),
                placeholders=placeholders,
                update_clause=update_clause,
            ),
            values,
        )
        self.conn.commit()

    def load_role_skills(self, user_id: int) -> Dict[int, RoleSkill]:
        rows = self.conn.execute(
            """
            SELECT skill_id, level, experience
            FROM role_skills
            WHERE user_id=?
            ORDER BY skill_id
            """,
            (user_id,),
        ).fetchall()
        return {
            int(skill_id): RoleSkill(
                skill_id=int(skill_id),
                level=max(1, min(int(level), 255)),
                experience=max(0, int(experience)),
            )
            for skill_id, level, experience in rows
        }

    def save_role_skill(self, user_id: int, skill: RoleSkill) -> None:
        self.conn.execute(
            """
            INSERT INTO role_skills (user_id, skill_id, level, experience)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, skill_id) DO UPDATE SET
                level=excluded.level,
                experience=excluded.experience
            """,
            (
                user_id,
                skill.skill_id,
                max(1, min(int(skill.level), 255)),
                max(0, int(skill.experience)),
            ),
        )
        self.conn.commit()

    def save_role_skills(self, user_id: int, skills: Dict[int, RoleSkill]) -> None:
        self.conn.execute("DELETE FROM role_skills WHERE user_id=?", (user_id,))
        for skill in skills.values():
            self.conn.execute(
                """
                INSERT INTO role_skills (user_id, skill_id, level, experience)
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    skill.skill_id,
                    max(1, min(int(skill.level), 255)),
                    max(0, int(skill.experience)),
                ),
            )
        self.conn.commit()

    def delete_role_skill(self, user_id: int, skill_id: int) -> None:
        self.conn.execute(
            "DELETE FROM role_skills WHERE user_id=? AND skill_id=?",
            (user_id, skill_id),
        )
        self.conn.commit()

    def load_role_skill_state(self, user_id: int) -> RoleSkillState:
        row = self.conn.execute(
            """
            SELECT skill_tree_exp
            FROM role_skill_states
            WHERE user_id=?
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return RoleSkillState(user_id=user_id)
        return RoleSkillState(user_id=user_id, skill_tree_exp=max(0, int(row[0])))

    def save_role_skill_state(self, state: RoleSkillState) -> None:
        self.conn.execute(
            """
            INSERT INTO role_skill_states (user_id, skill_tree_exp, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                skill_tree_exp=excluded.skill_tree_exp,
                updated_at=excluded.updated_at
            """,
            (
                state.user_id,
                max(0, int(state.skill_tree_exp)),
                int(time.time()),
            ),
        )
        self.conn.commit()

    def load_role_battle_skill_state(
        self,
        user_id: int,
    ) -> Optional[Tuple[int, int]]:
        row = self.conn.execute(
            """
            SELECT skill_id, skill_level
            FROM role_battle_skill_states
            WHERE user_id=?
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        skill_id = int(row[0])
        skill_level = int(row[1])
        if skill_id <= 0 or skill_level <= 0:
            return None
        return skill_id, skill_level

    def save_role_battle_skill_state(
        self,
        user_id: int,
        skill_id: int,
        skill_level: int,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO role_battle_skill_states (
                user_id, skill_id, skill_level, updated_at
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                skill_id=excluded.skill_id,
                skill_level=excluded.skill_level,
                updated_at=excluded.updated_at
            """,
            (
                user_id,
                skill_id,
                max(1, skill_level),
                int(time.time()),
            ),
        )
        self.conn.commit()

    def load_created_users(self) -> Dict[int, bool]:
        rows = self.conn.execute("SELECT user_id, created FROM users").fetchall()
        return {int(user_id): bool(created) for user_id, created in rows}

    def save_user_created(self, user_id: int, created: bool) -> None:
        self.conn.execute(
            """
            INSERT INTO users (user_id, created, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                created=excluded.created,
                updated_at=excluded.updated_at
            """,
            (user_id, 1 if created else 0, int(time.time())),
        )
        self.conn.commit()

    def load_tasks(self, user_id: int) -> Dict[int, TaskState]:
        rows = self.conn.execute(
            """
            SELECT task_id, cur_node_id, finish_count, first_finish_time,
                   expend_item_id, expend_item_count, opt_time, buffer
            FROM tasks
            WHERE user_id=?
            ORDER BY task_id
            """,
            (user_id,),
        ).fetchall()
        return {
            int(row[0]): TaskState(
                task_id=int(row[0]),
                cur_node_id=int(row[1]),
                finish_count=int(row[2]),
                first_finish_time=int(row[3]),
                expend_item_id=int(row[4]),
                expend_item_count=int(row[5]),
                opt_time=int(row[6]),
                buffer=normalize_task_buffer(bytes(row[7])),
            )
            for row in rows
        }

    def save_task(self, user_id: int, state: TaskState) -> None:
        self.conn.execute(
            """
            INSERT INTO tasks (
                user_id, task_id, cur_node_id, finish_count, first_finish_time,
                expend_item_id, expend_item_count, opt_time, buffer
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, task_id) DO UPDATE SET
                cur_node_id=excluded.cur_node_id,
                finish_count=excluded.finish_count,
                first_finish_time=excluded.first_finish_time,
                expend_item_id=excluded.expend_item_id,
                expend_item_count=excluded.expend_item_count,
                opt_time=excluded.opt_time,
                buffer=excluded.buffer
            """,
            (
                user_id,
                state.task_id,
                state.cur_node_id,
                state.finish_count,
                state.first_finish_time,
                state.expend_item_id,
                state.expend_item_count,
                state.opt_time,
                normalize_task_buffer(state.buffer),
            ),
        )
        self.conn.commit()

    def mark_task_reward_claimed(
        self,
        user_id: int,
        task_id: int,
        node_id: int,
        output_id: int,
    ) -> bool:
        cursor = self.conn.execute(
            """
            INSERT OR IGNORE INTO task_reward_claims (
                user_id, task_id, node_id, output_id, claimed_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, task_id, node_id, output_id, int(time.time())),
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def load_item_stacks(self, user_id: int) -> Dict[int, ItemStack]:
        rows = self.conn.execute(
            """
            SELECT good_id, grid_id, count
            FROM item_stacks
            WHERE user_id=?
            ORDER BY grid_id
            """,
            (user_id,),
        ).fetchall()
        return {
            int(good_id): ItemStack(
                good_id=int(good_id),
                grid_id=int(grid_id),
                count=int(count),
            )
            for good_id, grid_id, count in rows
        }

    def save_item_stack(self, user_id: int, stack: ItemStack) -> None:
        self.conn.execute(
            """
            INSERT INTO item_stacks (user_id, good_id, grid_id, count)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, good_id) DO UPDATE SET
                grid_id=excluded.grid_id,
                count=excluded.count
            """,
            (user_id, stack.good_id, stack.grid_id, stack.count),
        )
        self.conn.commit()

    def load_equips(self, user_id: int) -> Dict[int, EquipItem]:
        rows = self.conn.execute(
            """
            SELECT unique_id, good_id, grid_id, level, equipped, fashion_equipped
            FROM equip_items
            WHERE user_id=?
            ORDER BY grid_id
            """,
            (user_id,),
        ).fetchall()
        return {
            int(unique_id): EquipItem(
                unique_id=int(unique_id),
                good_id=int(good_id),
                grid_id=int(grid_id),
                level=int(level),
                equipped=bool(equipped),
                fashion_equipped=bool(fashion_equipped),
            )
            for unique_id, good_id, grid_id, level, equipped, fashion_equipped in rows
        }

    def save_equip(self, user_id: int, equip: EquipItem) -> None:
        self.conn.execute(
            """
            INSERT INTO equip_items (
                user_id, unique_id, good_id, grid_id, level, equipped, fashion_equipped
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, unique_id) DO UPDATE SET
                good_id=excluded.good_id,
                grid_id=excluded.grid_id,
                level=excluded.level,
                equipped=excluded.equipped,
                fashion_equipped=excluded.fashion_equipped
            """,
            (
                user_id,
                equip.unique_id,
                equip.good_id,
                equip.grid_id,
                equip.level,
                1 if equip.equipped else 0,
                1 if equip.fashion_equipped else 0,
            ),
        )
        self.conn.commit()

    def load_pets(self, user_id: int) -> Dict[int, PetInfo]:
        rows = ", ".join(PET_COLUMNS)
        pet_rows = self.conn.execute(
            "SELECT " + rows + " FROM pets WHERE user_id=? ORDER BY pet_id",
            (user_id,),
        ).fetchall()
        skill_rows = self.conn.execute(
            """
            SELECT pet_id, skill_id, level, experience
            FROM pet_skills
            WHERE user_id=?
            ORDER BY pet_id, skill_id
            """,
            (user_id,),
        ).fetchall()
        skills_by_pet: Dict[int, Tuple[PetSkill, ...]] = {}
        skill_lists: Dict[int, List[PetSkill]] = {}
        for pet_id, skill_id, level, experience in skill_rows:
            pet_skills = skill_lists.setdefault(int(pet_id), [])
            pet_skills.append(
                PetSkill(
                    skill_id=int(skill_id),
                    level=int(level),
                    experience=int(experience),
                )
            )
        for pet_id, skills in skill_lists.items():
            skills_by_pet[pet_id] = tuple(skills)

        pets: Dict[int, PetInfo] = {}
        for row in pet_rows:
            data = {}
            for index, column in enumerate(PET_COLUMNS):
                value = row[index]
                if column == "nick":
                    data[column] = value
                else:
                    data[column] = int(value)
            pet_id = int(data["pet_id"])
            data["skills"] = skills_by_pet.get(pet_id, ())
            pets[pet_id] = PetInfo(**data)
        return pets

    def save_pet(self, user_id: int, pet: PetInfo) -> None:
        columns = ("user_id",) + PET_COLUMNS
        placeholders = ", ".join("?" for _column in columns)
        update_clause = ", ".join(
            column + "=excluded." + column for column in PET_COLUMNS if column != "pet_id"
        )
        values = [user_id]
        for column in PET_COLUMNS:
            values.append(getattr(pet, column))
        self.conn.execute(
            """
            INSERT INTO pets ({columns})
            VALUES ({placeholders})
            ON CONFLICT(user_id, pet_id) DO UPDATE SET {update_clause}
            """.format(
                columns=", ".join(columns),
                placeholders=placeholders,
                update_clause=update_clause,
            ),
            values,
        )
        self.conn.execute(
            "DELETE FROM pet_skills WHERE user_id=? AND pet_id=?",
            (user_id, pet.pet_id),
        )
        for skill in pet.skills:
            self.conn.execute(
                """
                INSERT INTO pet_skills (user_id, pet_id, skill_id, level, experience)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    pet.pet_id,
                    skill.skill_id,
                    skill.level,
                    skill.experience,
                ),
            )
        self.conn.commit()

    def load_pet_battle_skill_states(
        self,
        user_id: int,
    ) -> Dict[int, Tuple[int, int]]:
        rows = self.conn.execute(
            """
            SELECT pet_id, skill_id, skill_level
            FROM pet_battle_skill_states
            WHERE user_id=?
            ORDER BY pet_id
            """,
            (user_id,),
        ).fetchall()
        return {
            int(pet_id): (int(skill_id), max(1, int(skill_level)))
            for pet_id, skill_id, skill_level in rows
            if int(pet_id) > 0 and int(skill_id) > 0 and int(skill_level) > 0
        }

    def save_pet_battle_skill_state(
        self,
        user_id: int,
        pet_id: int,
        skill_id: int,
        skill_level: int,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO pet_battle_skill_states (
                user_id, pet_id, skill_id, skill_level, updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, pet_id) DO UPDATE SET
                skill_id=excluded.skill_id,
                skill_level=excluded.skill_level,
                updated_at=excluded.updated_at
            """,
            (
                user_id,
                pet_id,
                skill_id,
                max(1, skill_level),
                int(time.time()),
            ),
        )
        self.conn.commit()

    def load_user_titles(self, user_id: int) -> Set[int]:
        rows = self.conn.execute(
            """
            SELECT honor_id
            FROM user_titles
            WHERE user_id=?
            ORDER BY honor_id
            """,
            (user_id,),
        ).fetchall()
        return {int(honor_id) for (honor_id,) in rows}

    def save_user_title(self, user_id: int, honor_id: int) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO user_titles (user_id, honor_id, created_at)
            VALUES (?, ?, ?)
            """,
            (user_id, honor_id, int(time.time())),
        )
        self.conn.commit()

    def delete_user_titles(self, user_id: int, honor_ids: Tuple[int, ...]) -> None:
        if not honor_ids:
            return
        placeholders = ",".join("?" for _ in honor_ids)
        self.conn.execute(
            f"""
            DELETE FROM user_titles
            WHERE user_id = ? AND honor_id IN ({placeholders})
            """,
            (user_id,) + honor_ids,
        )
        self.conn.commit()

    def load_current_title(self, user_id: int) -> int:
        row = self.conn.execute(
            """
            SELECT current_honor_id
            FROM title_state
            WHERE user_id=?
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return 0
        return int(row[0])

    def save_current_title(self, user_id: int, honor_id: int) -> None:
        self.conn.execute(
            """
            INSERT INTO title_state (user_id, current_honor_id, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                current_honor_id=excluded.current_honor_id,
                updated_at=excluded.updated_at
            """,
            (user_id, honor_id, int(time.time())),
        )
        self.conn.commit()

    def load_house_state(self, user_id: int) -> HouseState:
        row = self.conn.execute(
            """
            SELECT tree_exp, experience
            FROM house_states
            WHERE user_id=?
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return HouseState(user_id=user_id)
        return HouseState(
            user_id=user_id,
            tree_exp=max(0, int(row[0])),
            experience=max(0, int(row[1])),
        )

    def save_house_state(self, state: HouseState) -> None:
        self.conn.execute(
            """
            INSERT INTO house_states (user_id, tree_exp, experience, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                tree_exp=excluded.tree_exp,
                experience=excluded.experience,
                updated_at=excluded.updated_at
            """,
            (
                state.user_id,
                max(0, int(state.tree_exp)),
                max(0, int(state.experience)),
                int(time.time()),
            ),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()


class HeroLoginServer:
    def __init__(
        self,
        host: str,
        port: int,
        game_ip: str,
        game_port: int,
        db_path: str = default_db_path(),
    ):
        self.host = host
        self.port = port
        self.db = ServerDatabase(db_path)
        self.servers = [
            GameServer(online_id=1, ip=game_ip, port=game_port, user_count=1),
        ]
        self.sessions: Dict[int, bytes] = {}
        self.created_users: Dict[int, bool] = self.db.load_created_users()
        self.task_states: Dict[int, Dict[int, TaskState]] = {}
        self.task_end_nodes = load_task_end_nodes()
        self.task_rewards = load_task_rewards()
        self.task_parent_nodes = load_task_parent_nodes()
        self.task_battle_conditions_by_battle_id = load_task_battle_conditions()
        self.role_profiles: Dict[int, RoleProfile] = {}
        self.role_skills: Dict[int, Dict[int, RoleSkill]] = {}
        self.role_skill_states: Dict[int, RoleSkillState] = {}
        self.item_stacks: Dict[int, Dict[int, ItemStack]] = {}
        self.equip_items: Dict[int, Dict[int, EquipItem]] = {}
        self.pet_infos: Dict[int, Dict[int, PetInfo]] = {}
        self.user_titles: Dict[int, Set[int]] = {}
        self.current_titles: Dict[int, int] = {}
        self.house_states: Dict[int, HouseState] = {}
        self.battle_states: Dict[int, BattleState] = {}
        self.last_released_battle_skills: Dict[int, Dict[int, Tuple[int, int]]] = {}
        self.walk_step_counts: Dict[int, int] = {}
        self.online_users: Set[int] = set()
        self.user_writers: Dict[int, asyncio.StreamWriter] = {}

    async def serve_forever(self) -> None:
        server = await asyncio.start_server(self.handle_client, self.host, self.port)
        sockets = ", ".join(str(sock.getsockname()) for sock in server.sockets or [])
        logging.info("listening on %s", sockets)
        async with server:
            await server.serve_forever()

    async def handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        peer = writer.get_extra_info("peername")
        seen_user_ids: Set[int] = set()
        logging.info("connect %s", peer)
        try:
            while True:
                packet = await self.read_packet_or_policy(reader, writer)
                if packet is None:
                    break
                if packet.user_id:
                    seen_user_ids.add(packet.user_id)
                    self.online_users.add(packet.user_id)
                    self.user_writers[packet.user_id] = writer

                logging.info(
                    "cmd %s user %s len %s", packet.cmd, packet.user_id, len(packet.body)
                )
                previous_map = self.get_profile_map(packet.user_id) if packet.cmd == CMD_ENTER_MAP else None
                response = self.dispatch(packet)
                writer.write(response)
                await writer.drain()
                if packet.cmd == CMD_BATTLE_ROUND_ACTION:
                    await self.schedule_delayed_battle_round_sync(packet, writer)
                await self.broadcast_after_dispatch(packet, response, previous_map)

        except asyncio.IncompleteReadError:
            pass
        except ConnectionResetError:
            pass
        except Exception:
            logging.exception("client handler failed for %s", peer)
        finally:
            for user_id in seen_user_ids:
                if self.user_writers.get(user_id) is writer:
                    self.user_writers.pop(user_id, None)
                    self.online_users.discard(user_id)
                    await self.broadcast_leave_map(user_id)
            writer.close()
            try:
                await writer.wait_closed()
            except ConnectionResetError:
                pass
            logging.info("close %s", peer)

    async def schedule_delayed_battle_round_sync(
        self,
        packet: Packet,
        writer: asyncio.StreamWriter,
    ) -> None:
        battle_state = self.battle_states.get(packet.user_id)
        if battle_state is None or not battle_state.awaiting_round_sync:
            return
        battle_state.awaiting_round_sync = False
        timestamp = battle_state.timestamp
        delay_seconds = battle_state.pending_round_sync_delay_seconds
        asyncio.create_task(
            self.send_delayed_battle_round_sync(
                packet.user_id,
                writer,
                timestamp,
                delay_seconds,
            )
        )

    async def send_delayed_battle_round_sync(
        self,
        user_id: int,
        writer: asyncio.StreamWriter,
        timestamp: int,
        delay_seconds: float,
    ) -> None:
        await asyncio.sleep(delay_seconds)
        battle_state = self.battle_states.get(user_id)
        if (
            battle_state is None
            or battle_state.completed
            or battle_state.timestamp != timestamp
            or writer.is_closing()
            or self.user_writers.get(user_id) is not writer
        ):
            return
        writer.write(
            pack_packet(
                CMD_BATTLE_ROUND_SYNC_INFO_RETURN,
                user_id,
                body=self.pack_battle_round_sync_info(battle_state),
            )
        )
        await writer.drain()

    async def read_packet_or_policy(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> Optional[Packet]:
        first = await reader.readexactly(4)

        if first.startswith(b"<pol"):
            # Flash Socket policy request: "<policy-file-request/>\x00".
            await reader.read(256)
            writer.write(POLICY_RESPONSE)
            await writer.drain()
            return None

        packet_len = struct.unpack(">I", first)[0]
        if packet_len < HEADER_LEN or packet_len > MAX_PACKET_LEN:
            raise ValueError(f"invalid packet length: {packet_len}")

        header_rest = await reader.readexactly(HEADER_LEN - 4)
        cmd, user_id, seq, error = struct.unpack(">HIiI", header_rest)
        body_len = packet_len - HEADER_LEN
        body = await reader.readexactly(body_len) if body_len else b""
        return Packet(cmd=cmd, user_id=user_id, seq=seq, error=error, body=body)

    async def broadcast_after_dispatch(
        self,
        packet: Packet,
        response: bytes,
        previous_map: Optional[Tuple[int, int]] = None,
    ) -> None:
        if packet.cmd == CMD_ENTER_MAP:
            profile = self.get_role_profile(packet.user_id)
            current_map = (profile.map_id, profile.map_type)
            if previous_map is not None and previous_map != current_map:
                leave_body = struct.pack(
                    ">III",
                    packet.user_id,
                    previous_map[0],
                    previous_map[1],
                )
                old_targets = self.get_user_ids_in_map(
                    previous_map[0],
                    previous_map[1],
                    exclude_user_id=packet.user_id,
                )
                await self.broadcast_to_user_ids(
                    packet.user_id,
                    CMD_LEAVE_MAP,
                    leave_body,
                    old_targets,
                )
            await self.broadcast_to_same_map(
                packet.user_id,
                packet.cmd,
                response[HEADER_LEN:],
            )
            return
        if packet.cmd not in (CMD_WALK, CMD_CHANGE_CLOTH, CMD_PET_FOLLOW):
            return
        await self.broadcast_to_same_map(
            packet.user_id,
            packet.cmd,
            response[HEADER_LEN:],
        )

    async def broadcast_leave_map(self, user_id: int) -> None:
        profile = self.get_role_profile(user_id)
        body = struct.pack(">III", user_id, profile.map_id, profile.map_type)
        await self.broadcast_to_same_map(user_id, CMD_LEAVE_MAP, body)

    async def broadcast_to_same_map(self, user_id: int, cmd: int, body: bytes) -> None:
        if not user_id:
            return
        target_user_ids = self.get_same_map_user_ids(user_id)
        await self.broadcast_to_user_ids(user_id, cmd, body, target_user_ids)

    async def broadcast_to_user_ids(
        self,
        source_user_id: int,
        cmd: int,
        body: bytes,
        target_user_ids: Tuple[int, ...],
    ) -> None:
        if target_user_ids:
            logging.info(
                "broadcast cmd=%s source=%s targets=%s",
                cmd,
                source_user_id,
                list(target_user_ids),
            )
        for target_user_id in target_user_ids:
            writer = self.user_writers.get(target_user_id)
            if writer is None or writer.is_closing():
                continue
            packet = pack_packet(cmd, target_user_id, body=body)
            writer.write(packet)
            try:
                await writer.drain()
            except ConnectionResetError:
                self.user_writers.pop(target_user_id, None)
                self.online_users.discard(target_user_id)

    def get_profile_map(self, user_id: int) -> Tuple[int, int]:
        profile = self.get_role_profile(user_id)
        return profile.map_id, profile.map_type

    def get_same_map_user_ids(self, user_id: int) -> Tuple[int, ...]:
        profile = self.get_role_profile(user_id)
        return self.get_user_ids_in_map(
            profile.map_id,
            profile.map_type,
            exclude_user_id=user_id,
        )

    def get_user_ids_in_map(
        self, map_id: int, map_type: int, exclude_user_id: int = 0
    ) -> Tuple[int, ...]:
        result = []
        for other_user_id in sorted(self.online_users):
            if other_user_id == exclude_user_id:
                continue
            other_profile = self.get_role_profile(other_user_id)
            if (
                other_profile.map_id == map_id
                and other_profile.map_type == map_type
            ):
                result.append(other_user_id)
        return tuple(result)

    def dispatch(self, packet: Packet) -> bytes:
        if packet.cmd == CMD_GET_AUTH_PIC:
            return self.handle_get_auth_pic(packet)
        if packet.cmd == CMD_MAIN_LOGIN_IN:
            return self.handle_login(packet)
        if packet.cmd == CMD_COMMEND_ONLINE:
            return self.handle_recommend_servers(packet)
        if packet.cmd == CMD_RANGE_ONLINE:
            return self.handle_range_servers(packet)
        if packet.cmd == CMD_CREATE_ROLE:
            return self.handle_create_role(packet)
        if packet.cmd == CMD_LOGIN_IN:
            return self.handle_game_login(packet)
        if packet.cmd == CMD_LIST_MAP_PLAYER:
            return self.handle_list_map_player(packet)
        if packet.cmd == CMD_ENTER_MAP:
            profile = self.get_role_profile(packet.user_id)
            map_id = read_uint(packet.body, 0, profile.map_id)
            map_type = read_uint(packet.body, 4, profile.map_type)
            pos_x = read_uint(packet.body, 8, profile.pos_x)
            pos_y = read_uint(packet.body, 12, profile.pos_y)
            if map_id == 0:
                map_id = profile.map_id
            if not is_valid_map_id(map_id):
                fallback_map_id, pos_x, pos_y = self.get_spawn_point(packet.user_id)
                logging.warning(
                    "invalid enter map user=%s map=%s body=%s fallback=%s pos=%s,%s",
                    packet.user_id,
                    map_id,
                    packet.body.hex(),
                    fallback_map_id,
                    pos_x,
                    pos_y,
                )
                map_id = fallback_map_id
                map_type = 0
            if not is_valid_map_position(pos_x, pos_y):
                pos_x, pos_y = get_map_default_position(map_id)
                logging.warning(
                    "invalid enter map position user=%s map=%s body=%s fallback=%s,%s",
                    packet.user_id,
                    map_id,
                    packet.body.hex(),
                    pos_x,
                    pos_y,
                )
            profile = self.sync_profile_position(
                packet.user_id,
                map_id,
                pos_x,
                pos_y,
                map_type=map_type,
            )
            if self.ensure_role_normal_status_free(packet.user_id):
                profile = self.get_role_profile(packet.user_id)
            return pack_packet(
                packet.cmd,
                packet.user_id,
                body=pack_simple_person_info(
                    profile,
                    self.get_dressed_equips(packet.user_id),
                    self.get_follow_pet(packet.user_id),
                ),
            )
        if packet.cmd == CMD_GET_MORE_USERINFO:
            return self.handle_get_more_userinfo(packet)
        if packet.cmd == CMD_WALK:
            return self.handle_walk(packet)
        if packet.cmd == CMD_SET_ROLE_FLAG:
            return self.handle_set_role_flag(packet)
        if packet.cmd == CMD_INIT_USER_INFO:
            return self.handle_init_user_info(packet)
        if packet.cmd == CMD_CHECK_STRING:
            return self.handle_check_string(packet)
        if packet.cmd == CMD_CAREER_RESELECTED:
            return self.handle_career_reselected(packet)
        if packet.cmd == CMD_CHANGE_NICK_NAME:
            return self.handle_change_nick_name(packet)
        if packet.cmd == CMD_AUTO_ALLOCATE_ATTRPOINTS:
            return self.handle_auto_allocate_attrpoints(packet)
        if packet.cmd == CMD_ALLOCATE_ATTRPOINTS:
            return self.handle_allocate_attrpoints(packet)
        if packet.cmd == CMD_PERSON_STATUS_CHANGE_NOTICE:
            return self.handle_person_status_change(packet)
        if packet.cmd == CMD_SET_NOT_ADD_POINT:
            return self.handle_set_not_add_point(packet)
        if packet.cmd == CMD_RESET_WALK_INFO:
            return self.handle_reset_walk_info(packet)
        if packet.cmd == CMD_EXP_TREE_STATUS:
            return self.handle_exp_tree_status(packet)
        if packet.cmd == CMD_BAG_RESET_ATTR_POINT:
            return self.handle_reset_attr_point(packet)
        if packet.cmd == CMD_HERO_GETMAPCUT_SERVER:
            return self.handle_cut_map_server(packet)
        if packet.cmd == CMD_SEEPLAYER_SERVER_ID:
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 1))
        if packet.cmd == CMD_VIP_GET_SESSION:
            return self.handle_vip_get_session(packet)
        if packet.cmd == CMD_GET_MALL_MONEY:
            return self.handle_get_mall_money(packet)
        if packet.cmd == CMD_GET_MALL_ITEMSINFO:
            return self.handle_get_mall_itemsinfo(packet)
        if packet.cmd == CMD_GET_MALL_ITEMINFO:
            return self.handle_get_mall_iteminfo(packet)
        if packet.cmd == CMD_BUY_MALL_ITEM:
            return self.handle_buy_mall_item(packet)
        if packet.cmd == CMD_CHANGE_CLOTH:
            return self.handle_change_cloth(packet)
        if packet.cmd == CMD_BAG_GETEDRESSEDCLOTH:
            return self.handle_get_dressed_cloth(packet)
        if packet.cmd == CMD_BAG_GETEQUIP:
            return self.handle_get_equip(packet)
        if packet.cmd == CMD_BAG_GET_ITEMLIST:
            return self.handle_get_item_list(packet)
        if packet.cmd == CMD_PET_CHANGE_FLAG:
            return self.handle_pet_change_flag(packet)
        if packet.cmd == CMD_PET_LIST_CHANGE_FLAG:
            return self.handle_pet_list_change_flag(packet)
        if packet.cmd == CMD_PET_CHANGE_NICK:
            return self.handle_pet_change_nick(packet)
        if packet.cmd == CMD_PET_GETINFO:
            return self.handle_pet_getinfo(packet)
        if packet.cmd == CMD_PET_GETLIST:
            return self.handle_pet_getlist(packet)
        if packet.cmd == CMD_PET_FOLLOW:
            return self.handle_pet_follow(packet)
        if packet.cmd == CMD_GET_HOUSE_PET_COUNT:
            return self.handle_get_house_pet_count(packet)
        if packet.cmd == CMD_PET_RESET_ATTR_POINT:
            return self.handle_pet_reset_attr_point(packet)
        if packet.cmd == CMD_PERSON_PET_RESET_ATTRIBUTE:
            return self.handle_person_pet_reset_attribute(packet)
        if packet.cmd == CMD_SET_PET_ATTRIBUTE_FLAG:
            return self.handle_set_pet_attribute_flag(packet)
        if packet.cmd == CMD_SKILL_ADD:
            return self.handle_skill_add(packet)
        if packet.cmd == CMD_SKILL_PET_ADD:
            return self.handle_skill_pet_add(packet)
        if packet.cmd == CMD_SKILL_GETLIST:
            return self.handle_skill_getlist(packet)
        if packet.cmd == CMD_AUTO_PET_ALLOCATE_ATTRPOINTS:
            return self.handle_auto_pet_allocate_attrpoints(packet)
        if packet.cmd == CMD_SKILL_DEL:
            return self.handle_skill_del(packet)
        if packet.cmd == CMD_SKILL_PET_DEL:
            return self.handle_skill_pet_del(packet)
        if packet.cmd == CMD_PET_ALLOCATE_ATTRPOINTS:
            return self.handle_pet_allocate_attrpoints(packet)
        if packet.cmd == CMD_SKILL_UNLOCK_PET:
            return self.handle_skill_unlock_pet(packet)
        if packet.cmd == CMD_BATTLE_SET_SKILL_LEVEL:
            return self.handle_battle_set_skill_level(packet)
        if packet.cmd == CMD_SKILL_EXP_SHARE:
            return self.handle_skill_exp_share(packet)
        if packet.cmd == CMD_MAP_GET_MONSTERS:
            return self.handle_map_get_monsters(packet)
        if packet.cmd in (CMD_BATTLE_INVITE, CMD_BATTLE_TRIGGER):
            return self.handle_battle_trigger(packet)
        if packet.cmd == CMD_BATTLE_RES_LOAD_PROGRESS:
            return self.handle_battle_res_load_progress(packet)
        if packet.cmd == CMD_BATTLE_INIT_STATE:
            return self.handle_battle_init_state(packet)
        if packet.cmd == CMD_BATTLE_ROUND_ACTION:
            return self.handle_battle_round_action(packet)
        if packet.cmd in (CMD_BATTLE_ROUND_USE_ITEM, CMD_BATTLE_ROUND_USE_CAPTURE_ITEM):
            return self.handle_battle_round_use_item(packet)
        if packet.cmd == CMD_BATTLE_ROUND_CALL_PET:
            return self.handle_battle_round_call_pet(packet)
        if packet.cmd in (
            CMD_BATTLE_ACCEPT,
            CMD_BATTLE_REFUSE,
            CMD_BATTLE_CANCEL,
            CMD_BATTLE_MODULE_EXIT_REPORT,
        ):
            return pack_packet(packet.cmd, packet.user_id)
        if packet.cmd == CMD_TASK_GET_ALL_TASK_INFO:
            return self.handle_get_all_task_info(packet)
        if packet.cmd == CMD_TASK_SUBMIT_BUFFER_AND_ACCEPT_TASK:
            return self.handle_submit_buffer_and_accept_task(packet)
        if packet.cmd == CMD_TASK_SUBMIT_BUFFER_AND_NODE:
            return self.handle_submit_buffer_and_node(packet)
        if packet.cmd == CMD_TASK_SUBMIT_BUFFER:
            return self.handle_submit_buffer(packet)
        if packet.cmd == CMD_TASK_GET_SERVER_BUFFER:
            return self.handle_get_server_buffer(packet)
        if packet.cmd == CMD_TASK_GET_LOOP_TASK:
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))
        if packet.cmd == CMD_TITLE_LIST_REQUEST:
            return self.handle_title_list_request(packet)
        if packet.cmd == CMD_TITLE_EQUIP:
            return self.handle_title_equip(packet)
        if packet.cmd == CMD_STORAGE_PET_LIST:
            return self.handle_storage_pet_list(packet)
        if packet.cmd == CMD_MAZE_GET_STATE:
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))
        if packet.cmd == CMD_HOUSE_GET_INFO:
            return self.handle_house_get_info(packet)
        if packet.cmd == CMD_HOUSE_EXP_CHANGE:
            return self.handle_house_exp_change(packet)
        if packet.cmd == CMD_DO_PET_REINCARNATION:
            return self.handle_do_pet_reincarnation(packet)
        if packet.cmd in ZERO_COUNT_COMMANDS:
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))

        logging.warning("unhandled cmd %s", packet.cmd)
        return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

    def handle_get_auth_pic(self, packet: Packet) -> bytes:
        # Body starts with uint32. 0 means "no captcha required".
        body = struct.pack(">I", 0)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_login(self, packet: Packet) -> bytes:
        user_id = packet.user_id
        session = self.sessions.get(user_id)
        if session is None:
            session = secrets.token_bytes(16)
            self.sessions[user_id] = session

        # LoginMSInfo:
        # uint32 flag: 0 success
        # 16 bytes session
        # uint32 roleCreate: 1 lets the client enter the game server. The
        # in-map 11101 flow uses PersonInfo.isInitInfo for the actual create UI.
        role_create = 1
        body = struct.pack(">I", 0) + session + struct.pack(">I", role_create)
        logging.info("login user=%s roleCreate=%s", user_id, role_create)
        return pack_packet(packet.cmd, user_id, body=body)

    def handle_recommend_servers(self, packet: Packet) -> bytes:
        # CommendSvrInfo:
        # uint32 maxOnlineID, uint32 isVIP, uint32 onlineCnt, ServerInfo...
        body = (
            struct.pack(">III", len(self.servers), 0, len(self.servers))
            + b"".join(pack_server_info(server) for server in self.servers)
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_range_servers(self, packet: Packet) -> bytes:
        start, end = parse_range_request(packet.body)
        selected = [
            server for server in self.servers if start <= server.online_id <= end
        ]
        body = struct.pack(">I", len(selected)) + b"".join(
            pack_server_info(server) for server in selected
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_list_map_player(self, packet: Packet) -> bytes:
        user_ids = self.get_same_map_user_ids(packet.user_id)
        body = struct.pack(">I", len(user_ids))
        for user_id in user_ids:
            profile = self.get_role_profile(user_id)
            body += pack_simple_person_info(
                profile,
                self.get_dressed_equips(user_id),
                self.get_follow_pet(user_id),
            )
        logging.info(
            "list map player user=%s map=%s count=%s players=%s",
            packet.user_id,
            self.get_role_profile(packet.user_id).map_id,
            len(user_ids),
            list(user_ids),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_create_role(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        profile.flag |= ROLE_FLAG_CREATE
        if profile.profession <= 0:
            profile.profession = DEFAULT_PROFESSION
        self.apply_profession_title(profile)
        profile.map_id = POST_TUTORIAL_MAP_ID
        profile.map_type = 0
        profile.pos_x = POST_TUTORIAL_POS_X
        profile.pos_y = POST_TUTORIAL_POS_Y
        self.db.save_role_profile(profile)
        self.created_users[packet.user_id] = True
        self.db.save_user_created(packet.user_id, True)
        self.complete_initial_task(packet.user_id)
        logging.info(
            "create role user=%s map=%s pos=%s,%s profession=%s",
            packet.user_id,
            profile.map_id,
            profile.pos_x,
            profile.pos_y,
            profile.profession,
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_game_login(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        logging.info(
            "game login user=%s map=%s pos=%s,%s",
            packet.user_id,
            profile.map_id,
            profile.pos_x,
            profile.pos_y,
        )
        body = pack_login_protocol(
            profile,
            self.get_dressed_equips(packet.user_id),
            self.get_follow_pet(packet.user_id),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_map_get_monsters(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        spawns = (
            get_map_monster_spawns(profile.map_id)
            if should_send_map_monster_spawns(profile.map_id)
            else ()
        )
        body = struct.pack(">I", len(spawns))
        for spawn in spawns:
            body += pack_map_monster_spawn(spawn)
        logging.info(
            "map monsters user=%s map=%s type=%s count=%s",
            packet.user_id,
            profile.map_id,
            get_map_monster_type(profile.map_id),
            len(spawns),
        )
        response = pack_packet(packet.cmd, packet.user_id, body=body)
        if get_map_monster_type(profile.map_id) == MAP_MONSTER_TYPE_UNVISIBLE_MONSTER:
            response += self.pack_role_walk_ready(packet.user_id, profile.map_id)
        return response

    def handle_battle_trigger(self, packet: Packet) -> bytes:
        group_id = read_uint(packet.body, 0, DEFAULT_BATTLE_MONSTER_GROUP_ID)
        refresh_id = read_uint(packet.body, 4, DEFAULT_BATTLE_MONSTER_REFRESH_ID)
        if group_id <= 0:
            group_id = DEFAULT_BATTLE_MONSTER_GROUP_ID
        if refresh_id <= 0:
            refresh_id = DEFAULT_BATTLE_MONSTER_REFRESH_ID
        profile = self.get_role_profile(packet.user_id)
        spawn = get_map_monster_spawn(profile.map_id, group_id, refresh_id)
        exact_beast_group_monsters = get_exact_beast_group_monsters(profile.map_id, group_id)
        if exact_beast_group_monsters:
            monsters = create_battle_monsters_from_beast_group(exact_beast_group_monsters)
            monster_type_id = monsters[0].type_id if monsters else DEFAULT_BATTLE_MONSTER_TYPE_ID
        elif spawn is not None:
            monster_type_id = spawn.type_id
            monsters = create_battle_monsters(monster_type_id, spawn.count, profile.map_id)
        elif should_use_map_random_monsters(group_id, refresh_id, profile.map_id):
            if should_skip_random_map_battle(profile.map_id):
                logging.info(
                    "random battle skipped user=%s cmd=%s map=%s group=%s refresh=%s rate=%s%%",
                    packet.user_id,
                    packet.cmd,
                    profile.map_id,
                    group_id,
                    refresh_id,
                    RANDOM_MAP_BATTLE_ENCOUNTER_RATE,
                )
                return self.pack_role_walk_ready(packet.user_id, profile.map_id)
            monsters = create_random_map_battle_monsters(profile.map_id)
            monster_type_id = monsters[0].type_id if monsters else DEFAULT_BATTLE_MONSTER_TYPE_ID
        else:
            beast_group_monsters = get_beast_group_monsters(profile.map_id, group_id)
            if beast_group_monsters:
                monsters = create_battle_monsters_from_beast_group(beast_group_monsters)
                monster_type_id = monsters[0].type_id if monsters else DEFAULT_BATTLE_MONSTER_TYPE_ID
            else:
                monster_type_id = get_monster_type_id_for_group(group_id)
                monsters = create_battle_monsters(
                    monster_type_id,
                    get_monster_count_for_group(group_id),
                    profile.map_id,
                )
        if not monsters:
            monster_type_id = DEFAULT_BATTLE_MONSTER_TYPE_ID
            monsters = create_battle_monsters(
                monster_type_id,
                DEFAULT_BATTLE_MONSTER_COUNT,
                profile.map_id,
            )
        battle_state = BattleState(
            user_id=packet.user_id,
            battle_user_id=packet.user_id,
            timestamp=int(time.time()),
            group_id=group_id,
            refresh_id=refresh_id,
            monster_type_id=monster_type_id,
            monster_hp=sum(monster.hp for monster in monsters),
            monsters=monsters,
        )
        self.battle_states[packet.user_id] = battle_state
        map_notice = pack_packet(
            CMD_MAP_MONSTER_BATTLE,
            packet.user_id,
            body=pack_map_monster_battle_notice(refresh_id, group_id, 1),
        )
        start = pack_packet(
            CMD_BATTLE_START,
            packet.user_id,
            body=self.pack_battle_start(battle_state),
        )
        logging.info(
            "battle start user=%s group=%s refresh=%s monster=%s",
            packet.user_id,
            group_id,
            refresh_id,
            monster_type_id,
        )
        return map_notice + start

    def handle_battle_res_load_progress(self, packet: Packet) -> bytes:
        progress = protocol_ubyte(read_uint(packet.body, 0, 100), 100)
        body = struct.pack(">Ib", protocol_uint(packet.user_id), progress)
        return pack_packet(
            CMD_BATTLE_RES_LOAD_PROGRESS_NOTICE,
            packet.user_id,
            body=body,
        )

    def handle_battle_init_state(self, packet: Packet) -> bytes:
        state = read_uint(packet.body, 0, 0)
        response = pack_packet(packet.cmd, packet.user_id)
        battle_state = self.battle_states.get(packet.user_id)
        if state == 1 and battle_state is not None and not battle_state.initialized:
            battle_state.initialized = True
            response += pack_packet(
                CMD_BATTLE_BEGIN_NOTICE,
                packet.user_id,
                body=struct.pack(">I", 1),
            )
            response += pack_packet(
                CMD_BATTLE_ROUND_SYNC_INFO_RETURN,
                packet.user_id,
                body=self.pack_battle_round_sync_info(battle_state),
            )
        elif state != 1:
            logging.warning(
                "battle init failed user=%s state=%s body=%s",
                packet.user_id,
                state,
                packet.body.hex(),
            )
        return response

    def handle_battle_round_action(self, packet: Packet) -> bytes:
        battle_state = self.get_or_create_battle_state(packet.user_id)

        atk_pet_id = read_uint(packet.body, 0, 0)
        apt_is_opponent = read_uint(packet.body, 4, 1)
        apt_pos = read_uint(packet.body, 8, 0xFFFFFFFF)
        if apt_pos == 0xFFFFFFFF:
            apt_pos = -1
        action_type = read_uint(packet.body, 12, 1)
        action_level = read_uint(packet.body, 16, 1)
        self.record_battle_round_action(
            packet.user_id,
            battle_state,
            atk_pet_id,
            apt_is_opponent,
            apt_pos,
            action_type,
            action_level,
        )
        accepted = pack_packet(CMD_BATTLE_ROUND_ACTION, packet.user_id)
        acted_notice = self.pack_battle_round_act_notice(packet.user_id, atk_pet_id)
        if not self.is_battle_round_ready(packet.user_id, battle_state):
            return accepted + acted_notice

        auto_notices = self.record_assist_pet_auto_battle_actions(
            packet.user_id,
            battle_state,
        )
        round_results = self.resolve_battle_round(packet.user_id, battle_state)
        action_return = pack_packet(
            CMD_BATTLE_ROUND_ACTION_RETURN,
            packet.user_id,
            body=pack_battle_round_action_list(round_results),
        )
        response = accepted + acted_notice + auto_notices + action_return
        if battle_state.escaped:
            response += self.finish_pve_battle(packet.user_id, battle_state, escaped=True)
            battle_state.completed = True
            self.battle_states.pop(packet.user_id, None)
            return response
        if self.is_battle_won(battle_state):
            response += self.finish_pve_battle(packet.user_id, battle_state)
            battle_state.completed = True
            self.battle_states.pop(packet.user_id, None)
            return response

        self.reset_battle_round(battle_state)
        battle_state.awaiting_round_sync = True
        battle_state.pending_round_sync_delay_seconds = self.estimate_battle_round_sync_delay(
            round_results
        )
        return response

    def estimate_battle_round_sync_delay(
        self,
        round_results: List[BattleActionResult],
    ) -> float:
        action_count = len([result for result in round_results if result.loops])
        loop_count = sum(len(result.loops) for result in round_results)
        delay = (
            BATTLE_ROUND_SYNC_BASE_DELAY_SECONDS
            + action_count * BATTLE_ROUND_SYNC_ACTION_DELAY_SECONDS
            + loop_count * BATTLE_ROUND_SYNC_LOOP_DELAY_SECONDS
        )
        return max(
            DEFAULT_BATTLE_ROUND_SYNC_DELAY_SECONDS,
            min(delay, MAX_BATTLE_ROUND_SYNC_DELAY_SECONDS),
        )

    def record_battle_round_action(
        self,
        user_id: int,
        battle_state: BattleState,
        pet_id: int,
        apt_is_opponent: int,
        apt_pos: int,
        action_type: int,
        action_level: int,
    ) -> None:
        action = BattleRoundAction(
            pet_id=pet_id,
            apt_is_opponent=apt_is_opponent,
            apt_pos=apt_pos,
            action_type=max(1, action_type),
            action_level=max(1, action_level),
        )
        action_count = self.count_battle_round_actions(battle_state, pet_id)
        max_action_count = self.max_battle_round_actions_for_pet(user_id, pet_id)
        if action_count < max_action_count:
            battle_state.round_actions.append(action)
        else:
            replaced = False
            updated_actions: List[BattleRoundAction] = []
            for item in reversed(battle_state.round_actions):
                if not replaced and item.pet_id == pet_id:
                    updated_actions.append(action)
                    replaced = True
                else:
                    updated_actions.append(item)
            updated_actions.reverse()
            battle_state.round_actions = updated_actions

    def count_battle_round_actions(
        self,
        battle_state: BattleState,
        pet_id: int,
    ) -> int:
        return len([action for action in battle_state.round_actions if action.pet_id == pet_id])

    def max_battle_round_actions_for_pet(self, user_id: int, pet_id: int) -> int:
        if pet_id == 0 and self.get_battle_active_pet(user_id) is None:
            return 2
        return 1

    def has_battle_round_action(
        self,
        battle_state: BattleState,
        pet_id: int,
    ) -> bool:
        return self.count_battle_round_actions(battle_state, pet_id) > 0

    def expected_battle_round_action_counts(self, user_id: int) -> Dict[int, int]:
        active_pet = self.get_battle_active_pet(user_id)
        expected_counts = {0: 2 if active_pet is None else 1}
        if active_pet is not None:
            expected_counts[active_pet.pet_id] = 1
        return expected_counts

    def is_battle_round_ready(self, user_id: int, battle_state: BattleState) -> bool:
        expected_counts = self.expected_battle_round_action_counts(user_id)
        for pet_id, expected_count in expected_counts.items():
            if self.count_battle_round_actions(battle_state, pet_id) < expected_count:
                return False
        return True

    def record_assist_pet_auto_battle_actions(
        self,
        user_id: int,
        battle_state: BattleState,
    ) -> bytes:
        active_pet = self.get_battle_active_pet(user_id)
        active_pet_id = active_pet.pet_id if active_pet is not None else 0
        notices = b""
        for pet in self.get_assist_battle_pets(user_id, active_pet_id):
            if self.has_battle_round_action(battle_state, pet.pet_id):
                continue
            self.record_battle_round_action(
                user_id,
                battle_state,
                pet.pet_id,
                1,
                -1,
                BATTLE_AUTO_ACTION_ID,
                1,
            )
            notices += self.pack_battle_round_act_notice(user_id, pet.pet_id)
        return notices

    def is_rewardable_role_battle_skill(self, user_id: int, action_type: int) -> bool:
        metadata = get_battle_action_metadata(action_type)
        if action_type in (
            BATTLE_ROLE_BASE_SKILL_ID,
            1,
            5,
            8,
            BATTLE_ROLE_DEFENSE_SKILL_ID,
        ):
            return False
        if metadata is not None and metadata.action_type in (
            BATTLE_ACTION_TYPE_ESCAPE,
            BATTLE_ACTION_TYPE_STANDBY,
        ):
            return False
        return action_type in self.get_role_skills(user_id)

    def resolve_battle_round(
        self,
        user_id: int,
        battle_state: BattleState,
    ) -> List[BattleActionResult]:
        results: List[BattleActionResult] = []
        battle_state.defending_pet_ids = set()
        battle_state.defending_unit_keys = set()
        role_skill_used_this_round = False
        for turn_entry in self.build_battle_turn_order(user_id, battle_state):
            if self.is_battle_won(battle_state) or battle_state.escaped:
                break
            if turn_entry.monster is not None:
                result = self.resolve_monster_battle_action(
                    user_id,
                    battle_state,
                    turn_entry.monster,
                )
                if result is not None:
                    results.append(result)
                continue
            action = turn_entry.action
            if action is None:
                continue
            result, role_skill_used = self.resolve_player_battle_action(
                user_id,
                battle_state,
                action,
                allow_role_skill=not role_skill_used_this_round,
            )
            if role_skill_used:
                role_skill_used_this_round = True
            if result is None:
                continue
            results.append(result)
            if battle_state.escaped or self.is_battle_won(battle_state):
                break
        return results

    def is_battle_won(self, battle_state: BattleState) -> bool:
        monsters = self.get_alive_battle_monsters(battle_state)
        if battle_state.monsters:
            return not monsters
        return battle_state.monster_hp <= 0

    def get_alive_battle_monsters(self, battle_state: BattleState) -> List[BattleMonsterState]:
        return [monster for monster in battle_state.monsters if monster.hp > 0]

    def build_battle_turn_order(
        self,
        user_id: int,
        battle_state: BattleState,
    ) -> List[BattleTurnEntry]:
        entries: List[Tuple[int, int, BattleTurnEntry]] = []
        for idx, action in enumerate(battle_state.round_actions):
            entries.append(
                (
                    self.get_battle_actor_speed(user_id, action.pet_id),
                    idx,
                    BattleTurnEntry(action=action),
                )
            )
        for monster in self.get_alive_battle_monsters(battle_state):
            unit = self.get_monster_battle_unit(monster)
            entries.append((unit.speed, len(entries), BattleTurnEntry(monster=monster)))
        entries.sort(key=lambda item: (-item[0], item[1]))
        return [item[2] for item in entries]

    def get_battle_actor_speed(self, user_id: int, pet_id: int) -> int:
        unit = self.get_player_battle_unit(user_id, pet_id)
        if unit is not None:
            return unit.speed
        return 1

    def get_player_battle_unit(self, user_id: int, pet_id: int) -> Optional[BattleUnit]:
        if pet_id == 0:
            profile = self.get_role_profile(user_id)
            equips = self.get_dressed_equips(user_id)
            bonus = collect_person_stat_bonus(
                profile,
                equips,
                include_equips=True,
            )
            return BattleUnit(
                side=BATTLE_SIDE_PLAYER,
                unit_type=BATTLE_UNIT_ROLE,
                user_id=user_id,
                pet_id=0,
                pos_idx=BATTLE_POS_BACK_CENTER,
                level=profile.level,
                speed=max(1, profile.speed + bonus.speed),
                attack_value=max(1, profile.attack + bonus.attack),
                defense_value=max(1, profile.defense + bonus.defense),
                race=profile.race,
                earth=profile.earth + bonus.earth,
                water=profile.water + bonus.water,
                fire=profile.fire + bonus.fire,
                wind=profile.wind + bonus.wind,
                critical=max(0, profile.critical + bonus.crit),
                base_damage=40,
                base_skill_id=BATTLE_ROLE_BASE_SKILL_ID,
                standby_skill_id=BATTLE_ROLE_STANDBY_SKILL_ID,
                profession=profile.profession,
                magic_attack=max(0, bonus.mattact),
                magic_defense=max(0, profile.magic_defense + bonus.mdefense),
                spirit=max(1, profile.spirit + bonus.spirit),
                weapon_type=get_dressed_weapon_type(equips),
            )
        pet = self.get_pets(user_id).get(pet_id)
        if pet is None:
            return None
        return BattleUnit(
            side=BATTLE_SIDE_PLAYER,
            unit_type=BATTLE_UNIT_PET,
            user_id=user_id,
            pet_id=pet.pet_id,
            pos_idx=self.get_player_battle_pet_pos(user_id, pet.pet_id),
            level=pet.level,
            speed=max(1, pet.speed),
            attack_value=max(1, pet.attack_value),
            defense_value=max(1, pet.defense_value),
            race=pet.race,
            earth=pet.earth,
            water=pet.water,
            fire=pet.fire,
            wind=pet.wind,
            critical=max(0, pet.bisha),
            base_damage=32,
            base_skill_id=BATTLE_PET_BASE_SKILL_IDS[0],
            standby_skill_id=BATTLE_PET_STANDBY_SKILL_ID,
            spirit=max(1, pet.spirit),
        )

    def get_monster_battle_unit(self, monster: BattleMonsterState) -> BattleUnit:
        pet = create_battle_monster_pet_info(
            monster.type_id,
            monster.pet_id,
            monster.level,
            monster.nick,
        )
        return BattleUnit(
            side=BATTLE_SIDE_MONSTER,
            unit_type=BATTLE_UNIT_MONSTER,
            user_id=0,
            pet_id=monster.pet_id,
            pos_idx=monster.pos_idx,
            level=monster.level,
            speed=DEFAULT_BATTLE_MONSTER_SPEED,
            attack_value=max(1, pet.attack_value),
            defense_value=max(1, pet.defense_value),
            race=pet.race,
            earth=pet.earth,
            water=pet.water,
            fire=pet.fire,
            wind=pet.wind,
            critical=max(0, pet.bisha),
            base_damage=DEFAULT_BATTLE_MONSTER_ATTACK_DAMAGE + max(0, monster.level - 1) // 3,
            base_skill_id=BATTLE_PET_BASE_SKILL_IDS[0],
            standby_skill_id=BATTLE_PET_STANDBY_SKILL_ID,
            spirit=max(1, pet.spirit),
            monster=monster,
        )

    def get_player_battle_pet_pos(self, user_id: int, pet_id: int) -> int:
        for pos_idx, candidate_pet_id in self.get_player_battle_targets(user_id):
            if candidate_pet_id == pet_id:
                return pos_idx
        return BATTLE_POS_FRONT_CENTER

    def battle_unit_key(self, side: int, pet_id: int) -> Tuple[int, int]:
        return side, pet_id

    def mark_battle_unit_defending(self, battle_state: BattleState, unit: BattleUnit) -> None:
        battle_state.defending_unit_keys.add(self.battle_unit_key(unit.side, unit.pet_id))
        if unit.side == BATTLE_SIDE_PLAYER:
            battle_state.defending_pet_ids.add(unit.pet_id)

    def is_battle_target_defending(
        self,
        battle_state: BattleState,
        target: BattleTarget,
    ) -> bool:
        return self.battle_unit_key(target.side, target.pet_id) in battle_state.defending_unit_keys

    def get_player_battle_target_states(self, user_id: int) -> Tuple[BattleTarget, ...]:
        targets: List[BattleTarget] = []
        for pos_idx, pet_id in self.get_player_battle_targets(user_id):
            unit = self.get_player_battle_unit(user_id, pet_id)
            if unit is None:
                continue
            targets.append(self.battle_unit_as_target(unit))
        return tuple(targets)

    def get_monster_battle_target_states(
        self,
        battle_state: BattleState,
    ) -> Tuple[BattleTarget, ...]:
        return tuple(
            self.battle_unit_as_target(self.get_monster_battle_unit(monster))
            for monster in sorted(self.get_alive_battle_monsters(battle_state), key=lambda item: item.pos_idx)
        )

    def get_battle_side_targets(
        self,
        user_id: int,
        battle_state: BattleState,
        side: int,
    ) -> Tuple[BattleTarget, ...]:
        if side == BATTLE_SIDE_PLAYER:
            return self.get_player_battle_target_states(user_id)
        return self.get_monster_battle_target_states(battle_state)

    def get_battle_opponent_side(self, side: int) -> int:
        if side == BATTLE_SIDE_PLAYER:
            return BATTLE_SIDE_MONSTER
        return BATTLE_SIDE_PLAYER

    def battle_unit_as_target(self, unit: BattleUnit) -> BattleTarget:
        return BattleTarget(
            side=unit.side,
            user_id=unit.user_id,
            pet_id=unit.pet_id,
            pos_idx=unit.pos_idx,
            level=unit.level,
            defense_value=unit.defense_value,
            race=unit.race,
            earth=unit.earth,
            water=unit.water,
            fire=unit.fire,
            wind=unit.wind,
            magic_defense=unit.magic_defense,
            spirit=unit.spirit,
            monster=unit.monster,
        )

    def select_battle_target(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        target_enemy: bool,
        apt_pos: int,
    ) -> BattleTarget:
        target_side = self.get_battle_opponent_side(actor.side) if target_enemy else actor.side
        targets = self.get_battle_side_targets(user_id, battle_state, target_side)
        for target in targets:
            if target.pos_idx == apt_pos:
                return target
        if not target_enemy and apt_pos == -1:
            for target in targets:
                if target.pet_id == actor.pet_id:
                    return target
        if targets:
            return targets[0]
        return self.battle_unit_as_target(actor)

    def select_random_battle_target(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        target_enemy: bool,
    ) -> BattleTarget:
        target_side = self.get_battle_opponent_side(actor.side) if target_enemy else actor.side
        targets = self.get_battle_side_targets(user_id, battle_state, target_side)
        if not targets:
            return self.battle_unit_as_target(actor)
        return secrets.choice(targets)

    def select_all_battle_targets(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        target_enemy: bool,
    ) -> Tuple[BattleTarget, ...]:
        target_side = self.get_battle_opponent_side(actor.side) if target_enemy else actor.side
        return self.get_battle_side_targets(user_id, battle_state, target_side)

    def select_t_shape_battle_targets(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        target_enemy: bool,
        center_pos: int,
    ) -> Tuple[BattleTarget, ...]:
        targets_by_pos = {
            target.pos_idx: target
            for target in self.select_all_battle_targets(user_id, battle_state, actor, target_enemy)
        }
        targets: List[BattleTarget] = []
        for pos_idx in battle_t_shape_positions(center_pos):
            target = targets_by_pos.get(pos_idx)
            if target is not None:
                targets.append(target)
        return tuple(targets)

    def select_limited_battle_targets(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        target_enemy: bool,
        apt_pos: int,
        target_count: int,
    ) -> Tuple[BattleTarget, ...]:
        targets = self.select_all_battle_targets(user_id, battle_state, actor, target_enemy)
        if target_count <= 0:
            return ()
        selected: List[BattleTarget] = []
        for target in targets:
            if target.pos_idx == apt_pos:
                selected.append(target)
                break
        for target in targets:
            if len(selected) >= target_count:
                break
            if target not in selected:
                selected.append(target)
        return tuple(selected)

    def apply_battle_target_hp_change(
        self,
        battle_state: BattleState,
        target: BattleTarget,
        change_hp: int,
    ) -> None:
        if target.monster is None or change_hp == 0:
            return
        if change_hp < 0:
            target.monster.hp = max(0, target.monster.hp + change_hp)
        else:
            target.monster.hp = min(target.monster.hp_max, target.monster.hp + change_hp)
        battle_state.monster_hp = sum(item.hp for item in battle_state.monsters)

    def reduce_battle_target_mp(
        self,
        user_id: int,
        target: BattleTarget,
        skill_level: int,
    ) -> int:
        ratio = pohun_mp_reduce_ratio(skill_level)
        if target.monster is not None:
            reduced = battle_percent_reduction(target.monster.mp, ratio)
            if reduced > 0:
                target.monster.mp = max(0, target.monster.mp - reduced)
            return reduced
        if target.side != BATTLE_SIDE_PLAYER:
            return 0
        if target.pet_id == 0:
            profile = self.get_role_profile(user_id)
            reduced = battle_percent_reduction(profile.mana, ratio)
            if reduced > 0:
                profile.mana = max(0, profile.mana - reduced)
                self.db.save_role_profile(profile)
            return reduced
        pet = self.get_pets(user_id).get(target.pet_id)
        if pet is None:
            return 0
        reduced = battle_percent_reduction(pet.mp, ratio)
        if reduced > 0:
            pet.mp = max(0, pet.mp - reduced)
            self.db.save_pet(user_id, pet)
        return reduced

    def get_battle_unit_defense_action_id(self, actor: BattleUnit) -> int:
        if actor.unit_type == BATTLE_UNIT_ROLE:
            return BATTLE_ROLE_DEFENSE_SKILL_ID
        return BATTLE_PET_DEFENSE_SKILL_ID

    def get_battle_action_mp_cost(
        self,
        actor: BattleUnit,
        skill_id: int,
        skill_level: int,
    ) -> int:
        metadata = get_battle_action_metadata(skill_id)
        action_kind = metadata.action_type if metadata is not None else 0
        if action_kind in (
            BATTLE_ACTION_TYPE_DEFENSE,
            BATTLE_ACTION_TYPE_STATE_DEFENSE,
            BATTLE_ACTION_TYPE_DEFENSE_STATE,
            BATTLE_ACTION_TYPE_ESCAPE,
            BATTLE_ACTION_TYPE_STANDBY,
        ):
            return 0
        if skill_id in (
            actor.base_skill_id,
            actor.standby_skill_id,
            BATTLE_ROLE_DEFENSE_SKILL_ID,
            BATTLE_PET_DEFENSE_SKILL_ID,
        ) + BATTLE_PET_BASE_SKILL_IDS:
            return 0
        return battle_skill_mp_cost(skill_id, skill_level, actor.profession)

    def get_battle_actor_mp(self, user_id: int, actor: BattleUnit) -> int:
        if actor.monster is not None:
            return max(0, actor.monster.mp)
        if actor.unit_type == BATTLE_UNIT_ROLE:
            return max(0, self.get_role_profile(user_id).mana)
        pet = self.get_pets(user_id).get(actor.pet_id)
        if pet is None:
            return 0
        return max(0, pet.mp)

    def can_spend_battle_actor_mp(
        self,
        user_id: int,
        actor: BattleUnit,
        skill_id: int,
        skill_level: int,
    ) -> bool:
        cost = self.get_battle_action_mp_cost(actor, skill_id, skill_level)
        return cost <= 0 or self.get_battle_actor_mp(user_id, actor) >= cost

    def spend_battle_actor_mp(
        self,
        user_id: int,
        actor: BattleUnit,
        skill_id: int,
        skill_level: int,
    ) -> int:
        cost = self.get_battle_action_mp_cost(actor, skill_id, skill_level)
        if cost <= 0 or self.get_battle_actor_mp(user_id, actor) < cost:
            return 0
        if actor.monster is not None:
            actor.monster.mp = max(0, actor.monster.mp - cost)
            return cost
        if actor.unit_type == BATTLE_UNIT_ROLE:
            profile = self.get_role_profile(user_id)
            profile.mana = max(0, profile.mana - cost)
            self.db.save_role_profile(profile)
            return cost
        pet = self.get_pets(user_id).get(actor.pet_id)
        if pet is None:
            return 0
        pet.mp = max(0, pet.mp - cost)
        self.db.save_pet(user_id, pet)
        return cost

    def calculate_battle_unit_damage(self, actor: BattleUnit, action_level: int) -> int:
        return actor.base_damage + max(0, action_level - 1) * 8

    def is_battle_action_critical(self, actor: BattleUnit) -> bool:
        chance = max(0, min(BATTLE_CRITICAL_RATE_MAX, int(actor.critical)))
        if chance <= 0:
            return False
        if chance >= BATTLE_CRITICAL_RATE_MAX:
            return True
        return secrets.randbelow(BATTLE_CRITICAL_RATE_MAX) < chance

    def calculate_battle_normal_attack_damage(
        self,
        actor: BattleUnit,
        target: BattleTarget,
    ) -> float:
        real_attack = real_battle_stat(actor.attack_value)
        real_defense = real_battle_stat(target.defense_value)
        denominator = real_attack + BATTLE_DEFENSE_FACTOR * real_defense
        if denominator <= 0:
            return 1.0
        return (
            BATTLE_NORMAL_ATTACK_FACTOR
            * real_attack
            * real_attack
            / denominator
            * battle_crystal_multiplier(actor, target)
            * battle_race_multiplier(actor.race, target.race)
        )

    def calculate_battle_critical_bonus(
        self,
        actor: BattleUnit,
        target: BattleTarget,
        skill_multiplier: float,
    ) -> float:
        return (
            0.5
            * real_battle_stat(target.defense_value)
            * BATTLE_CRITICAL_CRYSTAL_MULTIPLIER
            * battle_race_multiplier(actor.race, target.race)
            * max(0.0, skill_multiplier)
            * battle_critical_level_multiplier(actor.level, target.level)
        )

    def calculate_battle_magic_damage(
        self,
        actor: BattleUnit,
        target: BattleTarget,
        action_type: int,
        action_level: int,
    ) -> float:
        shape = battle_magic_skill_shape(action_type)
        caster_category = battle_magic_caster_category(actor, shape)
        base_damage = battle_magic_base_damage(shape, caster_category, action_level)
        element_multiplier = battle_magic_element_multiplier(action_type, target)
        return (
            float(base_damage)
            * battle_magic_spirit_correction(actor.spirit, target.spirit)
            * battle_magic_resist_multiplier(actor.magic_attack, target.magic_defense)
            * battle_magic_crystal_multiplier(actor, target)
            * element_multiplier
            * battle_magic_attack_boost(caster_category, actor.magic_attack, action_level)
            * battle_magic_spirit_boost(actor.spirit, action_level)
            * battle_magic_race_multiplier(actor.race, target.race, element_multiplier)
            * battle_holy_undead_multiplier(actor, target, action_level)
            * battle_magic_level_multiplier(actor.level, target.level)
        )

    def calculate_battle_unit_skill_damage(
        self,
        actor: BattleUnit,
        target: BattleTarget,
        action_type: int,
        action_level: int,
        skill_multiplier: Optional[float] = None,
        allow_critical: bool = True,
    ) -> BattleDamageResult:
        if is_battle_magic_skill(action_type):
            damage = self.calculate_battle_magic_damage(
                actor,
                target,
                action_type,
                action_level,
            )
            return BattleDamageResult(max(1, int(damage)))

        if skill_multiplier is None:
            skill_multiplier = battle_skill_damage_ratio(action_type, action_level)

        damage = self.calculate_battle_normal_attack_damage(actor, target) * skill_multiplier
        critical = allow_critical and self.is_battle_action_critical(actor)
        if critical:
            damage += self.calculate_battle_critical_bonus(
                actor,
                target,
                skill_multiplier,
            )
        return BattleDamageResult(max(1, int(damage)), critical)

    def make_battle_action_loop(
        self,
        battle_state: BattleState,
        actor: BattleUnit,
        target: BattleTarget,
        action_type: int,
        action_level: int,
        state2: Optional[int] = None,
        change_hp: int = 0,
        change_mp: int = 0,
        increase_hp: int = 0,
        display_action_type: int = 0,
        critical: bool = False,
    ) -> BattleActionLoopResult:
        if state2 is None:
            state2 = (
                BATTLE_STATE2_DEFENSE
                if self.is_battle_target_defending(battle_state, target)
                else BATTLE_STATE2_INJURED
            )
        if critical:
            state2 |= BATTLE_STATE2_CRITICAL
        return BattleActionLoopResult(
            attacker_user_id=actor.user_id,
            attacker_pet_id=actor.pet_id,
            target_user_id=target.user_id,
            target_pet_id=target.pet_id,
            action_type=action_type,
            action_level=action_level,
            state2=state2,
            change_hp=change_hp,
            change_mp=change_mp,
            increase_hp=increase_hp,
            display_action_type=display_action_type,
        )

    def resolve_player_battle_action(
        self,
        user_id: int,
        battle_state: BattleState,
        action: BattleRoundAction,
        allow_role_skill: bool = True,
    ) -> Tuple[Optional[BattleActionResult], bool]:
        actor = self.get_player_battle_unit(user_id, action.pet_id)
        if actor is None:
            return None, False
        action_type, action_level = self.resolve_battle_action_selection(
            user_id,
            battle_state,
            action,
            actor,
        )
        action_downgraded = False
        if (
            action.pet_id == 0
            and self.should_downgrade_extra_role_action(action_type)
            and (
                not allow_role_skill
                or not self.is_rewardable_role_battle_skill(user_id, action_type)
            )
        ):
            action_type, action_level = BATTLE_ROLE_BASE_SKILL_ID, 1
            action_downgraded = True
        if not self.can_spend_battle_actor_mp(user_id, actor, action_type, action_level):
            if action.action_type == BATTLE_AUTO_ACTION_ID:
                action_type, action_level = self.get_battle_unit_defense_action_id(actor), 1
            else:
                logging.info(
                    "battle skill mp insufficient user=%s pet=%s skill=%s level=%s mp=%s cost=%s",
                    user_id,
                    action.pet_id,
                    action_type,
                    action_level,
                    self.get_battle_actor_mp(user_id, actor),
                    self.get_battle_action_mp_cost(actor, action_type, action_level),
                )
                return None, False
        role_skill_used = (
            action.pet_id == 0
            and self.is_rewardable_role_battle_skill(user_id, action_type)
        )
        if role_skill_used:
            battle_state.role_action_skill_counts[action_type] = (
                battle_state.role_action_skill_counts.get(action_type, 0) + 1
            )
        metadata = get_battle_action_metadata(action_type)
        action_kind = metadata.action_type if metadata is not None else 0
        self.remember_released_battle_skill(
            user_id,
            battle_state,
            action.pet_id,
            action_type,
            action_level,
            action_kind,
        )
        target_opponent = (
            action_downgraded
            or action.apt_is_opponent != 0
            or action.action_type == BATTLE_AUTO_ACTION_ID
        )
        result = self.resolve_battle_unit_action(
            user_id,
            battle_state,
            actor,
            action,
            action_type,
            action_level,
            target_opponent,
        )
        return result, role_skill_used

    def resolve_battle_unit_action(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        action: BattleRoundAction,
        action_type: int,
        action_level: int,
        target_enemy: bool,
    ) -> Optional[BattleActionResult]:
        metadata = get_battle_action_metadata(action_type)
        action_kind = metadata.action_type if metadata is not None else 0
        if action_kind == BATTLE_ACTION_TYPE_ESCAPE:
            battle_state.escaped = True
            return BattleActionResult((self.make_battle_action_loop(
                battle_state,
                actor,
                self.battle_unit_as_target(actor),
                action_type,
                action_level,
                state2=BATTLE_STATE2_ESCAPE_SUCCESS,
            ),))
        if action_kind in (
            BATTLE_ACTION_TYPE_DEFENSE,
            BATTLE_ACTION_TYPE_STATE_DEFENSE,
            BATTLE_ACTION_TYPE_DEFENSE_STATE,
        ):
            self.mark_battle_unit_defending(battle_state, actor)
            return None

        if not self.can_spend_battle_actor_mp(user_id, actor, action_type, action_level):
            return None
        self.spend_battle_actor_mp(user_id, actor, action_type, action_level)
        actor_mp_change = 0
        if action_kind == BATTLE_ACTION_TYPE_STANDBY:
            return BattleActionResult((self.make_battle_action_loop(
                battle_state,
                actor,
                self.battle_unit_as_target(actor),
                action_type,
                action_level,
                state2=0,
            ),), actor_mp_change=actor_mp_change)

        if action_kind == BATTLE_ACTION_TYPE_HP_RECOVER:
            if metadata is not None and metadata.apply_target == BATTLE_ACTION_APPLY_TARGET_SELF:
                target = self.battle_unit_as_target(actor)
            elif action.apt_pos == -1:
                target = self.select_random_battle_target(user_id, battle_state, actor, False)
            else:
                target = self.select_battle_target(user_id, battle_state, actor, False, action.apt_pos)
            heal_hp = self.calculate_battle_unit_damage(actor, action_level)
            self.apply_battle_target_hp_change(battle_state, target, heal_hp)
            return BattleActionResult((self.make_battle_action_loop(
                battle_state,
                actor,
                target,
                action_type,
                action_level,
                state2=BATTLE_STATE2_INJURED,
                change_hp=heal_hp,
            ),), actor_mp_change=actor_mp_change)

        if action_type in (BATTLE_ROLE_CHASE_SKILL_ID, BATTLE_PET_CHASE_SKILL_ID):
            return self.resolve_chase_battle_unit_action(
                user_id,
                battle_state,
                actor,
                action,
                action_type,
                action_level,
                actor_mp_change,
            )
        if action_type == BATTLE_ROLE_DOUQI_SKILL_ID:
            return self.resolve_douqi_battle_unit_action(
                user_id,
                battle_state,
                actor,
                action,
                action_level,
                actor_mp_change,
            )

        if action_type in BATTLE_ALL_MAGIC_SKILL_IDS:
            return self.resolve_multi_battle_unit_action(
                battle_state,
                actor,
                action_type,
                action_level,
                self.select_all_battle_targets(user_id, battle_state, actor, target_enemy),
                actor_mp_change,
            )
        if action_type in BATTLE_T_SHAPE_MAGIC_SKILL_IDS:
            center_pos = action.apt_pos
            if center_pos == -1:
                center_pos = self.select_random_battle_target(
                    user_id,
                    battle_state,
                    actor,
                    target_enemy,
                ).pos_idx
            return self.resolve_multi_battle_unit_action(
                battle_state,
                actor,
                action_type,
                action_level,
                self.select_t_shape_battle_targets(
                    user_id,
                    battle_state,
                    actor,
                    target_enemy,
                    center_pos,
                ),
                actor_mp_change,
            )

        target = (
            self.select_random_battle_target(user_id, battle_state, actor, target_enemy)
            if action.apt_pos == -1
            else self.select_battle_target(user_id, battle_state, actor, target_enemy, action.apt_pos)
        )
        if action_type in (BATTLE_ROLE_POHUN_SKILL_ID, BATTLE_PET_POHUN_SKILL_ID):
            change_mp = -self.reduce_battle_target_mp(user_id, target, action_level)
            return BattleActionResult((self.make_battle_action_loop(
                battle_state,
                actor,
                target,
                action_type,
                action_level,
                change_mp=change_mp,
            ),), actor_mp_change=actor_mp_change)

        increase_hp = 0
        if action_type == BATTLE_PET_BENGYA_SKILL_ID:
            if self.is_battle_target_defending(battle_state, target):
                damage_result = self.calculate_battle_unit_skill_damage(
                    actor,
                    target,
                    action_type,
                    action_level,
                    skill_multiplier=bengya_damage_ratio(action_level),
                )
            else:
                damage_result = BattleDamageResult(1)
        else:
            damage_result = self.calculate_battle_unit_skill_damage(
                actor,
                target,
                action_type,
                action_level,
            )
        damage = damage_result.damage
        if action_kind in (
            BATTLE_ACTION_TYPE_HP_SUCK_MAGIC,
            BATTLE_ACTION_TYPE_HP_SUCK_ATTACK,
        ):
            increase_hp = max(1, damage // 2)
            if actor.monster is not None:
                actor.monster.hp = min(actor.monster.hp_max, actor.monster.hp + increase_hp)
                battle_state.monster_hp = sum(item.hp for item in battle_state.monsters)
        self.apply_battle_target_hp_change(battle_state, target, -damage)
        return BattleActionResult((self.make_battle_action_loop(
            battle_state,
            actor,
            target,
            action_type,
            action_level,
            change_hp=-damage,
            increase_hp=increase_hp,
            critical=damage_result.critical,
        ),), actor_mp_change=actor_mp_change)

    def should_downgrade_extra_role_action(self, action_type: int) -> bool:
        if action_type == BATTLE_ROLE_BASE_SKILL_ID:
            return False
        metadata = get_battle_action_metadata(action_type)
        action_kind = metadata.action_type if metadata is not None else 0
        if action_kind in (
            BATTLE_ACTION_TYPE_DEFENSE,
            BATTLE_ACTION_TYPE_STATE_DEFENSE,
            BATTLE_ACTION_TYPE_DEFENSE_STATE,
        ):
            return False
        return True

    def resolve_battle_action_selection(
        self,
        user_id: int,
        battle_state: BattleState,
        action: BattleRoundAction,
        actor: BattleUnit,
    ) -> Tuple[int, int]:
        if action.action_type != BATTLE_AUTO_ACTION_ID:
            return action.action_type, action.action_level
        candidates = (
            battle_state.selected_skill_by_pet_id.get(action.pet_id),
            battle_state.last_released_skill_by_pet_id.get(action.pet_id),
            self.get_last_released_battle_skills(user_id).get(action.pet_id),
        )
        for candidate in candidates:
            if candidate is None:
                continue
            skill_id, skill_level = candidate
            if not self.is_valid_battle_skill_selection(
                user_id,
                action.pet_id,
                skill_id,
                skill_level,
            ):
                continue
            if self.can_spend_battle_actor_mp(user_id, actor, skill_id, skill_level):
                return candidate
            return self.get_battle_unit_defense_action_id(actor), 1
        if action.pet_id == 0:
            return BATTLE_ROLE_BASE_SKILL_ID, 1
        return BATTLE_PET_BASE_SKILL_IDS[0], 1

    def get_last_released_battle_skills(
        self,
        user_id: int,
    ) -> Dict[int, Tuple[int, int]]:
        if user_id not in self.last_released_battle_skills:
            skills = self.db.load_pet_battle_skill_states(user_id)
            role_skill = self.db.load_role_battle_skill_state(user_id)
            if role_skill is not None:
                skills[0] = role_skill
            self.last_released_battle_skills[user_id] = skills
        return self.last_released_battle_skills[user_id]

    def remember_released_battle_skill(
        self,
        user_id: int,
        battle_state: BattleState,
        pet_id: int,
        skill_id: int,
        skill_level: int,
        action_kind: int,
    ) -> None:
        if action_kind in (
            BATTLE_ACTION_TYPE_ESCAPE,
            BATTLE_ACTION_TYPE_STANDBY,
        ):
            return
        if pet_id == 0 and not self.is_rewardable_role_battle_skill(user_id, skill_id):
            return
        if pet_id != 0 and skill_id in BATTLE_PET_BASE_SKILL_IDS:
            return
        if self.is_valid_battle_skill_selection(user_id, pet_id, skill_id, skill_level):
            battle_state.last_released_skill_by_pet_id[pet_id] = (skill_id, skill_level)
            remembered_skills = self.get_last_released_battle_skills(user_id)
            remembered_skill = (skill_id, skill_level)
            saved_skill = remembered_skills.get(pet_id)
            remembered_skills[pet_id] = remembered_skill
            if saved_skill == remembered_skill:
                return
            if pet_id == 0:
                self.db.save_role_battle_skill_state(
                    user_id,
                    skill_id,
                    skill_level,
                )
            else:
                self.db.save_pet_battle_skill_state(
                    user_id,
                    pet_id,
                    skill_id,
                    skill_level,
                )

    def is_valid_battle_skill_selection(
        self,
        user_id: int,
        pet_id: int,
        skill_id: int,
        skill_level: int,
    ) -> bool:
        if skill_id <= 0 or skill_level <= 0:
            return False
        if pet_id == 0:
            skill = self.get_role_skills(user_id).get(skill_id)
            return skill is not None and skill_level <= skill.level
        return skill_level <= self.get_pet_battle_skill_level(
            user_id,
            pet_id,
            skill_id,
        )

    def get_pet_battle_skill_level(
        self,
        user_id: int,
        pet_id: int,
        skill_id: int,
    ) -> int:
        pet = self.get_pets(user_id).get(pet_id)
        skill = next((item for item in pet.skills if item.skill_id == skill_id), None) if pet else None
        if pet is None or skill is None:
            return 0
        return effective_pet_battle_skill_level(pet, skill)

    def get_player_battle_targets(self, user_id: int) -> Tuple[Tuple[int, int], ...]:
        candidates: List[Tuple[int, int]] = []
        active_pet = self.get_battle_active_pet(user_id)
        active_pet_id = active_pet.pet_id if active_pet is not None else 0
        assist_pets = self.get_assist_battle_pets(user_id, active_pet_id)
        if len(assist_pets) >= 1:
            candidates.append((BATTLE_POS_FRONT_RIGHT, assist_pets[0].pet_id))
        if active_pet is not None:
            candidates.append((BATTLE_POS_FRONT_CENTER, active_pet.pet_id))
        if len(assist_pets) >= 2:
            candidates.append((BATTLE_POS_FRONT_LEFT, assist_pets[1].pet_id))
        candidates.append((BATTLE_POS_BACK_CENTER, 0))
        return tuple(candidates)

    def resolve_douqi_battle_unit_action(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        action: BattleRoundAction,
        action_level: int,
        actor_mp_change: int = 0,
    ) -> BattleActionResult:
        target_count = douqi_target_count(action_level)
        loops: List[BattleActionLoopResult] = []
        targets = self.select_limited_battle_targets(
            user_id,
            battle_state,
            actor,
            True,
            action.apt_pos,
            target_count,
        )
        for target in targets:
            damage_result = self.calculate_battle_unit_skill_damage(
                actor,
                target,
                BATTLE_ROLE_DOUQI_SKILL_ID,
                action_level,
            )
            damage = damage_result.damage
            self.apply_battle_target_hp_change(battle_state, target, -damage)
            loops.append(self.make_battle_action_loop(
                battle_state,
                actor,
                target,
                BATTLE_ROLE_DOUQI_SKILL_ID,
                action_level=action_level,
                change_hp=-damage,
                critical=damage_result.critical,
            ))
        return BattleActionResult(
            tuple(loops),
            split_loops_as_same_sequence=True,
            actor_mp_change=actor_mp_change,
        )

    def resolve_multi_battle_unit_action(
        self,
        battle_state: BattleState,
        actor: BattleUnit,
        action_type: int,
        action_level: int,
        targets: Tuple[BattleTarget, ...],
        actor_mp_change: int = 0,
    ) -> BattleActionResult:
        loops: List[BattleActionLoopResult] = []
        for target in targets:
            damage_result = self.calculate_battle_unit_skill_damage(
                actor,
                target,
                action_type,
                action_level,
            )
            damage = damage_result.damage
            self.apply_battle_target_hp_change(battle_state, target, -damage)
            loops.append(self.make_battle_action_loop(
                battle_state,
                actor,
                target,
                action_type,
                action_level,
                change_hp=-damage,
                critical=damage_result.critical,
            ))
        return BattleActionResult(
            tuple(loops),
            split_loops_as_same_sequence=True,
            actor_mp_change=actor_mp_change,
        )

    def resolve_chase_battle_unit_action(
        self,
        user_id: int,
        battle_state: BattleState,
        actor: BattleUnit,
        action: BattleRoundAction,
        action_type: int,
        action_level: int,
        actor_mp_change: int = 0,
    ) -> BattleActionResult:
        hit_count = chase_hit_count(action_level)
        loops: List[BattleActionLoopResult] = []
        target_enemy = True
        for hit_idx in range(hit_count):
            if self.is_battle_won(battle_state):
                break
            target = (
                self.select_battle_target(user_id, battle_state, actor, target_enemy, action.apt_pos)
                if hit_idx == 0 and action.apt_pos != -1
                else self.select_random_battle_target(user_id, battle_state, actor, target_enemy)
            )
            damage_result = self.calculate_battle_unit_skill_damage(
                actor,
                target,
                action_type,
                action_level,
                skill_multiplier=chase_damage_ratio(action_level),
            )
            damage = damage_result.damage
            self.apply_battle_target_hp_change(battle_state, target, -damage)
            loops.append(self.make_battle_action_loop(
                battle_state,
                actor,
                target,
                action_type=action_type,
                action_level=action_level,
                change_hp=-damage,
                display_action_type=0 if hit_idx == 0 else actor.base_skill_id,
                critical=damage_result.critical,
            ))
        return BattleActionResult(
            tuple(loops),
            split_loops_as_same_sequence=True,
            actor_mp_change=actor_mp_change,
        )

    def resolve_monster_battle_action(
        self,
        user_id: int,
        battle_state: BattleState,
        monster: BattleMonsterState,
    ) -> Optional[BattleActionResult]:
        if monster.hp <= 0:
            return None
        actor = self.get_monster_battle_unit(monster)
        action_type = choose_monster_battle_action(monster.type_id)
        action_level = max(1, min(10, monster.level // 10 + 1))
        action = BattleRoundAction(
            pet_id=monster.pet_id,
            apt_is_opponent=1,
            apt_pos=-1,
            action_type=action_type,
            action_level=action_level,
        )
        return self.resolve_battle_unit_action(
            user_id,
            battle_state,
            actor,
            action,
            action_type,
            action_level,
            True,
        )

    def reset_battle_round(self, battle_state: BattleState) -> None:
        battle_state.round_actions = []

    def handle_battle_round_use_item(self, packet: Packet) -> bytes:
        battle_state = self.get_or_create_battle_state(packet.user_id)
        item_id = read_uint(packet.body, 8, 0)
        if item_id > 0:
            self.consume_item(packet.user_id, item_id, 1)
        logging.info(
            "battle use item user=%s item=%s capture=%s",
            packet.user_id,
            item_id,
            packet.cmd == CMD_BATTLE_ROUND_USE_CAPTURE_ITEM,
        )
        return (
            pack_packet(packet.cmd, packet.user_id)
            + self.pack_battle_round_act_notice(packet.user_id, 0)
            + pack_packet(
                CMD_BATTLE_ROUND_SYNC_INFO_RETURN,
                packet.user_id,
                body=self.pack_battle_round_sync_info(battle_state),
            )
        )

    def handle_battle_round_call_pet(self, packet: Packet) -> bytes:
        battle_state = self.get_or_create_battle_state(packet.user_id)
        pet_id = read_uint(packet.body, 0, 0)
        pets = self.get_pets(packet.user_id)
        if pet_id in pets and pets[pet_id].status != PET_STATUS_DEPOT:
            for pet in pets.values():
                if pet.pet_id == pet_id:
                    pet.status = PET_STATUS_BATTLE
                elif pet.status == PET_STATUS_BATTLE:
                    pet.status = PET_STATUS_WAIT
                self.db.save_pet(packet.user_id, pet)
        logging.info("battle call pet user=%s pet=%s", packet.user_id, pet_id)
        return (
            pack_packet(CMD_BATTLE_ROUND_CALL_PET, packet.user_id)
            + self.pack_battle_round_act_notice(packet.user_id, pet_id)
            + pack_packet(
                CMD_BATTLE_ROUND_SYNC_INFO_RETURN,
                packet.user_id,
                body=self.pack_battle_round_sync_info(battle_state),
            )
        )

    def get_or_create_battle_state(self, user_id: int) -> BattleState:
        battle_state = self.battle_states.get(user_id)
        if battle_state is None:
            profile = self.get_role_profile(user_id)
            monsters = create_battle_monsters(
                DEFAULT_BATTLE_MONSTER_TYPE_ID,
                DEFAULT_BATTLE_MONSTER_COUNT,
                profile.map_id,
            )
            battle_state = BattleState(
                user_id=user_id,
                battle_user_id=user_id,
                timestamp=int(time.time()),
                monsters=monsters,
                monster_hp=sum(monster.hp for monster in monsters),
            )
            self.battle_states[user_id] = battle_state
        elif not battle_state.monsters:
            profile = self.get_role_profile(user_id)
            battle_state.monsters = create_battle_monsters(
                battle_state.monster_type_id,
                1,
                profile.map_id,
            )
            battle_state.monster_hp = sum(monster.hp for monster in battle_state.monsters)
        return battle_state

    def finish_pve_battle(
        self,
        user_id: int,
        battle_state: BattleState,
        escaped: bool = False,
    ) -> bytes:
        if escaped:
            profile = self.get_role_profile(user_id)
            response = pack_packet(
                CMD_BATTLE_OVER_NOTICE,
                user_id,
                body=pack_battle_over_notice(
                    profile,
                    result=BATTLE_RESULT_LOSE,
                    flag=1,
                ),
            )
            return response + self.pack_role_walk_ready(user_id, profile.map_id)

        old_profile = self.get_role_profile(user_id)
        old_profile_level = old_profile.level
        profile = self.apply_role_exp_tree(user_id, DEFAULT_BATTLE_REWARD_EXP)
        active_pet = self.get_battle_active_pet(user_id)
        active_pet_id = active_pet.pet_id if active_pet is not None else 0
        battle_pets = []
        if active_pet is not None:
            battle_pets.append(active_pet)
        battle_pets.extend(self.get_assist_battle_pets(user_id, active_pet_id))
        rewarded_pets: List[PetInfo] = []
        rewarded_pet_ids: Set[int] = set()
        old_pet_levels: Dict[int, int] = {}
        for pet in battle_pets:
            if pet.pet_id in rewarded_pet_ids:
                continue
            old_pet_levels[pet.pet_id] = pet.level
            rewarded_pet = self.apply_pet_exp_tree(
                user_id,
                pet.pet_id,
                DEFAULT_BATTLE_REWARD_EXP,
            )
            if rewarded_pet is not None:
                rewarded_pets.append(rewarded_pet)
                rewarded_pet_ids.add(rewarded_pet.pet_id)
        role_skill_rewards = self.apply_battle_role_skill_rewards(
            user_id,
            battle_state.role_action_skill_counts,
        )
        task_infos = self.update_task_battle_progress(user_id, battle_state.group_id)

        response = pack_packet(
            CMD_BATTLE_OVER_DATA_PVE,
            user_id,
            body=pack_battle_result_avatar(
                0,
                max(0, profile.level - old_profile_level),
                DEFAULT_BATTLE_REWARD_EXP,
                profile.experience,
            )
            + pack_battle_result_role_rewards(role_skill_rewards),
        )
        for pet in rewarded_pets:
            response += pack_packet(
                CMD_BATTLE_OVER_DATA_PVE,
                user_id,
                body=pack_battle_result_avatar(
                    pet.pet_id,
                    max(0, pet.level - old_pet_levels.get(pet.pet_id, pet.level)),
                    DEFAULT_BATTLE_REWARD_EXP,
                    pet.experience,
                ),
            )
        response += pack_packet(
            CMD_BATTLE_OVER_NOTICE,
            user_id,
            body=pack_battle_over_notice(
                profile,
                result=BATTLE_RESULT_WIN,
                task_infos=task_infos,
            ),
        )
        response += self.pack_role_walk_ready(user_id, profile.map_id)
        return response

    def apply_battle_role_skill_rewards(
        self,
        user_id: int,
        skill_counts: Dict[int, int],
    ) -> Tuple[BattleRoleSkillReward, ...]:
        rewards: List[BattleRoleSkillReward] = []
        for skill_id in sorted(skill_counts):
            reward_exp = DEFAULT_BATTLE_SKILL_REWARD_EXP * max(0, skill_counts[skill_id])
            if reward_exp <= 0:
                continue
            skill = self.add_battle_role_skill_experience(
                user_id,
                skill_id,
                reward_exp,
            )
            if skill is not None:
                rewards.append(BattleRoleSkillReward(skill=skill, experience=reward_exp))
        return tuple(rewards)

    def add_battle_role_skill_experience(
        self,
        user_id: int,
        skill_id: int,
        experience: int,
    ) -> Optional[RoleSkill]:
        skills = self.get_role_skills(user_id)
        skill = skills.get(skill_id)
        if skill is None or skill_id <= 0 or experience <= 0:
            return None
        profile = self.get_role_profile(user_id)
        max_level = role_skill_max_level(profile, skill.skill_id)
        skill.experience = min(
            max_role_skill_experience(skill.skill_id, max_level),
            max(0, skill.experience + experience),
        )
        skill.level = role_skill_level_for_experience(
            skill.skill_id,
            skill.experience,
            max_level,
        )
        self.db.save_role_skill(user_id, skill)
        return skill

    def pack_battle_start(self, battle_state: BattleState) -> bytes:
        challenger_count, challenger, accepter_count, accepter = self.pack_battle_sides(battle_state)
        return (
            struct.pack(
                ">IIIIIBB",
                DEFAULT_BATTLE_BGM_ID,
                0,
                protocol_uint(battle_state.battle_user_id),
                protocol_uint(battle_state.timestamp),
                protocol_uint(battle_state.user_id),
                0,
                0,
            )
            + struct.pack(">I", challenger_count)
            + challenger
            + struct.pack(">II", 0, accepter_count)
            + accepter
        )

    def pack_battle_round_sync_info(self, battle_state: BattleState) -> bytes:
        challenger_count, challenger, accepter_count, accepter = self.pack_battle_sides(battle_state)
        return (
            struct.pack(
                ">IIIBB",
                protocol_uint(battle_state.timestamp),
                protocol_uint(battle_state.battle_user_id),
                protocol_uint(battle_state.user_id),
                0,
                0,
            )
            + struct.pack(">I", challenger_count)
            + challenger
            + struct.pack(">II", 0, accepter_count)
            + accepter
        )

    def pack_battle_sides(self, battle_state: BattleState) -> Tuple[int, bytes, int, bytes]:
        challenger_parts: List[bytes] = []
        active_pet = self.get_battle_active_pet(battle_state.user_id)
        assist_pets = self.get_assist_battle_pets(battle_state.user_id, active_pet.pet_id if active_pet else 0)
        if len(assist_pets) >= 1:
            challenger_parts.append(
                pack_pet_battle_avatar(
                    battle_state.user_id,
                    assist_pets[0],
                    pos_idx=BATTLE_POS_FRONT_RIGHT,
                    pet_state=PET_STATUS_ASSIST,
                )
            )
        if active_pet is not None:
            challenger_parts.append(
                pack_pet_battle_avatar(
                    battle_state.user_id,
                    active_pet,
                    pos_idx=BATTLE_POS_FRONT_CENTER,
                    pet_state=PET_STATUS_BATTLE,
                )
            )
        if len(assist_pets) >= 2:
            challenger_parts.append(
                pack_pet_battle_avatar(
                    battle_state.user_id,
                    assist_pets[1],
                    pos_idx=BATTLE_POS_FRONT_LEFT,
                    pet_state=PET_STATUS_ASSIST,
                )
            )
        challenger_parts.append(
            self.pack_role_battle_avatar(
                battle_state.user_id,
                pos_idx=BATTLE_POS_BACK_CENTER,
            )
        )
        accepter_parts: List[bytes] = []
        for monster in battle_state.monsters or create_battle_monsters(battle_state.monster_type_id, 1):
            accepter_parts.append(
                pack_monster_battle_avatar(
                    monster.type_id,
                    level=monster.level,
                    hp=max(0, monster.hp),
                    hp_max=monster.hp_max,
                    mp=max(0, monster.mp),
                    mp_max=monster.mp_max,
                    nick=monster.nick,
                    pet_id=monster.pet_id,
                    pos_idx=monster.pos_idx,
                )
            )
        return len(challenger_parts), b"".join(challenger_parts), len(accepter_parts), b"".join(accepter_parts)

    def get_assist_battle_pets(self, user_id: int, active_pet_id: int = 0) -> Tuple[PetInfo, ...]:
        pets = [
            pet for pet in self.get_bag_pets(user_id)
            if pet.status == PET_STATUS_ASSIST and pet.pet_id != active_pet_id
        ]
        return tuple(sorted(pets, key=lambda item: item.pet_id)[:2])

    def pack_battle_round_act_notice(self, user_id: int, pet_id: int) -> bytes:
        return pack_packet(
            CMD_BATTLE_ROUND_ACT_NOTICE,
            user_id,
            body=struct.pack(">II", protocol_uint(user_id), protocol_uint(pet_id)),
        )

    def pack_role_battle_avatar(self, user_id: int, pos_idx: int = 0) -> bytes:
        profile = self.get_role_profile(user_id)
        bonus = collect_person_stat_bonus(
            profile,
            self.get_dressed_equips(user_id),
            include_equips=True,
        )
        hp_max = profile.max_health + bonus.hp_max
        mp_max = profile.max_mana + bonus.mp_max
        skills = tuple(sorted(self.get_role_skills(user_id).values(), key=lambda item: item.skill_id))
        if not skills:
            skills = (RoleSkill(skill_id=BATTLE_ROLE_BASE_SKILL_ID),)
        equips = self.get_dressed_equips(user_id)
        body = pack_battle_avatar_header(
            user_id=profile.user_id,
            pet_id=0,
            pet_type_id=0,
            pos_idx=pos_idx,
            nick=profile.nick,
            vip_level=profile.vip_level,
            color=profile.color,
            level=profile.level,
            hp=profile.health + bonus.hp_max,
            hp_max=hp_max,
            mp=profile.mana + bonus.mp_max,
            mp_max=mp_max,
            health_level=profile.injured_level,
            change_body_id=profile.change_body_id,
            pet_state=0,
            race=profile.race,
            can_catch=False,
            earth=profile.earth + bonus.earth,
            water=profile.water + bonus.water,
            fire=profile.fire + bonus.fire,
            wind=profile.wind + bonus.wind,
            profession=profile.profession,
        )
        body += struct.pack(">b", min(len(equips), 127))
        for equip in equips[:127]:
            body += pack_cloth_info(equip)
        body += struct.pack(">b", min(len(skills), 127))
        for skill in skills[:127]:
            body += pack_battle_avatar_skill(
                skill.skill_id,
                skill.level,
                skill.level,
            )
        return body

    def handle_cut_map_server(self, packet: Packet) -> bytes:
        # GetCutMapServerProtocol: 16-byte ip, int16 port, 16-byte session.
        body = fixed_bytes(self.servers[0].ip, 16)
        body += struct.pack(">h", self.servers[0].port)
        body += self.sessions.get(packet.user_id, b"\x00" * 16)[:16].ljust(16, b"\x00")
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_vip_get_session(self, packet: Packet) -> bytes:
        # GetVipSessionProtocol reads request type back, then a 32-byte string.
        request_type = read_uint(packet.body, 0, 0)
        game_type = read_uint(packet.body, 4, 0)
        session = self.sessions.get(packet.user_id)
        if session is None:
            session = secrets.token_bytes(16)
            self.sessions[packet.user_id] = session
        session_text = session.hex()
        body = struct.pack(">I", request_type)
        body += fixed_bytes(session_text, 32)
        logging.info(
            "vip session user=%s type=%s game_type=%s session=%s",
            packet.user_id,
            request_type,
            game_type,
            session_text,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_walk(self, packet: Packet) -> bytes:
        # WalkModule sends startX:int16, startY:int16, endX:uint, endY:uint,
        # step:int16, direction:uint, type:uint, reserved:int16, timer:uint.
        pos_x, pos_y, consumed_step, direction, walk_type = parse_walk_request(packet.body)
        profile = self.get_role_profile(packet.user_id)
        if not is_valid_map_position(pos_x, pos_y):
            logging.warning(
                "invalid walk position user=%s map=%s pos=%s,%s body=%s",
                packet.user_id,
                profile.map_id,
                pos_x,
                pos_y,
                packet.body.hex(),
            )
            pos_x, pos_y = profile.pos_x, profile.pos_y
        profile.pos_x = pos_x
        profile.pos_y = pos_y
        profile.direction = protocol_byte(direction)
        self.db.save_role_profile(profile)
        remaining_step = self.consume_person_walk_step(
            packet.user_id,
            profile.map_id,
            consumed_step,
        )
        body = struct.pack(
            ">IIIHII",
            packet.user_id,
            pos_x,
            pos_y,
            max(0, min(remaining_step, 0xFFFF)),
            direction,
            walk_type,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_reset_walk_info(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        step_count = self.reset_person_walk_step(packet.user_id, profile.map_id)
        body = pack_reset_role_walk(
            step_count,
            profile.pos_x,
            profile.pos_y,
            profile.pos_x,
            profile.pos_y,
        )
        logging.info(
            "reset walk user=%s map=%s step=%s pos=%s,%s",
            packet.user_id,
            profile.map_id,
            step_count,
            profile.pos_x,
            profile.pos_y,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def reset_person_walk_step(self, user_id: int, map_id: int) -> int:
        step_count = choose_map_random_walk_step(map_id)
        if step_count <= 0:
            self.walk_step_counts.pop(user_id, None)
            return 0
        self.walk_step_counts[user_id] = step_count
        return step_count

    def consume_person_walk_step(self, user_id: int, map_id: int, consumed_step: int) -> int:
        if get_map_monster_type(map_id) != MAP_MONSTER_TYPE_UNVISIBLE_MONSTER:
            self.walk_step_counts.pop(user_id, None)
            return max(0, consumed_step)

        current_step = self.walk_step_counts.get(user_id)
        if current_step is None:
            current_step = self.reset_person_walk_step(user_id, map_id)
        remaining_step = max(0, current_step - max(0, consumed_step))
        self.walk_step_counts[user_id] = remaining_step
        logging.debug(
            "walk step user=%s map=%s consumed=%s remaining=%s",
            user_id,
            map_id,
            consumed_step,
            remaining_step,
        )
        return remaining_step

    def ensure_role_normal_status_free(self, user_id: int) -> bool:
        profile = self.get_role_profile(user_id)
        if profile.status == PERSON_NORMAL_STATUS_FREE:
            return False
        profile.status = PERSON_NORMAL_STATUS_FREE
        self.db.save_role_profile(profile)
        logging.info("person status normalized user=%s status=%s", user_id, profile.status)
        return True

    def pack_role_walk_ready(self, user_id: int, map_id: int) -> bytes:
        step_count = self.reset_person_walk_step(user_id, map_id)
        response = self.pack_person_status_change_notice(
            user_id,
            PERSON_STATUS_TYPE_NORMAL,
            PERSON_NORMAL_STATUS_FREE,
        )
        if step_count <= 0:
            return response
        return (
            response
            + self.pack_reset_person_walk(user_id, step_count)
            + self.pack_person_walk_step(user_id, map_id, step_count=step_count)
        )

    def pack_reset_person_walk(self, user_id: int, step_count: int) -> bytes:
        profile = self.get_role_profile(user_id)
        return pack_packet(
            CMD_RESET_WALK_INFO,
            user_id,
            body=pack_reset_role_walk(
                step_count,
                profile.pos_x,
                profile.pos_y,
                profile.pos_x,
                profile.pos_y,
            ),
        )

    def pack_person_walk_step(
        self,
        user_id: int,
        map_id: int,
        step_count: Optional[int] = None,
    ) -> bytes:
        if step_count is None:
            step_count = self.reset_person_walk_step(user_id, map_id)
        if step_count <= 0:
            return b""
        logging.info("set walk step user=%s map=%s step=%s", user_id, map_id, step_count)
        return pack_packet(
            CMD_PERSON_SET_WALK_STEP,
            user_id,
            body=pack_person_set_walk_step(step_count),
        )

    def pack_person_status_change_notice(self, user_id: int, status_type: int, status: int) -> bytes:
        profile = self.get_role_profile(user_id)
        if status_type == PERSON_STATUS_TYPE_TEAM:
            profile.team_status = status
        elif status_type == PERSON_STATUS_TYPE_PK:
            profile.pk_status = status
        else:
            profile.status = status
        self.db.save_role_profile(profile)
        logging.info(
            "person status user=%s type=%s status=%s",
            user_id,
            status_type,
            status,
        )
        return pack_packet(
            CMD_PERSON_STATUS_CHANGE_NOTICE,
            user_id,
            body=pack_person_status_change(user_id, status_type, status),
        )

    def handle_set_role_flag(self, packet: Packet) -> bytes:
        flag_name = read_uint(packet.body, 0, 0)
        flag_value = read_uint(packet.body, 4, 0)
        profile = self.get_role_profile(packet.user_id)
        bit_index = flag_name
        if bit_index < 32:
            bit = 1 << bit_index
            if flag_value:
                profile.flag |= bit
            else:
                profile.flag &= ~bit
        elif bit_index < 64:
            bit = 1 << (bit_index - 32)
            if flag_value:
                profile.flag2 |= bit
            else:
                profile.flag2 &= ~bit
        else:
            logging.warning(
                "ignore invalid role flag user=%s flag=%s value=%s",
                packet.user_id,
                flag_name,
                flag_value,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        self.db.save_role_profile(profile)
        logging.info(
            "set role flag user=%s flag=%s value=%s role_flag=%s role_flag2=%s dress_mode=%s",
            packet.user_id,
            flag_name,
            flag_value,
            profile.flag,
            profile.flag2,
            1 if profile.flag & ROLE_FLAG_DRESS_MODE else 0,
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_init_user_info(self, packet: Packet) -> bytes:
        color = read_uint(packet.body, 0, 0xFFFFFF)
        stone_id = read_uint(packet.body, 4, 0)
        nick = read_protocol_string(packet.body, 8, 16)
        profession = read_uint(packet.body, 24, DEFAULT_PROFESSION)
        if profession <= 0:
            profession = DEFAULT_PROFESSION

        profile = self.get_role_profile(packet.user_id)
        if nick:
            profile.nick = nick
        profile.color = protocol_uint(color, 0xFFFFFF)
        profile.profession = protocol_ubyte(profession, DEFAULT_PROFESSION)
        profile.flag |= ROLE_FLAG_CREATE
        self.apply_profession_title(profile)
        if profile.map_id == CREATE_ROLE_MAP_ID:
            profile.pos_x = CREATE_ROLE_POS_X
            profile.pos_y = CREATE_ROLE_POS_Y
        reset_create_stone_attribute(profile)
        normalize_role_progress(profile)
        self.db.save_role_profile(profile)
        stone_granted = self.grant_create_stone_item(packet.user_id, stone_id)
        initial_clothes = self.grant_initial_profession_clothes(
            packet.user_id,
            profile.profession,
        )

        self.created_users[packet.user_id] = True
        self.db.save_user_created(packet.user_id, True)
        self.complete_initial_task(packet.user_id)

        logging.info(
            "init user info user=%s nick=%s color=%s stone=%s stone_granted=%s profession=%s initial_clothes=%s",
            packet.user_id,
            profile.nick,
            profile.color,
            stone_id,
            stone_granted,
            profile.profession,
            initial_clothes,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=pack_init_user_info(profile),
        ) + pack_packet(
            CMD_TITLE_EQUIP,
            packet.user_id,
            body=pack_honor_change(profile),
        )

    def handle_check_string(self, packet: Packet) -> bytes:
        text = read_protocol_string(packet.body, 0, len(packet.body))
        logging.info(
            "check string user=%s text=%r body=%s",
            packet.user_id,
            text,
            packet.body.hex(),
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_career_reselected(self, packet: Packet) -> bytes:
        if len(packet.body) >= 4:
            profession = read_uint(packet.body, 0, 0)
        elif packet.body:
            profession = packet.body[0]
        else:
            profession = DEFAULT_PROFESSION
        if profession <= 0:
            profession = DEFAULT_PROFESSION

        profile = self.get_role_profile(packet.user_id)
        profile.profession = protocol_ubyte(profession, DEFAULT_PROFESSION)
        self.apply_profession_title(profile)
        self.db.save_role_profile(profile)
        logging.info(
            "career selected user=%s profession=%s body=%s",
            packet.user_id,
            profile.profession,
            packet.body.hex(),
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_change_nick_name(self, packet: Packet) -> bytes:
        nick = read_fixed_string(packet.body, 0, 16)
        if not nick:
            logging.warning(
                "invalid role nick change user=%s body=%s",
                packet.user_id,
                packet.body.hex(),
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        profile = self.get_role_profile(packet.user_id)
        profile.nick = nick[:16]
        self.db.save_role_profile(profile)
        logging.info("role nick user=%s nick=%s", packet.user_id, profile.nick)
        return pack_packet(packet.cmd, packet.user_id)

    def handle_person_status_change(self, packet: Packet) -> bytes:
        status_type = read_uint(packet.body, 0, 0)
        status = read_uint(packet.body, 4, 0)
        profile = self.get_role_profile(packet.user_id)
        if status_type == PERSON_STATUS_TYPE_TEAM:
            profile.team_status = status
        elif status_type == PERSON_STATUS_TYPE_PK:
            profile.pk_status = status
        else:
            profile.status = status
        self.db.save_role_profile(profile)
        body = pack_person_status_change(packet.user_id, status_type, status)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_set_not_add_point(self, packet: Packet) -> bytes:
        # SET_NOT_ADD_POINT is registered as LoadAwardProtocol on the client:
        # uint count, followed by count pairs of uint itemID and uint num.
        logging.info("set not add point user=%s", packet.user_id)
        return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))

    def handle_allocate_attrpoints(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        requests = parse_attr_point_request(packet.body)
        applied = apply_attr_point_increments(profile, requests)
        self.db.save_role_profile(profile)
        logging.info(
            "allocate attr user=%s request=%s applied=%s remaining=%s",
            packet.user_id,
            requests,
            tuple(applied),
            profile.remaining_points,
        )
        return pack_packet(packet.cmd, packet.user_id, body=pack_role_attr_points(profile))

    def handle_auto_allocate_attrpoints(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        applied = apply_attr_point_increments(
            profile,
            get_auto_attr_point_increments(profile.remaining_points),
        )
        self.db.save_role_profile(profile)
        logging.info(
            "auto allocate attr user=%s applied=%s remaining=%s",
            packet.user_id,
            applied,
            profile.remaining_points,
        )
        return pack_packet(packet.cmd, packet.user_id, body=pack_auto_attr_points(profile))

    def handle_reset_attr_point(self, packet: Packet) -> bytes:
        host_id = read_uint(packet.body, 0, 0)
        item_id = read_uint(packet.body, 4, 0)
        if host_id != 0:
            pet = self.get_pets(packet.user_id).get(host_id)
            if pet is None:
                logging.warning(
                    "unknown pet bag attr reset user=%s pet=%s item=%s",
                    packet.user_id,
                    host_id,
                    item_id,
                )
                return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
            restored = reset_pet_attr_points(pet)
            self.db.save_pet(packet.user_id, pet)
            consumed = self.consume_item(packet.user_id, item_id, 1)
            body = pack_reset_attr_point_response(
                pet.pet_id,
                pet.attr_point_remain,
                pet.hp,
                pet.mp,
                pet.hp_max,
                pet.mp_max,
            )
            logging.info(
                "reset pet attr via bag user=%s pet=%s item=%s consumed=%s restored=%s",
                packet.user_id,
                pet.pet_id,
                item_id,
                consumed,
                restored,
            )
            return pack_packet(packet.cmd, packet.user_id, body=body)

        profile = self.get_role_profile(packet.user_id)
        reset_role_attr_points(profile)
        self.db.save_role_profile(profile)
        consumed = self.consume_item(packet.user_id, item_id, 1)
        dressed = self.get_dressed_equips(packet.user_id)
        bonus = collect_person_stat_bonus(profile, dressed, include_equips=True)
        body = pack_reset_attr_point_response(
            0,
            profile.remaining_points,
            profile.health + bonus.hp_max,
            profile.mana + bonus.mp_max,
            profile.max_health + bonus.hp_max,
            profile.max_mana + bonus.mp_max,
        )
        logging.info(
            "reset role attr user=%s item=%s consumed=%s remaining=%s",
            packet.user_id,
            item_id,
            consumed,
            profile.remaining_points,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_pet_reset_attr_point(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        item_id = read_uint(packet.body, 4, 0)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None:
            logging.warning(
                "unknown pet attr reset user=%s pet=%s item=%s",
                packet.user_id,
                pet_id,
                item_id,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        restored = reset_pet_attr_points(pet)
        self.db.save_pet(packet.user_id, pet)
        consumed = self.consume_item(packet.user_id, item_id, 1)
        logging.info(
            "reset pet attr user=%s pet=%s item=%s consumed=%s restored=%s",
            packet.user_id,
            pet.pet_id,
            item_id,
            consumed,
            restored,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=self.pack_pet_info_for_user(packet.user_id, pet),
        )

    def handle_person_pet_reset_attribute(self, packet: Packet) -> bytes:
        target_id = read_uint(packet.body, 0, 0)
        if target_id == 0:
            profile = self.get_role_profile(packet.user_id)
            reset_role_attr_points(profile)
            self.db.save_role_profile(profile)
            logging.info("reset role attr via dialog user=%s", packet.user_id)
            return pack_packet(packet.cmd, packet.user_id)

        pet = self.get_pets(packet.user_id).get(target_id)
        if pet is None:
            logging.warning(
                "unknown pet dialog attr reset user=%s pet=%s",
                packet.user_id,
                target_id,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        restored = reset_pet_attr_points(pet)
        self.db.save_pet(packet.user_id, pet)
        logging.info(
            "reset pet attr via dialog user=%s pet=%s restored=%s",
            packet.user_id,
            pet.pet_id,
            restored,
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_set_pet_attribute_flag(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        flag_name = read_uint(packet.body, 4, 0)
        flag_value = read_uint(packet.body, 8, 0)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None or flag_name >= 32:
            logging.warning(
                "invalid pet attribute flag user=%s pet=%s flag=%s value=%s",
                packet.user_id,
                pet_id,
                flag_name,
                flag_value,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        bit = pet_attribute_flag_bits(flag_name)
        if flag_value:
            pet.flag |= bit
        else:
            pet.flag &= ~bit
        self.db.save_pet(packet.user_id, pet)
        logging.info(
            "set pet attribute flag user=%s pet=%s flag=%s value=%s pet_flag=%s",
            packet.user_id,
            pet.pet_id,
            flag_name,
            flag_value,
            pet.flag,
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_get_more_userinfo(self, packet: Packet) -> bytes:
        requested_user_id = read_uint(packet.body, 0, packet.user_id) or packet.user_id
        profile = self.get_role_profile(requested_user_id)
        dressed = self.get_dressed_equips(requested_user_id)
        body = pack_more_person_info(
            profile,
            dressed,
        )
        logging.info(
            "more userinfo user=%s requested=%s dressed=%s",
            packet.user_id,
            requested_user_id,
            len(dressed),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_title_list_request(self, packet: Packet) -> bytes:
        titles = sorted(self.get_user_titles(packet.user_id))
        body = struct.pack(">I", len(titles))
        for honor_id in titles:
            body += struct.pack(">I", honor_id)
        logging.info("title list user=%s count=%s titles=%s", packet.user_id, len(titles), titles)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_item_list(self, packet: Packet) -> bytes:
        stacks = list(self.get_item_stacks(packet.user_id).values())
        body = struct.pack(">I", len(stacks))
        for stack in stacks:
            body += pack_item_stack(stack)
        logging.info("item list user=%s count=%s", packet.user_id, len(stacks))
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_equip(self, packet: Packet) -> bytes:
        equips = self.get_bag_equips(packet.user_id)
        body = struct.pack(">I", len(equips))
        for equip in equips:
            body += pack_equip_item(equip)
        logging.info(
            "equip bag list user=%s count=%s total=%s",
            packet.user_id,
            len(equips),
            len(self.get_equips(packet.user_id)),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_dressed_cloth(self, packet: Packet) -> bytes:
        equips = self.get_dressed_equips(packet.user_id)
        body = struct.pack(">I", len(equips))
        for equip in equips:
            body += pack_equip_item(equip)
        logging.info(
            "dressed cloth user=%s mode=%s count=%s",
            packet.user_id,
            "fashion" if self.is_dress_mode(packet.user_id) else "equip",
            len(equips),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_pet_getlist(self, packet: Packet) -> bytes:
        pets = self.get_bag_pets(packet.user_id)
        body = struct.pack(">I", len(pets))
        for pet in pets:
            body += self.pack_pet_info_for_user(packet.user_id, pet)
        logging.info("pet list user=%s count=%s", packet.user_id, len(pets))
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_pet_getinfo(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 1)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None:
            logging.warning("unknown pet info request user=%s pet=%s", packet.user_id, pet_id)
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=self.pack_pet_info_for_user(packet.user_id, pet),
        )

    def handle_pet_follow(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        profile = self.get_role_profile(packet.user_id)
        pet: Optional[PetInfo] = None
        if pet_id:
            pet = self.get_pets(packet.user_id).get(pet_id)
            if pet is None or pet.status == PET_STATUS_DEPOT:
                logging.warning(
                    "invalid pet follow user=%s pet=%s",
                    packet.user_id,
                    pet_id,
                )
                return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
            profile.follow_pet_id = pet.pet_id
        else:
            profile.follow_pet_id = 0
        self.db.save_role_profile(profile)
        body = pack_pet_follow_response(packet.user_id, pet)
        logging.info(
            "pet follow user=%s pet=%s",
            packet.user_id,
            profile.follow_pet_id,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_pet_list_change_flag(self, packet: Packet) -> bytes:
        pets = self.get_pets(packet.user_id)
        parsed = parse_pet_list_change_body(packet.body)
        logging.info(
            "pet list status request user=%s len=%s body=%s parsed=%s",
            packet.user_id,
            len(packet.body),
            packet.body.hex(),
            parsed,
        )
        if parsed is None:
            return self.handle_pet_change_flag(packet, default_status=None)

        assignments, replace_all = parsed
        for pet_id, status in assignments:
            pet = pets.get(pet_id)
            if pet is None or pet.status == PET_STATUS_DEPOT or status not in PET_BAG_STATUSES:
                logging.warning(
                    "invalid pet list status user=%s pet=%s status=%s body=%s",
                    packet.user_id,
                    pet_id,
                    status,
                    packet.body.hex(),
                )
                return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        assigned_statuses = {pet_id: status for pet_id, status in assignments}
        wait_status_pet_id = 0
        if replace_all:
            old_battle_pet_id = next(
                (
                    pet.pet_id
                    for pet in pets.values()
                    if pet.status == PET_STATUS_BATTLE
                    and assigned_statuses.get(pet.pet_id) != PET_STATUS_BATTLE
                ),
                0,
            )
            for pet in pets.values():
                if pet.status == PET_STATUS_DEPOT:
                    continue
                new_status = assigned_statuses.get(pet.pet_id, PET_STATUS_IDLE)
                if pet.status != new_status:
                    pet.status = new_status
                    self.db.save_pet(packet.user_id, pet)
            wait_status_pet_id = old_battle_pet_id
        else:
            for pet_id, status in assignments:
                pet = pets[pet_id]
                if status == PET_STATUS_BATTLE:
                    for other in pets.values():
                        if other.pet_id != pet.pet_id and other.status == PET_STATUS_BATTLE:
                            other.status = PET_STATUS_WAIT
                            wait_status_pet_id = other.pet_id
                            self.db.save_pet(packet.user_id, other)
                pet.status = status
                self.db.save_pet(packet.user_id, pet)

        current_pet_id = next(
            (
                pet.pet_id
                for pet in pets.values()
                if pet.status == PET_STATUS_BATTLE
            ),
            assignments[0][0] if assignments else 0,
        )
        body = struct.pack(">II", current_pet_id, wait_status_pet_id)
        logging.info(
            "pet list status user=%s current=%s wait_pet=%s assignments=%s replace_all=%s",
            packet.user_id,
            current_pet_id,
            wait_status_pet_id,
            assignments,
            replace_all,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_pet_change_flag(
        self, packet: Packet, default_status: Optional[int] = PET_STATUS_IDLE
    ) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        pets = self.get_pets(packet.user_id)
        pet = pets.get(pet_id)
        if pet is None:
            logging.warning(
                "invalid pet status change user=%s cmd=%s pet=%s body=%s",
                packet.user_id,
                packet.cmd,
                pet_id,
                packet.body.hex(),
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        if default_status is None and len(packet.body) < 8:
            status = PET_STATUS_WAIT if pet.status == PET_STATUS_BATTLE else PET_STATUS_BATTLE
        else:
            status = read_uint(
                packet.body,
                4,
                PET_STATUS_IDLE if default_status is None else default_status,
            )
        if status not in (
            PET_STATUS_DEPOT,
            PET_STATUS_IDLE,
            PET_STATUS_WAIT,
            PET_STATUS_BATTLE,
            PET_STATUS_ASSIST,
        ):
            logging.warning(
                "invalid pet status change user=%s cmd=%s pet=%s status=%s body=%s",
                packet.user_id,
                packet.cmd,
                pet_id,
                status,
                packet.body.hex(),
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        wait_status_pet_id = 0
        if status == PET_STATUS_BATTLE:
            for other in pets.values():
                if other.pet_id != pet.pet_id and other.status == PET_STATUS_BATTLE:
                    other.status = PET_STATUS_WAIT
                    wait_status_pet_id = other.pet_id
                    self.db.save_pet(packet.user_id, other)

        pet.status = status
        self.db.save_pet(packet.user_id, pet)
        body = struct.pack(">II", pet.pet_id, wait_status_pet_id)
        logging.info(
            "pet status user=%s cmd=%s pet=%s status=%s wait_pet=%s body=%s",
            packet.user_id,
            packet.cmd,
            pet.pet_id,
            status,
            wait_status_pet_id,
            packet.body.hex(),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_pet_change_nick(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        nick = read_fixed_string(packet.body, 4, 16)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None or not nick:
            logging.warning(
                "invalid pet nick change user=%s pet=%s nick=%r",
                packet.user_id,
                pet_id,
                nick,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        pet.nick = nick
        self.db.save_pet(packet.user_id, pet)
        logging.info("pet nick user=%s pet=%s nick=%s", packet.user_id, pet_id, nick)
        return pack_packet(packet.cmd, packet.user_id)

    def handle_storage_pet_list(self, packet: Packet) -> bytes:
        start_index = read_uint(packet.body, 0, 0)
        page_size = read_uint(packet.body, 4, 20) or 20
        depot_pets = sorted(
            (
                pet for pet in self.get_pets(packet.user_id).values()
                if pet.status == PET_STATUS_DEPOT
            ),
            key=lambda pet: pet.pet_id,
        )
        selected = depot_pets[start_index : start_index + page_size]
        body = struct.pack(">III", len(depot_pets), start_index, len(selected))
        for pet in selected:
            body += pack_pet_storehouse_info(pet)
        logging.info(
            "storage pet list user=%s total=%s start=%s count=%s",
            packet.user_id,
            len(depot_pets),
            start_index,
            len(selected),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_house_pet_count(self, packet: Packet) -> bytes:
        count = sum(
            1 for pet in self.get_pets(packet.user_id).values()
            if pet.status == PET_STATUS_DEPOT
        )
        return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", count))

    def handle_house_get_info(self, packet: Packet) -> bytes:
        target_user_id = read_uint(packet.body, 0, packet.user_id) or packet.user_id
        profile = self.get_role_profile(target_user_id)
        house_state = self.get_house_state(target_user_id)
        body = pack_house_get_info(profile, house_state)
        logging.info(
            "house info user=%s target=%s tree_exp=%s",
            packet.user_id,
            target_user_id,
            house_state.tree_exp,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_house_exp_change(self, packet: Packet) -> bytes:
        target_user_id = read_uint(packet.body, 0, packet.user_id) or packet.user_id
        house_state = self.get_house_state(target_user_id)
        body = pack_house_exp_change(target_user_id, house_state.tree_exp)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_exp_tree_status(self, packet: Packet) -> bytes:
        target_id = read_uint(packet.body, 0, 0)
        request_exp = max(0, read_uint(packet.body, 4, 0))
        if request_exp <= 0:
            logging.warning(
                "invalid exp tree request user=%s target=%s exp=%s",
                packet.user_id,
                target_id,
                request_exp,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        house_state = self.get_house_state(packet.user_id)
        if request_exp > house_state.tree_exp:
            logging.warning(
                "insufficient exp tree user=%s target=%s request=%s remain=%s",
                packet.user_id,
                target_id,
                request_exp,
                house_state.tree_exp,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        applied_exp = request_exp

        if target_id == 0:
            profile = self.apply_role_exp_tree(packet.user_id, applied_exp)
            body = pack_exp_tree_status(
                0,
                profile.level,
                profile.experience,
                profile.remaining_points,
                profile.health,
                profile.max_health,
                profile.mana,
                profile.max_mana,
            )
        else:
            pet = self.apply_pet_exp_tree(packet.user_id, target_id, applied_exp)
            if pet is None:
                logging.warning(
                    "unknown exp tree pet user=%s pet=%s exp=%s",
                    packet.user_id,
                    target_id,
                    applied_exp,
                )
                return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
            body = pack_exp_tree_status(
                pet.pet_id,
                pet.level,
                pet.experience,
                pet.attr_point_remain,
                pet.hp,
                pet.hp_max,
                pet.mp,
                pet.mp_max,
            )

        house_state.tree_exp -= applied_exp
        self.save_house_state(house_state)
        logging.info(
            "exp tree user=%s target=%s request=%s applied=%s remain=%s",
            packet.user_id,
            target_id,
            request_exp,
            applied_exp,
            house_state.tree_exp,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_do_pet_reincarnation(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None:
            logging.warning("unknown pet reincarnation user=%s pet=%s", packet.user_id, pet_id)
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200611)
        if pet.reincarnation_degree >= PET_REINCARNATION_MAX_DEGREE:
            logging.warning(
                "pet reincarnation max degree user=%s pet=%s degree=%s",
                packet.user_id,
                pet.pet_id,
                pet.reincarnation_degree,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200610)
        required_level = required_pet_reincarnation_level(pet.reincarnation_degree)
        role_skills = self.get_role_skills(packet.user_id)
        if not has_pet_reincarnation_skill(role_skills):
            logging.warning(
                "pet reincarnation missing role skill user=%s pet=%s skill=%s",
                packet.user_id,
                pet.pet_id,
                PET_REINCARNATION_ROLE_SKILL_ID,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200611)
        if not can_pet_reincarnate(role_skills, pet):
            logging.warning(
                "pet reincarnation level too low user=%s pet=%s level=%s required=%s",
                packet.user_id,
                pet.pet_id,
                pet.level,
                required_level,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200611)

        old_level = pet.level
        base_stats = pet_level_one_base_stats(pet)
        old_growth = max(0, int(pet.grow_value))
        if old_growth <= 0:
            old_growth = pet_growth_value_from_base_stats(base_stats)
        new_growth = pet_reincarnation_growth_after(old_growth)
        growth_bonus = pet_reincarnation_growth_bonus(old_growth)
        pet.level = 1
        pet.experience = 0
        pet.attr_point_remain = 0
        pet.attr_point_applied = 0
        set_pet_attr_point_allocations(pet, (0, 0, 0, 0, 0))
        base_stats = scale_pet_base_stats_to_total(base_stats, new_growth)
        set_pet_stats_from_base(pet, base_stats, grow_value=new_growth)
        pet.injury_lv = 0
        pet.reincarnation_degree = min(
            PET_REINCARNATION_MAX_DEGREE,
            pet.reincarnation_degree + 1,
        )
        pet.additional_growth += growth_bonus
        reset_pet_skills_for_reincarnation(pet)
        refresh_pet_derived_stats(pet)
        self.db.save_pet(packet.user_id, pet)
        logging.info(
            "pet reincarnation user=%s pet=%s old_level=%s degree=%s growth=%s->%s skills=%s",
            packet.user_id,
            pet.pet_id,
            old_level,
            pet.reincarnation_degree,
            old_growth,
            pet.grow_value,
            len(pet.skills),
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=self.pack_pet_info_for_user(packet.user_id, pet),
        )

    def handle_skill_getlist(self, packet: Packet) -> bytes:
        host_id = read_uint(packet.body, 0, 0)
        skills = self.get_role_skills(packet.user_id)
        skill_state = self.get_role_skill_state(packet.user_id)
        logging.info(
            "role skill list user=%s host=%s count=%s total_exp=%s",
            packet.user_id,
            host_id,
            len(skills),
            skill_state.skill_tree_exp,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=pack_role_skill_list(skills, skill_state.skill_tree_exp),
        )

    def handle_skill_add(self, packet: Packet) -> bytes:
        npc_id = read_uint(packet.body, 0, 0)
        skill_id = read_uint(packet.body, 4, 0)
        if skill_id <= 0:
            logging.warning(
                "invalid role skill add user=%s npc=%s skill=%s",
                packet.user_id,
                npc_id,
                skill_id,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        default_skill = role_study_skills().get(skill_id)
        level = default_skill.level if default_skill is not None else DEFAULT_ROLE_SKILL_LEVEL
        skill = self.set_role_skill(packet.user_id, skill_id, level)
        if skill is None:
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        profile = self.get_role_profile(packet.user_id)
        logging.info(
            "role skill add user=%s npc=%s skill=%s level=%s",
            packet.user_id,
            npc_id,
            skill.skill_id,
            skill.level,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=pack_role_skill_study(skill, profile, cost=0),
        )

    def handle_skill_del(self, packet: Packet) -> bytes:
        skill_id = read_uint(packet.body, 0, 0)
        if skill_id <= 0:
            logging.warning("invalid role skill del user=%s skill=%s", packet.user_id, skill_id)
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        self.delete_role_skill(packet.user_id, skill_id)
        logging.info("role skill del user=%s skill=%s", packet.user_id, skill_id)
        return pack_packet(packet.cmd, packet.user_id)

    def handle_battle_set_skill_level(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        skill_id = read_uint(packet.body, 4, 0)
        skill_level = read_uint(packet.body, 8, 0)
        if skill_id <= 0 or skill_level <= 0:
            logging.warning(
                "invalid battle skill level user=%s pet=%s skill=%s level=%s body=%s",
                packet.user_id,
                pet_id,
                skill_id,
                skill_level,
                packet.body.hex(),
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        if pet_id == 0:
            skill = self.get_role_skills(packet.user_id).get(skill_id)
            if skill is None or skill_level > skill.level:
                logging.warning(
                    "invalid role battle skill level user=%s skill=%s selected=%s learned=%s",
                    packet.user_id,
                    skill_id,
                    skill_level,
                    0 if skill is None else skill.level,
                )
                return pack_packet(packet.cmd, packet.user_id, result=0, error=1)
        else:
            learned_level = self.get_pet_battle_skill_level(
                packet.user_id,
                pet_id,
                skill_id,
            )
            if learned_level <= 0 or skill_level > learned_level:
                logging.warning(
                    "invalid pet battle skill level user=%s pet=%s skill=%s selected=%s learned=%s",
                    packet.user_id,
                    pet_id,
                    skill_id,
                    skill_level,
                    learned_level,
                )
                return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        logging.debug(
            "battle skill level user=%s pet=%s skill=%s level=%s",
            packet.user_id,
            pet_id,
            skill_id,
            skill_level,
        )
        battle_state = self.battle_states.get(packet.user_id)
        if battle_state is not None and not battle_state.completed:
            battle_state.selected_skill_by_pet_id[pet_id] = (skill_id, skill_level)
        return pack_packet(packet.cmd, packet.user_id)

    def handle_skill_exp_share(self, packet: Packet) -> bytes:
        skill_id = read_uint(packet.body, 0, 0)
        experience = read_uint(packet.body, 4, 0)
        skills = self.get_role_skills(packet.user_id)
        skill_state = self.get_role_skill_state(packet.user_id)
        if skill_id <= 0 or skill_id not in skills or experience <= 0:
            logging.warning(
                "invalid role skill exp share user=%s skill=%s exp=%s",
                packet.user_id,
                skill_id,
                experience,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200254)
        if skill_state.skill_tree_exp < experience:
            logging.warning(
                "role skill exp share not enough user=%s skill=%s exp=%s tree_exp=%s",
                packet.user_id,
                skill_id,
                experience,
                skill_state.skill_tree_exp,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200014)

        skill = self.add_role_skill_experience(packet.user_id, skill_id, experience)
        if skill is None:
            return pack_packet(packet.cmd, packet.user_id, result=0, error=200254)
        logging.info(
            "role skill exp share user=%s skill=%s add_exp=%s skill_level=%s skill_exp=%s tree_exp=%s",
            packet.user_id,
            skill.skill_id,
            experience,
            skill.level,
            skill.experience,
            skill_state.skill_tree_exp,
        )
        return pack_packet(packet.cmd, packet.user_id, body=pack_skill_exp_share(skill))

    def handle_skill_pet_add(self, packet: Packet) -> bytes:
        npc_id = read_uint(packet.body, 0, 0)
        pet_id = read_uint(packet.body, 4, 0)
        skill_id = read_uint(packet.body, 8, 0)
        skill_level = read_uint(packet.body, 12, 1)
        if skill_id <= 0:
            logging.warning(
                "invalid pet skill add user=%s npc=%s pet=%s skill=%s level=%s",
                packet.user_id,
                npc_id,
                pet_id,
                skill_id,
                skill_level,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        pets = self.get_pets(packet.user_id)
        pet = pets.get(pet_id)
        if pet is None:
            logging.warning(
                "unknown pet skill add user=%s npc=%s pet=%s skill=%s level=%s",
                packet.user_id,
                npc_id,
                pet_id,
                skill_id,
                skill_level,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        skill_level = max(1, min(skill_level, 255))
        skills = [
            skill for skill in pet.skills
            if skill.skill_id != skill_id
        ]
        skills.append(
            stored_pet_skill_for_context(
                pet,
                skill_id,
                skill_level,
                0,
            )
        )
        pet.skills = tuple(skills)
        self.db.save_pet(packet.user_id, pet)

        profile = self.get_role_profile(packet.user_id)
        body = struct.pack(
            ">IIBII",
            protocol_uint(pet.pet_id),
            protocol_uint(skill_id),
            protocol_ubyte(skill_level, 1),
            protocol_uint(profile.xiaomee),
            0,
        )
        logging.info(
            "pet skill add user=%s npc=%s pet=%s skill=%s level=%s",
            packet.user_id,
            npc_id,
            pet.pet_id,
            skill_id,
            skill_level,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_auto_pet_allocate_attrpoints(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None:
            logging.warning("unknown pet auto attr user=%s pet=%s", packet.user_id, pet_id)
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        applied = apply_pet_auto_attr_points(pet)
        self.db.save_pet(packet.user_id, pet)
        logging.info(
            "pet auto attr user=%s pet=%s applied=%s magic=%s remaining=%s",
            packet.user_id,
            pet.pet_id,
            applied,
            is_magic_pet_for_auto_attr(pet),
            pet.attr_point_remain,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=self.pack_pet_info_for_user(packet.user_id, pet),
        )

    def handle_pet_allocate_attrpoints(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None:
            logging.warning("unknown pet attr user=%s pet=%s", packet.user_id, pet_id)
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        requests = (
            read_ushort(packet.body, 4, 0),
            read_ushort(packet.body, 6, 0),
            read_ushort(packet.body, 8, 0),
            read_ushort(packet.body, 10, 0),
            read_ushort(packet.body, 12, 0),
        )
        applied = apply_pet_attr_point_increments(pet, requests)
        self.db.save_pet(packet.user_id, pet)
        logging.info(
            "pet attr user=%s pet=%s request=%s applied=%s remaining=%s",
            packet.user_id,
            pet.pet_id,
            requests,
            applied,
            pet.attr_point_remain,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=self.pack_pet_info_for_user(packet.user_id, pet),
        )

    def handle_skill_pet_del(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        skill_id = read_uint(packet.body, 4, 0)
        skill_level = read_uint(packet.body, 8, 1)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None or skill_id <= 0:
            logging.warning(
                "invalid pet skill del user=%s pet=%s skill=%s level=%s",
                packet.user_id,
                pet_id,
                skill_id,
                skill_level,
            )
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        pet.skills = tuple(
            skill for skill in pet.skills
            if skill.skill_id != skill_id
        )
        self.db.save_pet(packet.user_id, pet)
        logging.info(
            "pet skill del user=%s pet=%s skill=%s level=%s",
            packet.user_id,
            pet.pet_id,
            skill_id,
            skill_level,
        )
        return pack_packet(packet.cmd, packet.user_id)

    def handle_skill_unlock_pet(self, packet: Packet) -> bytes:
        pet_id = read_uint(packet.body, 0, 0)
        pet = self.get_pets(packet.user_id).get(pet_id)
        if pet is None:
            logging.warning("unknown pet skill unlock user=%s pet=%s", packet.user_id, pet_id)
            return pack_packet(packet.cmd, packet.user_id, result=0, error=1)

        pet.skills = tuple(
            stored_pet_skill_for_context(
                pet,
                skill.skill_id,
                skill.level,
                0,
            )
            for skill in pet.skills
        )
        self.db.save_pet(packet.user_id, pet)
        profile = self.get_role_profile(packet.user_id)
        body = struct.pack(">II", protocol_uint(pet.pet_id), protocol_uint(profile.xiaomee))
        logging.info("pet skill unlock user=%s pet=%s", packet.user_id, pet.pet_id)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_mall_money(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        body = struct.pack(">I", protocol_mall_money(profile.xiaomee))
        logging.info("mall money user=%s money=%s", packet.user_id, profile.xiaomee)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_mall_itemsinfo(self, packet: Packet) -> bytes:
        # MallItemsInfoProtocol reads: uint count, then repeated commodityId,
        # status:uint16, price:uint, vipPrice:uint, novipPrice:uint.
        # The MallModule currently asks per item through GET_MALL_ITEMINFO; this
        # keeps the older batched command valid if another panel calls it.
        logging.info("mall itemsinfo user=%s body=%s", packet.user_id, packet.body.hex())
        return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))

    def handle_get_mall_iteminfo(self, packet: Packet) -> bytes:
        commodity_id = read_uint(packet.body, 0, 0)
        mall_info = get_mall_item_info(commodity_id)
        body = pack_mall_item_info(commodity_id)
        logging.info(
            "mall iteminfo user=%s commodity=%s price=%s vip=%s type=%s category=%s",
            packet.user_id,
            commodity_id,
            mall_info.price,
            mall_info.vip_price,
            mall_info.item_type,
            mall_info.category,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_buy_mall_item(self, packet: Packet) -> bytes:
        # SecretConfirmPanel sends: 32-byte payment hash, uint commodityId,
        # ushort count. Older direct callers may send uint commodityId,
        # uint count. Support both layouts.
        if len(packet.body) >= 38:
            commodity_id = read_uint(packet.body, 32, 0)
            count = read_ushort(packet.body, 36, 1) or 1
        else:
            commodity_id = read_uint(packet.body, 0, 0)
            count = read_uint(packet.body, 4, 1) or 1
        mall_info = get_mall_item_info(commodity_id)
        item_ids = mall_info.item_ids or (commodity_id,)
        item_counts_per_buy = mall_info.item_counts or (1,) * len(item_ids)

        profile = self.get_role_profile(packet.user_id)
        used_money = mall_info.price * count
        current_money = protocol_mall_money(profile.xiaomee)
        surplus_money = max(0, current_money - used_money)
        profile.xiaomee = surplus_money // 100
        self.db.save_role_profile(profile)

        bought_item_counts = []
        response_item_counts = []
        for index, item_id in enumerate(item_ids):
            item_count_per_buy = max(1, item_counts_per_buy[index] if index < len(item_counts_per_buy) else 1)
            bought_item_count = item_count_per_buy * count
            response_item_counts.append((item_id, item_count_per_buy))
            bought_item_counts.append((item_id, bought_item_count))
            self.add_mall_item(packet.user_id, item_id, bought_item_count)

        body = struct.pack(">III", commodity_id, count, len(response_item_counts))
        for item_id, item_count in response_item_counts:
            body += struct.pack(">IB", item_id, protocol_byte(item_count, 1))
        body += struct.pack(">II", protocol_uint(used_money), protocol_uint(surplus_money))
        logging.info(
            "mall buy user=%s commodity=%s count=%s items=%s used=%s surplus=%s body=%s",
            packet.user_id,
            commodity_id,
            count,
            bought_item_counts,
            used_money,
            surplus_money,
            packet.body.hex(),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_change_cloth(self, packet: Packet) -> bytes:
        requested = parse_change_cloth_request(packet.body)
        requested_ids = {unique_id for unique_id, _good_id, _level in requested}
        equips = self.get_equips(packet.user_id)
        dress_mode = self.is_dress_mode(packet.user_id)

        for unique_id, good_id, level in requested:
            equip = equips.get(unique_id)
            if equip is None:
                equip = EquipItem(
                    unique_id=unique_id,
                    good_id=good_id,
                    grid_id=next_equip_grid_id(equips),
                    level=level or get_equip_stats(good_id, level).level,
                )
                equips[unique_id] = equip
            else:
                equip.good_id = good_id or equip.good_id
                equip.level = level or equip.level
            if dress_mode:
                equip.fashion_equipped = True
            else:
                equip.equipped = True
            self.db.save_equip(packet.user_id, equip)

        for equip in equips.values():
            should_equip = equip.unique_id in requested_ids
            if dress_mode and equip.fashion_equipped != should_equip:
                equip.fashion_equipped = should_equip
                self.db.save_equip(packet.user_id, equip)
            elif not dress_mode and equip.equipped != should_equip:
                equip.equipped = should_equip
                self.db.save_equip(packet.user_id, equip)

        dressed = self.get_dressed_equips(packet.user_id)
        profile = self.get_role_profile(packet.user_id)
        body = pack_change_cloth_notice(profile, dressed)
        logging.info(
            "change cloth user=%s mode=%s dressed=%s",
            packet.user_id,
            "fashion" if dress_mode else "equip",
            sorted(requested_ids),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_get_all_task_info(self, packet: Packet) -> bytes:
        states = self.get_task_states(packet.user_id)
        playing = [state for state in states.values() if not self.is_task_finished(state)]
        finished = [state for state in states.values() if self.is_task_finished(state)]
        body = struct.pack(">I", len(playing))
        for state in playing:
            body += pack_playing_task_info(state)
        body += struct.pack(">I", len(finished))
        for state in finished:
            body += pack_finished_task_info(state)
        logging.info(
            "task list user=%s playing=%s finished=%s",
            packet.user_id,
            len(playing),
            len(finished),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_submit_buffer_and_accept_task(self, packet: Packet) -> bytes:
        # Client sends: taskID:uint, task buffer bytes, dataID:uint.
        # SubmitTaskBufferAndAcceptTaskProtocol reads back:
        # taskID:uint, dataID:uint, nodeID:uint.
        task_id = read_uint(packet.body, 0, 0)
        buffer_data = read_task_buffer(packet.body, 4)
        data_id = read_uint(packet.body, len(packet.body) - 4, 0)
        state = self.upsert_task_state(
            packet.user_id,
            task_id,
            buffer_data=buffer_data,
            cur_node_id=0,
            reward_output_id=1,
        )
        logging.info(
            "task submit+accept task_id=%s data_id=%s node_id=%s",
            task_id,
            data_id,
            state.cur_node_id,
        )
        return pack_packet(
            packet.cmd,
            packet.user_id,
            body=struct.pack(">III", task_id, data_id, state.cur_node_id),
        )

    def handle_submit_buffer_and_node(self, packet: Packet) -> bytes:
        # Client sends: taskID, nodeID, nodeOutputSetID, buffer[128], dataID, isHalfOutput.
        task_id = read_uint(packet.body, 0, 0)
        node_id = read_uint(packet.body, 4, 0)
        node_output_set_id = read_uint(packet.body, 8, 0)
        buffer_data = read_task_buffer(packet.body, 12)
        data_id = read_uint(packet.body, 12 + TASK_BUFFER_LEN, 0)
        is_half_output = read_uint(packet.body, 16 + TASK_BUFFER_LEN, 0)
        self.upsert_task_state(
            packet.user_id,
            task_id,
            buffer_data=buffer_data,
            cur_node_id=node_id,
            reward_output_id=node_output_set_id or 1,
        )
        logging.info(
            "task submit+node task_id=%s node_id=%s output=%s data_id=%s half=%s",
            task_id,
            node_id,
            node_output_set_id,
            data_id,
            is_half_output,
        )
        body = struct.pack(
            ">IIIIII",
            task_id,
            data_id,
            node_id,
            node_output_set_id,
            0,
            is_half_output,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_submit_buffer(self, packet: Packet) -> bytes:
        # Client sends: taskID:uint, task buffer bytes, dataID:uint.
        task_id = read_uint(packet.body, 0, 0)
        buffer_data = read_task_buffer(packet.body, 4)
        data_id = read_uint(packet.body, len(packet.body) - 4, 0)
        self.upsert_task_state(
            packet.user_id,
            task_id,
            buffer_data=buffer_data,
            reward_output_id=1,
        )
        logging.info("task submit buffer task_id=%s data_id=%s", task_id, data_id)
        return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">II", task_id, data_id))

    def handle_get_server_buffer(self, packet: Packet) -> bytes:
        task_id = read_uint(packet.body, 0, 0)
        state = self.get_task_state(packet.user_id, task_id)
        task_buffer = normalize_task_buffer(state.buffer) if state is not None else b""
        body = struct.pack(
            ">IIIIIIIIIII",
            task_id,
            state.cur_node_id if state is not None else 0,
            0,
            0,
            0,
            read_task_buffer_monster_id(task_buffer),
            read_task_buffer_monster_count(task_buffer),
            read_task_buffer_monster_target_count(task_buffer),
            0,
            0,
            0,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_title_equip(self, packet: Packet) -> bytes:
        honor_id = read_uint(packet.body, 0, 0)
        if honor_id != 0 and honor_id not in self.get_user_titles(packet.user_id):
            self.add_user_title(packet.user_id, honor_id)
        self.set_current_title(packet.user_id, honor_id)
        profile = self.get_role_profile(packet.user_id)
        logging.info("title equip user=%s honor_id=%s", packet.user_id, honor_id)
        return pack_packet(packet.cmd, packet.user_id, body=pack_honor_change(profile))

    def get_task_state(self, user_id: int, task_id: int) -> Optional[TaskState]:
        return self.get_task_states(user_id).get(task_id)

    def get_task_states(self, user_id: int) -> Dict[int, TaskState]:
        if user_id not in self.task_states:
            self.task_states[user_id] = self.db.load_tasks(user_id)
            for state in self.task_states[user_id].values():
                self.reconcile_task_finish(user_id, state)
        return self.task_states[user_id]

    def upsert_task_state(
        self,
        user_id: int,
        task_id: int,
        *,
        buffer_data: Optional[bytes] = None,
        cur_node_id: Optional[int] = None,
        reward_output_id: int = 1,
    ) -> TaskState:
        user_tasks = self.get_task_states(user_id)
        state = user_tasks.get(task_id)
        if state is None:
            state = TaskState(task_id=task_id, opt_time=int(time.time()))
            user_tasks[task_id] = state

        if buffer_data is not None:
            state.buffer = normalize_task_buffer(buffer_data)
        if cur_node_id is not None:
            state.cur_node_id = cur_node_id
        state.opt_time = int(time.time())
        self.reconcile_task_finish(user_id, state)
        self.apply_task_reward(user_id, state, reward_output_id)
        self.db.save_task(user_id, state)
        return state

    def update_task_battle_progress(
        self,
        user_id: int,
        battle_group_id: int,
    ) -> Tuple[BattleResultTaskInfo, ...]:
        conditions = self.task_battle_conditions_by_battle_id.get(battle_group_id, ())
        if not conditions:
            return ()

        result_infos: List[BattleResultTaskInfo] = []
        user_tasks = self.get_task_states(user_id)
        for condition in conditions:
            state = user_tasks.get(condition.task_id)
            if state is None or self.is_task_finished(state):
                continue
            if not is_task_battle_condition_active(state, condition):
                continue

            current_count = read_task_buffer_monster_count(state.buffer)
            if read_task_buffer_monster_id(state.buffer) != battle_group_id:
                current_count = 0
            target_count = min(0xFF, max(1, condition.target_count))
            monster_count = min(target_count, max(0, current_count) + 1)
            buffer_data = set_task_buffer_monster_progress(
                state.buffer,
                battle_group_id,
                monster_count,
                target_count,
            )
            self.upsert_task_state(
                user_id,
                state.task_id,
                buffer_data=buffer_data,
                reward_output_id=1,
            )
            result_infos.append(
                BattleResultTaskInfo(
                    task_id=condition.task_id,
                    node_id=condition.node_id,
                    monster_type_id=battle_group_id,
                    monster_count=monster_count,
                    monster_target_count=target_count,
                )
            )
            logging.info(
                "task battle progress user=%s task_id=%s node_id=%s battle_id=%s count=%s/%s",
                user_id,
                condition.task_id,
                condition.node_id,
                battle_group_id,
                monster_count,
                target_count,
            )
        return tuple(result_infos)

    def complete_initial_task(self, user_id: int) -> TaskState:
        buffer_data = bytearray(b"\x00" * TASK_BUFFER_LEN)
        buffer_data[0] = INITIAL_TASK_END_NODE_ID
        state = self.upsert_task_state(
            user_id,
            INITIAL_TASK_ID,
            buffer_data=bytes(buffer_data),
            cur_node_id=INITIAL_TASK_END_NODE_ID,
        )
        if not self.is_task_finished(state):
            now = int(time.time())
            state.finish_count = max(1, state.finish_count)
            state.first_finish_time = now
            state.opt_time = now
            self.db.save_task(user_id, state)
        logging.info("initial task skipped user=%s", user_id)
        return state

    def is_task_finished(self, state: TaskState) -> bool:
        return state.first_finish_time > 0

    def get_spawn_point(self, user_id: int) -> Tuple[int, int, int]:
        if not self.created_users.get(user_id):
            return CREATE_ROLE_MAP_ID, CREATE_ROLE_POS_X, CREATE_ROLE_POS_Y
        task_state = self.get_task_state(user_id, INITIAL_TASK_ID)
        if task_state is not None and self.is_task_finished(task_state):
            return POST_TUTORIAL_MAP_ID, POST_TUTORIAL_POS_X, POST_TUTORIAL_POS_Y
        return INITIAL_MAP_ID, INITIAL_POS_X, INITIAL_POS_Y

    def get_role_profile(self, user_id: int) -> RoleProfile:
        if user_id not in self.role_profiles:
            profile = self.db.load_role_profile(user_id)
            if profile is None:
                map_id, pos_x, pos_y = self.get_spawn_point(user_id)
                honor_id = self.db.load_current_title(user_id) or DEFAULT_HONOR_ID
                profile = RoleProfile(
                    user_id=user_id,
                    nick=f"Hero{user_id % 10000}",
                    flag=DEFAULT_ROLE_FLAG,
                    profession=UNSELECTED_PROFESSION,
                    honor_id=honor_id,
                    reg_time=int(time.time()),
                    map_id=map_id,
                    pos_x=pos_x,
                    pos_y=pos_y,
                )
                normalize_role_progress(profile)
                normalize_role_runtime_status(profile)
                self.db.save_role_profile(profile)
            else:
                if profile.flag & ROLE_FLAG_CREATE and not self.created_users.get(user_id):
                    self.created_users[user_id] = True
                    self.db.save_user_created(user_id, True)
                changed = normalize_role_progress(profile)
                if normalize_role_runtime_status(profile):
                    changed = True
                if not is_valid_map_id(profile.map_id):
                    map_id, pos_x, pos_y = self.get_spawn_point(user_id)
                    logging.warning(
                        "repair invalid saved map user=%s old_map=%s new_map=%s pos=%s,%s",
                        user_id,
                        profile.map_id,
                        map_id,
                        pos_x,
                        pos_y,
                    )
                    profile.map_id = map_id
                    profile.map_type = 0
                    profile.pos_x = pos_x
                    profile.pos_y = pos_y
                    changed = True
                elif not is_valid_map_position(profile.pos_x, profile.pos_y):
                    pos_x, pos_y = get_map_default_position(profile.map_id)
                    logging.warning(
                        "repair invalid saved position user=%s map=%s old=%s,%s new=%s,%s",
                        user_id,
                        profile.map_id,
                        profile.pos_x,
                        profile.pos_y,
                        pos_x,
                        pos_y,
                    )
                    profile.pos_x = pos_x
                    profile.pos_y = pos_y
                    changed = True
                elif profile.map_id == CREATE_ROLE_MAP_ID and profile.pos_y < CREATE_ROLE_POS_Y:
                    logging.info(
                        "repair create map position user=%s old=%s,%s new=%s,%s",
                        user_id,
                        profile.pos_x,
                        profile.pos_y,
                        CREATE_ROLE_POS_X,
                        CREATE_ROLE_POS_Y,
                    )
                    profile.pos_x = CREATE_ROLE_POS_X
                    profile.pos_y = CREATE_ROLE_POS_Y
                    changed = True
                if (
                    profile.flag & ROLE_FLAG_CREATE
                    and self.reconcile_initial_titles(profile)
                ):
                    changed = True
                if changed:
                    self.db.save_role_profile(profile)
            self.role_profiles[user_id] = profile
        return self.role_profiles[user_id]

    def get_role_skills(self, user_id: int) -> Dict[int, RoleSkill]:
        if user_id not in self.role_skills:
            skills = self.db.load_role_skills(user_id)
            self.role_skills[user_id] = skills
        return self.role_skills[user_id]

    def pack_pet_info_for_user(self, user_id: int, pet: PetInfo) -> bytes:
        return pack_pet_info(
            pet,
            can_pet_reincarnate(self.get_role_skills(user_id), pet),
        )

    def get_role_skill_state(self, user_id: int) -> RoleSkillState:
        if user_id not in self.role_skill_states:
            self.role_skill_states[user_id] = self.db.load_role_skill_state(user_id)
        return self.role_skill_states[user_id]

    def set_role_skill(
        self,
        user_id: int,
        skill_id: int,
        level: int = DEFAULT_ROLE_SKILL_LEVEL,
        experience: int = DEFAULT_ROLE_SKILL_EXP,
    ) -> Optional[RoleSkill]:
        if skill_id <= 0:
            return None
        skills = self.get_role_skills(user_id)
        existing = skills.get(skill_id)
        if existing is not None:
            level = max(existing.level, level)
            experience = max(existing.experience, experience)
        skill = RoleSkill(
            skill_id=skill_id,
            level=max(1, min(level, 255)),
            experience=max(0, experience),
        )
        skills[skill_id] = skill
        self.db.save_role_skill(user_id, skill)
        return skill

    def delete_role_skill(self, user_id: int, skill_id: int) -> None:
        skills = self.get_role_skills(user_id)
        skills.pop(skill_id, None)
        self.db.delete_role_skill(user_id, skill_id)

    def add_role_skill_experience(
        self, user_id: int, skill_id: int, experience: int
    ) -> Optional[RoleSkill]:
        skills = self.get_role_skills(user_id)
        skill = skills.get(skill_id)
        if skill is None or skill_id <= 0 or experience <= 0:
            return None
        state = self.get_role_skill_state(user_id)
        if state.skill_tree_exp < experience:
            return None
        state.skill_tree_exp -= experience
        profile = self.get_role_profile(user_id)
        max_level = role_skill_max_level(profile, skill.skill_id)
        skill.experience = min(
            max_role_skill_experience(skill.skill_id, max_level),
            max(0, skill.experience + experience),
        )
        skill.level = role_skill_level_for_experience(
            skill.skill_id,
            skill.experience,
            max_level,
        )
        self.db.save_role_skill(user_id, skill)
        self.db.save_role_skill_state(state)
        return skill

    def sync_profile_position(
        self,
        user_id: int,
        map_id: int,
        pos_x: int,
        pos_y: int,
        map_type: Optional[int] = None,
    ) -> RoleProfile:
        profile = self.get_role_profile(user_id)
        if map_type is None:
            map_type = profile.map_type
        if not is_valid_map_id(map_id):
            fallback_map_id, pos_x, pos_y = self.get_spawn_point(user_id)
            logging.warning(
                "invalid sync map user=%s map=%s fallback=%s pos=%s,%s",
                user_id,
                map_id,
                fallback_map_id,
                pos_x,
                pos_y,
            )
            map_id = fallback_map_id
            map_type = 0
        if not is_valid_map_position(pos_x, pos_y):
            pos_x, pos_y = get_map_default_position(map_id)
        if (
            profile.map_id != map_id
            or profile.map_type != map_type
            or profile.pos_x != pos_x
            or profile.pos_y != pos_y
        ):
            profile.map_id = map_id
            profile.map_type = map_type
            profile.pos_x = pos_x
            profile.pos_y = pos_y
            self.db.save_role_profile(profile)
        return profile

    def reconcile_task_finish(self, user_id: int, state: TaskState) -> bool:
        if self.is_task_finished(state):
            return False
        end_nodes = self.task_end_nodes.get(state.task_id)
        if not end_nodes:
            return False
        last_finished_node_id = get_task_buffer_finished_node(state.buffer)
        if state.cur_node_id in end_nodes or last_finished_node_id in end_nodes:
            now = int(time.time())
            state.finish_count = max(1, state.finish_count)
            state.first_finish_time = now
            state.opt_time = now
            self.db.save_task(user_id, state)
            logging.info(
                "task completed user=%s task_id=%s node_id=%s buffer_node=%s",
                user_id,
                state.task_id,
                state.cur_node_id,
                last_finished_node_id,
            )
            return True
        return False

    def apply_task_reward(
        self,
        user_id: int,
        state: TaskState,
        reward_output_id: int = 1,
    ) -> None:
        rewards_by_node: List[Tuple[int, TaskReward]] = []
        for node_id in get_task_reward_candidate_node_ids(
            state,
            self.task_parent_nodes,
        ):
            reward = self.claim_task_reward(
                user_id,
                state.task_id,
                node_id,
                reward_output_id,
            )
            if reward is not None:
                rewards_by_node.append((node_id, reward))
        if not rewards_by_node:
            return
        reward_node_ids = tuple(node_id for node_id, _reward in rewards_by_node)
        reward = merge_claimed_task_rewards(
            tuple(reward for _node_id, reward in rewards_by_node)
        )

        if reward.role_exp > 0:
            self.apply_role_exp_tree(user_id, reward.role_exp)
        if reward.exp_tree > 0:
            house_state = self.get_house_state(user_id)
            house_state.tree_exp = min(
                0xFFFFFFFF,
                max(0, house_state.tree_exp) + reward.exp_tree,
            )
            self.save_house_state(house_state)
        if reward.skill_tree_exp > 0:
            skill_state = self.get_role_skill_state(user_id)
            skill_state.skill_tree_exp = min(
                0xFFFFFFFF,
                max(0, skill_state.skill_tree_exp) + reward.skill_tree_exp,
            )
            self.db.save_role_skill_state(skill_state)
        if reward.xiaomee > 0:
            profile = self.get_role_profile(user_id)
            profile.xiaomee = min(0xFFFFFFFF, max(0, profile.xiaomee) + reward.xiaomee)
            self.db.save_role_profile(profile)
        for item_id, count in reward.item_counts:
            self.add_stack_item(user_id, item_id, count)
        for item_id, count in reward.equip_counts:
            self.add_equip_item(user_id, item_id, count)
        for skill_id, level in reward.role_skill_levels:
            self.add_task_reward_role_skill(user_id, skill_id, level)
        for type_id, count in reward.pet_counts:
            self.add_task_reward_pets(user_id, type_id, count)
        for honor_id in reward.honor_ids:
            self.add_task_reward_honor(user_id, honor_id)
        logging.info(
            "task reward user=%s task_id=%s nodes=%s output=%s exp=%s exp_tree=%s skill_exp=%s xiaomee=%s items=%s equips=%s skills=%s pets=%s honors=%s applications=%s",
            user_id,
            state.task_id,
            reward_node_ids,
            reward_output_id,
            reward.role_exp,
            reward.exp_tree,
            reward.skill_tree_exp,
            reward.xiaomee,
            reward.item_counts,
            reward.equip_counts,
            reward.role_skill_levels,
            reward.pet_counts,
            reward.honor_ids,
            reward.application_flags,
        )

    def claim_task_reward(
        self,
        user_id: int,
        task_id: int,
        node_id: int,
        reward_output_id: int,
    ) -> Optional[TaskReward]:
        reward_parts: List[TaskReward] = []
        for output_id in (
            max(1, int(reward_output_id)),
            TASK_REWARD_ALWAYS_OUTPUT_ID,
        ):
            reward = self.task_rewards.get((task_id, node_id, output_id))
            if reward is not None and self.db.mark_task_reward_claimed(
                user_id,
                task_id,
                node_id,
                output_id,
            ):
                reward_parts.append(reward)
        if not reward_parts:
            return None
        return merge_claimed_task_rewards(tuple(reward_parts))

    def get_item_stacks(self, user_id: int) -> Dict[int, ItemStack]:
        if user_id not in self.item_stacks:
            stacks = self.db.load_item_stacks(user_id)
            self.item_stacks[user_id] = stacks
        return self.item_stacks[user_id]

    def add_equip_item(self, user_id: int, item_id: int, count: int) -> None:
        equips = self.get_equips(user_id)
        for _index in range(max(1, count)):
            unique_id = next_equip_unique_id(equips)
            equip = EquipItem(
                unique_id=unique_id,
                good_id=item_id,
                grid_id=next_equip_grid_id(equips),
                level=get_equip_stats(item_id).level,
            )
            equips[unique_id] = equip
            self.db.save_equip(user_id, equip)

    def add_stack_item(self, user_id: int, item_id: int, count: int) -> None:
        stacks = self.get_item_stacks(user_id)
        stack = stacks.get(item_id)
        if stack is None:
            stack = ItemStack(
                good_id=item_id,
                grid_id=next_item_grid_id(stacks),
                count=max(1, count),
            )
            stacks[item_id] = stack
        else:
            stack.count += max(1, count)
        self.db.save_item_stack(user_id, stack)

    def add_task_reward_role_skill(self, user_id: int, skill_id: int, level: int) -> None:
        default_skill = role_study_skills().get(skill_id)
        reward_level = max(DEFAULT_ROLE_SKILL_LEVEL, int(level))
        if default_skill is not None:
            reward_level = max(reward_level, default_skill.level)
        skill = self.set_role_skill(user_id, skill_id, reward_level)
        if skill is not None:
            logging.info(
                "task reward role skill user=%s skill=%s level=%s",
                user_id,
                skill.skill_id,
                skill.level,
            )

    def add_task_reward_pets(self, user_id: int, type_id: int, count: int) -> None:
        pets = self.get_pets(user_id)
        for _index in range(max(1, count)):
            pet = create_task_reward_pet(type_id, next_pet_id(pets))
            pets[pet.pet_id] = pet
            self.db.save_pet(user_id, pet)
            logging.info(
                "task reward pet user=%s pet_id=%s type=%s level=%s skills=%s",
                user_id,
                pet.pet_id,
                pet.type_id,
                pet.level,
                tuple(skill.skill_id for skill in pet.skills),
            )

    def add_task_reward_honor(self, user_id: int, honor_id: int) -> None:
        if honor_id <= 0:
            return
        self.add_user_title(user_id, honor_id)
        logging.info("task reward honor user=%s honor=%s", user_id, honor_id)

    def add_mall_item(self, user_id: int, item_id: int, count: int) -> None:
        if is_mall_equip_item(item_id):
            self.add_equip_item(user_id, item_id, count)
            return
        self.add_stack_item(user_id, item_id, count)

    def grant_create_stone_item(self, user_id: int, stone_id: int) -> bool:
        if stone_id not in CREATE_STONE_ITEM_IDS:
            return False
        equips = self.get_equips(user_id)
        if any(equip.good_id in CREATE_STONE_ITEM_IDS for equip in equips.values()):
            return False
        self.add_mall_item(user_id, stone_id, 1)
        return True

    def grant_initial_profession_clothes(
        self,
        user_id: int,
        profession: int,
    ) -> Tuple[int, ...]:
        initial_item_ids = get_profession_initial_clothes(profession)
        equip_parts = get_equip_part_map()
        item_ids = tuple(
            item_id for item_id in initial_item_ids
            if equip_parts.get(item_id) in INITIAL_CLOTH_EQUIP_PARTS
        )
        item_ids += tuple(
            item_id for item_id in PROFESSION_EXTRA_INITIAL_CLOTHES.get(profession, ())
            if item_id in initial_item_ids
        )
        if not item_ids:
            return ()
        equips = self.get_equips(user_id)
        existing_good_ids = {equip.good_id for equip in equips.values()}
        granted: List[int] = []
        for item_id in item_ids:
            if item_id in existing_good_ids:
                continue
            self.add_mall_item(user_id, item_id, 1)
            existing_good_ids.add(item_id)
            granted.append(item_id)
        return tuple(granted)

    def consume_item(self, user_id: int, item_id: int, count: int = 1) -> bool:
        if item_id <= 0 or count <= 0:
            return False
        stacks = self.get_item_stacks(user_id)
        stack = stacks.get(item_id)
        if stack is None or stack.count <= 0:
            return False
        stack.count = max(0, stack.count - count)
        self.db.save_item_stack(user_id, stack)
        return True

    def get_equips(self, user_id: int) -> Dict[int, EquipItem]:
        if user_id not in self.equip_items:
            self.equip_items[user_id] = self.db.load_equips(user_id)
        return self.equip_items[user_id]

    def is_dress_mode(self, user_id: int) -> bool:
        return bool(self.get_role_profile(user_id).flag & ROLE_FLAG_DRESS_MODE)

    def get_dressed_equips(self, user_id: int) -> Tuple[EquipItem, ...]:
        dress_mode = self.is_dress_mode(user_id)
        equips = self.get_equips(user_id).values()
        if dress_mode:
            return tuple(equip for equip in equips if equip.fashion_equipped)
        return tuple(equip for equip in equips if equip.equipped)

    def get_bag_equips(self, user_id: int) -> Tuple[EquipItem, ...]:
        equips = self.get_equips(user_id).values()
        return tuple(
            equip
            for equip in equips
            if not equip.equipped and not equip.fashion_equipped
        )

    def get_pets(self, user_id: int) -> Dict[int, PetInfo]:
        if user_id not in self.pet_infos:
            self.pet_infos[user_id] = self.db.load_pets(user_id)
            for pet in self.pet_infos[user_id].values():
                changed = normalize_pet_attr_point_pool(pet)
                if normalize_pet_skill_storage(pet):
                    changed = True
                if refresh_pet_runtime_stats(pet):
                    changed = True
                if changed:
                    self.db.save_pet(user_id, pet)
        return self.pet_infos[user_id]

    def get_bag_pets(self, user_id: int) -> Tuple[PetInfo, ...]:
        return tuple(
            pet for pet in self.get_pets(user_id).values()
            if pet.status != PET_STATUS_DEPOT
        )

    def get_battle_active_pet(self, user_id: int) -> Optional[PetInfo]:
        for pet in self.get_bag_pets(user_id):
            if pet.status == PET_STATUS_BATTLE:
                return pet
        return None

    def get_active_pet(self, user_id: int) -> Optional[PetInfo]:
        pets = self.get_bag_pets(user_id)
        for pet in pets:
            if pet.status == PET_STATUS_BATTLE:
                return pet
        for pet in pets:
            if pet.status in (PET_STATUS_WAIT, PET_STATUS_ASSIST, PET_STATUS_IDLE):
                return pet
        return None

    def get_follow_pet(self, user_id: int) -> Optional[PetInfo]:
        profile = self.get_role_profile(user_id)
        if not profile.follow_pet_id:
            return None
        pet = self.get_pets(user_id).get(profile.follow_pet_id)
        if pet is None or pet.status == PET_STATUS_DEPOT:
            profile.follow_pet_id = 0
            self.db.save_role_profile(profile)
            return None
        return pet

    def get_house_state(self, user_id: int) -> HouseState:
        if user_id not in self.house_states:
            self.house_states[user_id] = self.db.load_house_state(user_id)
        return self.house_states[user_id]

    def save_house_state(self, state: HouseState) -> None:
        state.tree_exp = max(0, int(state.tree_exp))
        state.experience = max(0, int(state.experience))
        self.house_states[state.user_id] = state
        self.db.save_house_state(state)

    def apply_role_exp_tree(self, user_id: int, exp: int) -> RoleProfile:
        profile = self.get_role_profile(user_id)
        profile.experience = min(0xFFFFFFFF, profile.experience + max(0, int(exp)))
        new_level = level_from_total_exp(profile.experience, 0, PET_MAX_LEVEL)
        if new_level > profile.level:
            profile.level = new_level
            refresh_role_derived_stats(profile)
            recalculate_remaining_points(profile)
        self.db.save_role_profile(profile)
        return profile

    def apply_pet_exp_tree(
        self, user_id: int, pet_id: int, exp: int
    ) -> Optional[PetInfo]:
        pet = self.get_pets(user_id).get(pet_id)
        if pet is None:
            return None
        pet.experience = min(0xFFFFFFFF, pet.experience + max(0, int(exp)))
        old_level = pet.level
        pet.level = level_from_total_exp(
            pet.experience,
            pet.reincarnation_degree,
            PET_MAX_LEVEL,
        )
        if pet.level > old_level:
            old_total_points = total_pet_attr_points_for_level(old_level)
            new_total_points = total_pet_attr_points_for_level(pet.level)
            applied_points = normalized_pet_attr_points_applied(pet, old_level)
            gained_points = new_total_points - old_total_points
            max_remaining_points = max(0, new_total_points - applied_points)
            pet.attr_point_applied = applied_points
            pet.attr_point_remain = min(
                max_remaining_points,
                max(0, pet.attr_point_remain) + gained_points,
            )
            pet.flag |= PET_RESET_ATTRIBUTE_FLAG
        refresh_pet_runtime_stats(pet)
        self.db.save_pet(user_id, pet)
        return pet

    def get_user_titles(self, user_id: int) -> Set[int]:
        if user_id not in self.user_titles:
            titles = self.db.load_user_titles(user_id)
            self.user_titles[user_id] = titles
        return self.user_titles[user_id]

    def add_user_title(self, user_id: int, honor_id: int) -> None:
        titles = self.get_user_titles(user_id)
        if honor_id not in titles:
            titles.add(honor_id)
            self.db.save_user_title(user_id, honor_id)

    def remove_user_titles(self, user_id: int, honor_ids: Tuple[int, ...]) -> None:
        if user_id in self.user_titles:
            self.user_titles[user_id].difference_update(honor_ids)
        self.db.delete_user_titles(user_id, honor_ids)

    def apply_profession_title(self, profile: RoleProfile) -> int:
        honor_id = get_initial_honor_id_for_profession(profile.profession)
        if honor_id == 0:
            return 0
        self.add_user_title(profile.user_id, honor_id)
        self.current_titles[profile.user_id] = honor_id
        profile.honor_id = honor_id
        self.db.save_current_title(profile.user_id, honor_id)
        return honor_id

    def reconcile_initial_titles(self, profile: RoleProfile) -> bool:
        if profile.level > 1 or profile.profession_pharse != 0:
            return False
        honor_id = get_initial_honor_id_for_profession(profile.profession)
        if honor_id == 0:
            return False

        remove_ids = set(LEGACY_DEFAULT_HONOR_IDS)
        legacy_honor_id = get_legacy_initial_honor_id_for_profession(profile.profession)
        if legacy_honor_id:
            remove_ids.add(legacy_honor_id)
        remove_ids.discard(honor_id)

        titles = self.get_user_titles(profile.user_id)
        removed_ids = tuple(sorted(title_id for title_id in remove_ids if title_id in titles))
        if removed_ids:
            self.remove_user_titles(profile.user_id, removed_ids)

        if profile.honor_id != honor_id:
            self.apply_profession_title(profile)
            return True
        if honor_id not in self.get_user_titles(profile.user_id):
            self.add_user_title(profile.user_id, honor_id)
        return bool(removed_ids)

    def get_current_title(self, user_id: int) -> int:
        profile = self.get_role_profile(user_id)
        if user_id not in self.current_titles:
            titles = self.get_user_titles(user_id)
            honor_id = profile.honor_id
            if honor_id == 0 or honor_id not in titles:
                honor_id = self.db.load_current_title(user_id)
            if honor_id == 0 or honor_id not in titles:
                honor_id = DEFAULT_HONOR_ID if DEFAULT_HONOR_ID in titles else 0
            self.current_titles[user_id] = honor_id
            if profile.honor_id != honor_id:
                profile.honor_id = honor_id
                self.db.save_role_profile(profile)
            self.db.save_current_title(user_id, honor_id)
        return self.current_titles[user_id]

    def set_current_title(self, user_id: int, honor_id: int) -> None:
        self.current_titles[user_id] = honor_id
        profile = self.get_role_profile(user_id)
        if profile.honor_id != honor_id:
            profile.honor_id = honor_id
            self.db.save_role_profile(profile)
        self.db.save_current_title(user_id, honor_id)


def parse_range_request(body: bytes) -> Tuple[int, int]:
    if len(body) < 8:
        return 1, 10
    start, end = struct.unpack(">II", body[:8])
    return start, end


def parse_int_list(value: str) -> Tuple[int, ...]:
    values: List[int] = []
    for token in re.findall(r"\d+", value or ""):
        values.append(int(token))
    return tuple(values)


def clone_role_skills(skills: Dict[int, RoleSkill]) -> Dict[int, RoleSkill]:
    return {
        skill_id: RoleSkill(
            skill_id=skill.skill_id,
            level=skill.level,
            experience=skill.experience,
        )
        for skill_id, skill in skills.items()
    }


def role_study_skills() -> Dict[int, RoleSkill]:
    global _ROLE_STUDY_SKILLS
    if _ROLE_STUDY_SKILLS is not None:
        return clone_role_skills(_ROLE_STUDY_SKILLS)

    skills: Dict[int, RoleSkill] = {}
    if os.path.exists(NPC_SKILLS_XML_PATH):
        try:
            with open(NPC_SKILLS_XML_PATH, "rb") as file:
                text = file.read().decode("utf-8", errors="ignore")
            role_list_pattern = re.compile(r'RoleStudyList="([^"]*)"')
            role_level_pattern = re.compile(r'RoleStudyLv="([^"]*)"')
            for match in re.finditer(r"<Npc\b[^>]*>", text):
                node = match.group(0)
                list_match = role_list_pattern.search(node)
                if list_match is None:
                    continue
                skill_ids = parse_int_list(list_match.group(1))
                level_match = role_level_pattern.search(node)
                levels = parse_int_list(level_match.group(1) if level_match else "")
                for index, skill_id in enumerate(skill_ids):
                    level = levels[index] if index < len(levels) else DEFAULT_ROLE_SKILL_LEVEL
                    existing = skills.get(skill_id)
                    if existing is None or level > existing.level:
                        skills[skill_id] = RoleSkill(
                            skill_id=skill_id,
                            level=max(1, min(level, 255)),
                            experience=DEFAULT_ROLE_SKILL_EXP,
                        )
        except OSError as exc:
            logging.warning("failed to load role skills %s: %s", NPC_SKILLS_XML_PATH, exc)

    if not skills:
        for skill_id in (101, 102, 103, 106, 108, 112, 501, 1001):
            skills[skill_id] = RoleSkill(skill_id=skill_id)
    _ROLE_STUDY_SKILLS = clone_role_skills(skills)
    return clone_role_skills(skills)


def get_skill_metadata_map() -> Dict[int, SkillMetadata]:
    global _SKILL_METADATA
    if _SKILL_METADATA is not None:
        return _SKILL_METADATA

    metadata: Dict[int, SkillMetadata] = {}
    if os.path.exists(SKILL_XML_PATH):
        try:
            root = ET.parse(SKILL_XML_PATH).getroot()
            for skill_node in root.findall(".//Skill"):
                skill_id = parse_int_attr(skill_node, ("ID",), 0)
                if skill_id <= 0:
                    continue
                phase_levels_by_job: Dict[int, Tuple[int, ...]] = {}
                mp_cost_by_job: Dict[int, Tuple[int, int]] = {}
                for job_node in skill_node.findall("Job"):
                    job_id = parse_int_attr(job_node, ("ID",), 0)
                    phase_levels = parse_int_list_attr(job_node.get("PhaseLevel", "") or "")
                    if job_id != 0 and phase_levels:
                        phase_levels_by_job[job_id] = phase_levels
                    if job_id != 0:
                        mp_cost_by_job[job_id] = (
                            parse_int_attr(job_node, ("MpA",), 0),
                            parse_int_attr(job_node, ("MpB",), 0),
                        )
                metadata[skill_id] = SkillMetadata(
                    base_exp=parse_int_attr(
                        skill_node,
                        ("BaseExp", "baseExp"),
                        DEFAULT_SKILL_BASE_EXP,
                    ),
                    phase_levels_by_job=phase_levels_by_job,
                    mp_cost_by_job=mp_cost_by_job,
                    damage_ratios=parse_skill_damage_ratios(skill_node),
                )
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load skill xml %s: %s", SKILL_XML_PATH, exc)

    _SKILL_METADATA = metadata
    return _SKILL_METADATA


def get_skill_base_exps() -> Dict[int, int]:
    return {
        skill_id: metadata.base_exp
        for skill_id, metadata in get_skill_metadata_map().items()
    }


def profession_matches(bit_career_id: int, career_id: int) -> bool:
    if bit_career_id < 0:
        return bit_career_id == -1 and career_id != 0
    if career_id < 0:
        return False
    return (bit_career_id & (1 << career_id)) != 0


def skill_phase_levels(skill_id: int, career_id: int) -> Tuple[int, ...]:
    metadata = get_skill_metadata_map().get(skill_id)
    if metadata is None:
        return ()
    for job_id, phase_levels in metadata.phase_levels_by_job.items():
        if profession_matches(job_id, career_id):
            return phase_levels
    return ()


def role_skill_max_level(profile: RoleProfile, skill_id: int) -> int:
    phase_levels = skill_phase_levels(skill_id, profile.profession)
    phase_index = max(0, profile.profession_pharse)
    if phase_index < len(phase_levels):
        return max(DEFAULT_ROLE_SKILL_LEVEL, min(phase_levels[phase_index], MAX_ROLE_SKILL_LEVEL))
    return MAX_ROLE_SKILL_LEVEL


def role_skill_base_exp(skill_id: int) -> int:
    return max(1, get_skill_base_exps().get(skill_id, DEFAULT_SKILL_BASE_EXP))


def role_skill_required_experience(skill_id: int, level: int) -> int:
    index = max(0, min(level - 1, len(SKILL_LEVEL_EXP_RATIOS) - 1))
    return role_skill_base_exp(skill_id) * SKILL_LEVEL_EXP_RATIOS[index]


def max_role_skill_experience(skill_id: int, max_level: int) -> int:
    return role_skill_required_experience(skill_id, max_level)


def role_skill_level_for_experience(skill_id: int, experience: int, max_level: int) -> int:
    level = DEFAULT_ROLE_SKILL_LEVEL
    for next_level in range(DEFAULT_ROLE_SKILL_LEVEL + 1, max_level + 1):
        if experience >= role_skill_required_experience(skill_id, next_level):
            level = next_level
        else:
            break
    return level


def read_uint(body: bytes, offset: int, default: int = 0) -> int:
    if offset < 0 or offset + 4 > len(body):
        return default
    return struct.unpack(">I", body[offset : offset + 4])[0]


def parse_pet_list_change_body(
    body: bytes,
) -> Optional[Tuple[List[Tuple[int, int]], bool]]:
    if len(body) < 8 or len(body) % 4 != 0:
        return None

    values = [
        struct.unpack(">I", body[offset : offset + 4])[0]
        for offset in range(0, len(body), 4)
    ]
    if len(values) == 5:
        return pet_slot_assignments(values), True
    if len(values) == 6 and values[0] == 5:
        return pet_slot_assignments(values[1:]), True
    if len(values) >= 3 and len(values) == 1 + values[0] * 2:
        return pet_status_pair_assignments(values[1:]), False
    if len(values) > 2 and len(values) % 2 == 0:
        return pet_status_pair_assignments(values), False
    return None


def pet_slot_assignments(values: List[int]) -> List[Tuple[int, int]]:
    slot_statuses = (
        PET_STATUS_BATTLE,
        PET_STATUS_WAIT,
        PET_STATUS_WAIT,
        PET_STATUS_ASSIST,
        PET_STATUS_ASSIST,
    )
    assignments: List[Tuple[int, int]] = []
    seen_pet_ids: Set[int] = set()
    for index, pet_id in enumerate(values[: len(slot_statuses)]):
        if pet_id == 0 or pet_id in seen_pet_ids:
            continue
        seen_pet_ids.add(pet_id)
        assignments.append((pet_id, slot_statuses[index]))
    return assignments


def pet_status_pair_assignments(values: List[int]) -> List[Tuple[int, int]]:
    assignments: List[Tuple[int, int]] = []
    seen_pet_ids: Set[int] = set()
    for index in range(0, len(values), 2):
        pet_id = values[index]
        status = values[index + 1]
        if pet_id == 0 or pet_id in seen_pet_ids:
            continue
        seen_pet_ids.add(pet_id)
        assignments.append((pet_id, status))
    return assignments


def read_ushort(body: bytes, offset: int, default: int = 0) -> int:
    if offset < 0 or offset + 2 > len(body):
        return default
    return struct.unpack(">H", body[offset : offset + 2])[0]


def read_fixed_string(body: bytes, offset: int, size: int) -> str:
    if offset < 0 or offset >= len(body) or size <= 0:
        return ""
    value = body[offset : offset + size].split(b"\x00", 1)[0]
    return value.decode("utf-8", "replace").strip()


def read_protocol_string(body: bytes, offset: int, size: int) -> str:
    if offset < 0 or offset >= len(body) or size <= 0:
        return ""
    value = body[offset : offset + size].split(b"\x00", 1)[0]
    for encoding in ("utf-8", "gb2312"):
        try:
            return value.decode(encoding).strip()
        except UnicodeDecodeError:
            pass
    return value.decode("utf-8", "replace").strip()


def total_attr_points_for_level(level: int) -> int:
    return INITIAL_ATTR_POINTS + max(0, int(level) - 1) * ATTR_POINTS_PER_LEVEL


def total_pet_attr_points_for_level(level: int) -> int:
    return PET_INITIAL_ATTR_POINTS + max(0, int(level) - 1) * PET_ATTR_POINTS_PER_LEVEL


def normalized_pet_attr_points_applied(pet: PetInfo, level: Optional[int] = None) -> int:
    pet_level = pet.level if level is None else level
    allowed = total_pet_attr_points_for_level(pet_level)
    applied = max(0, int(pet.attr_point_applied))
    if applied > allowed:
        return max(0, allowed - max(0, int(pet.attr_point_remain)))
    return applied


def pet_attr_point_allocations(pet: PetInfo) -> Tuple[int, int, int, int, int]:
    return tuple(
        max(0, int(getattr(pet, point_name)))
        for point_name in PET_ATTR_POINT_COLUMNS
    )


def set_pet_attr_point_allocations(
    pet: PetInfo, allocations: Tuple[int, int, int, int, int]
) -> None:
    for index, point_name in enumerate(PET_ATTR_POINT_COLUMNS):
        setattr(pet, point_name, max(0, int(allocations[index])))


def add_pet_attr_point_allocations(
    pet: PetInfo, increments: Tuple[int, int, int, int, int]
) -> None:
    allocations = []
    for index, point_name in enumerate(PET_ATTR_POINT_COLUMNS):
        current_value = max(0, int(getattr(pet, point_name)))
        allocations.append(current_value + max(0, int(increments[index])))
    set_pet_attr_point_allocations(pet, tuple(allocations))  # type: ignore


def infer_pet_attr_point_allocations(
    pet: PetInfo,
    applied: int,
    existing: Optional[Tuple[int, int, int, int, int]] = None,
) -> Tuple[int, int, int, int, int]:
    remaining = max(0, int(applied))
    allocations = [0, 0, 0, 0, 0]
    if existing is not None:
        for index, value in enumerate(existing):
            allocations[index] = max(0, int(value))
        remaining = max(0, remaining - sum(allocations))

    weighted_stats = []
    for index, stat_name in enumerate(PET_ATTR_STAT_COLUMNS):
        current_value = pet_stat_display_value(getattr(pet, stat_name))
        capacity = max(0, current_value - allocations[index])
        weighted_stats.append((capacity, index))
    weighted_stats.sort(reverse=True)

    for capacity, index in weighted_stats:
        if remaining <= 0:
            break
        value = min(capacity, remaining)
        allocations[index] += value
        remaining -= value
    return tuple(allocations)  # type: ignore


def normalize_pet_attr_point_allocations(pet: PetInfo, applied: int) -> Tuple[int, int, int, int, int]:
    applied = max(0, int(applied))
    allocations = pet_attr_point_allocations(pet)
    total = sum(allocations)
    if applied <= 0:
        return (0, 0, 0, 0, 0)
    if total == applied:
        return allocations
    if total == 0:
        return infer_pet_attr_point_allocations(pet, applied)
    if total < applied:
        return infer_pet_attr_point_allocations(pet, applied, allocations)

    remaining = applied
    normalized = []
    for value in allocations:
        kept = min(max(0, int(value)), remaining)
        normalized.append(kept)
        remaining -= kept
    return tuple(normalized)  # type: ignore


def normalize_pet_attr_point_pool(pet: PetInfo) -> bool:
    allowed = total_pet_attr_points_for_level(pet.level)
    applied = normalized_pet_attr_points_applied(pet)
    remaining = max(0, int(pet.attr_point_remain))
    normalized_remaining = min(remaining, max(0, allowed - applied))
    if applied + normalized_remaining < allowed:
        normalized_remaining = allowed - applied

    old_flag = pet.flag
    old_allocations = pet_attr_point_allocations(pet)
    normalized_allocations = normalize_pet_attr_point_allocations(pet, applied)
    if applied > 0 or normalized_remaining > 0:
        pet.flag |= PET_RESET_ATTRIBUTE_FLAG

    changed = (
        pet.attr_point_applied != applied
        or pet.attr_point_remain != normalized_remaining
        or pet.flag != old_flag
        or old_allocations != normalized_allocations
    )
    pet.attr_point_applied = applied
    pet.attr_point_remain = normalized_remaining
    set_pet_attr_point_allocations(pet, normalized_allocations)
    return changed


def pet_attribute_flag_bits(flag_name: int) -> int:
    bit = 1 << flag_name
    if flag_name == PET_RESET_ATTRIBUTE_FLAG_INDEX:
        bit |= PET_RESET_ATTRIBUTE_FLAG_DIRECT
    return bit


def get_pet_style_ids() -> Dict[int, int]:
    global _PET_STYLE_IDS
    if _PET_STYLE_IDS is not None:
        return _PET_STYLE_IDS

    style_ids: Dict[int, int] = {}
    if os.path.exists(PET_XML_PATH):
        try:
            root = ET.parse(PET_XML_PATH).getroot()
            for pet_node in root.findall(".//Type"):
                type_id = parse_int_attr(pet_node, ("ID",), 0)
                style_id = parse_int_attr(pet_node, ("Style",), 0)
                if type_id:
                    style_ids[type_id] = style_id
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load pet xml %s: %s", PET_XML_PATH, exc)

    _PET_STYLE_IDS = style_ids
    return _PET_STYLE_IDS


def get_pet_talent_skill_ids() -> Dict[int, Tuple[int, ...]]:
    global _PET_TALENT_SKILL_IDS
    if _PET_TALENT_SKILL_IDS is not None:
        return _PET_TALENT_SKILL_IDS

    talent_skill_ids: Dict[int, Tuple[int, ...]] = {}
    if os.path.exists(PET_XML_PATH):
        try:
            root = ET.parse(PET_XML_PATH).getroot()
            for pet_node in root.findall(".//Type"):
                type_id = parse_int_attr(pet_node, ("ID",), 0)
                talent_node = pet_node.find("TalentSkill")
                if type_id and talent_node is not None:
                    skill_ids = parse_int_list_attr(talent_node.get("ID", "") or "")
                    if skill_ids:
                        talent_skill_ids[type_id] = skill_ids
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load pet talent skills %s: %s", PET_XML_PATH, exc)

    _PET_TALENT_SKILL_IDS = talent_skill_ids
    return _PET_TALENT_SKILL_IDS


def pet_factor_to_initial_stat(value: int) -> int:
    return max(0, int(value))


def pet_initial_stats_from_node(
    pet_node: ET.Element,
) -> Tuple[int, int, int, int, int]:
    return (
        pet_factor_to_initial_stat(parse_int_attr(pet_node, ("PhysiFactor",), 20)),
        pet_factor_to_initial_stat(parse_int_attr(pet_node, ("StrenFactor",), 20)),
        pet_factor_to_initial_stat(parse_int_attr(pet_node, ("EndurFactor",), 20)),
        pet_factor_to_initial_stat(parse_int_attr(pet_node, ("QuickFactor",), 20)),
        pet_factor_to_initial_stat(parse_int_attr(pet_node, ("IntelFactor",), 20)),
    )


def parse_pet_skill_weights(pet_node: ET.Element) -> Tuple[Tuple[int, int], ...]:
    weights: Dict[int, int] = {}
    for skill_node_name in ("BaseSkill", "SpecSkill"):
        skill_node = pet_node.find(skill_node_name)
        if skill_node is None:
            continue
        skill_ids = parse_int_list_attr(skill_node.get("ID", "") or "")
        percents = parse_int_list_attr(skill_node.get("Percent", "") or "")
        for idx, skill_id in enumerate(skill_ids):
            if skill_id <= 0 or skill_id == BATTLE_PET_BASE_SKILL_IDS[0]:
                continue
            weight = percents[idx] if idx < len(percents) else 100
            weights[skill_id] = weights.get(skill_id, 0) + max(1, weight)
    return tuple(sorted(weights.items()))


def get_pet_metadata_map() -> Dict[int, PetMetadata]:
    global _PET_METADATA
    if _PET_METADATA is not None:
        return _PET_METADATA

    metadata: Dict[int, PetMetadata] = {}
    if os.path.exists(PET_XML_PATH):
        try:
            root = ET.parse(PET_XML_PATH).getroot()
            for pet_node in root.findall(".//Type"):
                type_id = parse_int_attr(pet_node, ("ID",), 0)
                if type_id <= 0:
                    continue
                name = pet_node.get("Name") or pet_node.get("MonsterName") or "Pet"
                talent_node = pet_node.find("TalentSkill")
                talent_skill_ids: Tuple[int, ...] = ()
                if talent_node is not None:
                    talent_skill_ids = parse_int_list_attr(talent_node.get("ID", "") or "")
                initial_stats = pet_initial_stats_from_node(pet_node)
                metadata[type_id] = PetMetadata(
                    nick=name,
                    race=parse_int_attr(pet_node, ("Race",), 1),
                    physique=initial_stats[0],
                    strength=initial_stats[1],
                    endurance=initial_stats[2],
                    quick=initial_stats[3],
                    intelligence=initial_stats[4],
                    earth=parse_int_attr(pet_node, ("Earth",), 0),
                    water=parse_int_attr(pet_node, ("Water",), 0),
                    fire=parse_int_attr(pet_node, ("Fire",), 0),
                    wind=parse_int_attr(pet_node, ("Wind",), 0),
                    grow_value=pet_growth_value_from_base_stats(initial_stats),
                    talent_skill_ids=talent_skill_ids,
                    battle_skill_weights=parse_pet_skill_weights(pet_node),
                )
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load pet metadata %s: %s", PET_XML_PATH, exc)

    _PET_METADATA = metadata
    return _PET_METADATA


def get_pet_metadata(type_id: int) -> PetMetadata:
    return get_pet_metadata_map().get(
        type_id,
        PetMetadata(
            nick="Pet",
            race=1,
            physique=100,
            strength=100,
            endurance=100,
            quick=100,
            intelligence=100,
            earth=0,
            water=0,
            fire=0,
            wind=0,
            grow_value=500,
        ),
    )


def pet_metadata_base_stats(type_id: int) -> Tuple[int, int, int, int, int]:
    metadata = get_pet_metadata(type_id)
    return (
        metadata.physique,
        metadata.strength,
        metadata.endurance,
        metadata.quick,
        metadata.intelligence,
    )


def pet_stat_points(stat_basis: int) -> float:
    return max(0, int(stat_basis)) / float(PET_STAT_POINT_SCALE)


def pet_stat_display_value(stat_basis: int) -> int:
    return int(pet_stat_points(stat_basis))


def pet_stat_basis_from_allocated_points(points: int) -> int:
    return max(0, int(points)) * PET_STAT_POINT_SCALE


def total_pet_level_growth_basis(grow_value: int, level: int) -> int:
    level_bonus = max(0, int(level) - 1)
    return (
        level_bonus
        * max(0, int(grow_value))
        * PET_STAT_POINT_SCALE
        * PET_LEVEL_GROWTH_POINTS_NUMERATOR
        // PET_LEVEL_GROWTH_POINTS_DENOMINATOR
    )


def pet_base_total_for_level(grow_value: int, level: int) -> int:
    grow_value = max(0, int(grow_value))
    return grow_value + total_pet_level_growth_basis(grow_value, level)


def pet_base_stats_without_allocations(pet: PetInfo) -> Tuple[int, int, int, int, int]:
    total_stats = (
        max(0, int(pet.physique)),
        max(0, int(pet.strength)),
        max(0, int(pet.endurance)),
        max(0, int(pet.quick)),
        max(0, int(pet.intelligence)),
    )
    allocations = pet_attr_point_allocations(pet)
    return tuple(
        max(
            0,
            total_stats[index] - pet_stat_basis_from_allocated_points(allocations[index]),
        )
        for index in range(len(total_stats))
    )  # type: ignore


def pet_growth_value_from_base_stats(base_stats: Tuple[int, int, int, int, int]) -> int:
    return sum(max(0, int(value)) for value in base_stats)


def scale_pet_base_stats_to_total(
    base_stats: Tuple[int, int, int, int, int], total: int
) -> Tuple[int, int, int, int, int]:
    total = max(0, int(total))
    stats = [max(0, int(value)) for value in base_stats]
    current_total = sum(stats)
    if current_total == total:
        return tuple(stats)  # type: ignore
    if total <= 0:
        return (0, 0, 0, 0, 0)
    if current_total <= 0:
        scaled = [total // len(stats) for _index in range(len(stats))]
        for index in range(total % len(stats)):
            scaled[index] += 1
        return tuple(scaled)  # type: ignore

    scaled = [total * value // current_total for value in stats]
    distributed = sum(scaled)
    remainders = sorted(
        (
            (total * stats[index]) % current_total,
            index,
        )
        for index in range(len(stats))
    )
    for _remainder, index in reversed(remainders):
        if distributed >= total:
            break
        scaled[index] += 1
        distributed += 1
    return tuple(scaled)  # type: ignore


def pet_level_one_base_stats(pet: PetInfo) -> Tuple[int, int, int, int, int]:
    current_base_stats = pet_base_stats_without_allocations(pet)
    grow_value = max(0, int(pet.grow_value))
    if grow_value <= 0:
        grow_value = pet_growth_value_from_base_stats(current_base_stats)
    return scale_pet_base_stats_to_total(current_base_stats, grow_value)


def pet_base_stats_for_level(
    pet: PetInfo, level: Optional[int] = None
) -> Tuple[int, int, int, int, int]:
    if level is None:
        level = pet.level
    current_base_stats = pet_base_stats_without_allocations(pet)
    grow_value = max(0, int(pet.grow_value))
    if grow_value <= 0:
        grow_value = pet_growth_value_from_base_stats(current_base_stats)
    return scale_pet_base_stats_to_total(
        current_base_stats,
        pet_base_total_for_level(grow_value, level),
    )


def set_pet_stats_from_base(
    pet: PetInfo,
    base_stats: Tuple[int, int, int, int, int],
    allocations: Tuple[int, int, int, int, int] = (0, 0, 0, 0, 0),
    grow_value: Optional[int] = None,
) -> None:
    pet.physique = (
        max(0, int(base_stats[0]))
        + pet_stat_basis_from_allocated_points(allocations[0])
    )
    pet.strength = (
        max(0, int(base_stats[1]))
        + pet_stat_basis_from_allocated_points(allocations[1])
    )
    pet.endurance = (
        max(0, int(base_stats[2]))
        + pet_stat_basis_from_allocated_points(allocations[2])
    )
    pet.quick = (
        max(0, int(base_stats[3]))
        + pet_stat_basis_from_allocated_points(allocations[3])
    )
    pet.intelligence = (
        max(0, int(base_stats[4]))
        + pet_stat_basis_from_allocated_points(allocations[4])
    )
    if grow_value is not None:
        pet.grow_value = max(0, int(grow_value))


def set_pet_stats_to_metadata_base(
    pet: PetInfo,
    allocations: Tuple[int, int, int, int, int] = (0, 0, 0, 0, 0),
) -> None:
    base_stats = pet_metadata_base_stats(pet.type_id)
    set_pet_stats_from_base(
        pet,
        base_stats,
        allocations,
        pet_growth_value_from_base_stats(base_stats),
    )


def add_pet_growth_to_base_stats(
    base_stats: Tuple[int, int, int, int, int],
    amount: int,
) -> Tuple[int, int, int, int, int]:
    amount = max(0, int(amount))
    stats = [max(0, int(value)) for value in base_stats]
    if amount <= 0:
        return tuple(stats)  # type: ignore

    total = sum(stats)
    if total <= 0:
        for index in range(amount):
            stats[index % len(stats)] += 1
        return tuple(stats)  # type: ignore

    increments = [amount * value // total for value in stats]
    distributed = sum(increments)
    remainders = sorted(
        (
            (amount * stats[index]) % total,
            index,
        )
        for index in range(len(stats))
    )
    for _remainder, index in reversed(remainders):
        if distributed >= amount:
            break
        increments[index] += 1
        distributed += 1

    return tuple(
        stats[index] + increments[index] for index in range(len(stats))
    )  # type: ignore


def refresh_pet_runtime_stats(pet: PetInfo) -> bool:
    old_values = (
        pet.physique,
        pet.strength,
        pet.endurance,
        pet.quick,
        pet.intelligence,
        pet.grow_value,
        pet.hp,
        pet.mp,
        pet.hp_max,
        pet.mp_max,
        pet.attack_value,
        pet.defense_value,
        pet.speed,
        pet.spirit,
        pet.resume,
        pet.hit_rate,
        pet.avoid_rate,
        pet.bisha,
        pet.fight_back,
    )
    grow_value = max(0, int(pet.grow_value))
    if grow_value <= 0:
        grow_value = pet_growth_value_from_base_stats(
            pet_base_stats_without_allocations(pet)
        )
    set_pet_stats_from_base(
        pet,
        pet_base_stats_for_level(pet),
        pet_attr_point_allocations(pet),
        grow_value,
    )
    refresh_pet_derived_stats(pet)
    new_values = (
        pet.physique,
        pet.strength,
        pet.endurance,
        pet.quick,
        pet.intelligence,
        pet.grow_value,
        pet.hp,
        pet.mp,
        pet.hp_max,
        pet.mp_max,
        pet.attack_value,
        pet.defense_value,
        pet.speed,
        pet.spirit,
        pet.resume,
        pet.hit_rate,
        pet.avoid_rate,
        pet.bisha,
        pet.fight_back,
    )
    return old_values != new_values


def create_task_reward_pet(
    type_id: int,
    pet_id: int,
    level: int = DEFAULT_TASK_REWARD_PET_LEVEL,
) -> PetInfo:
    metadata = get_pet_metadata(type_id)
    level = max(1, min(PET_MAX_LEVEL, int(level)))
    skills = tuple(
        PetSkill(
            skill_id=skill_id,
            level=PET_TALENT_SKILL_DB_LEVEL,
            experience=PET_TALENT_SKILL_MARKER_EXP,
        )
        for skill_id in metadata.talent_skill_ids[:DEFAULT_TASK_REWARD_PET_TALENT_SKILL_COUNT]
    )
    pet = PetInfo(
        pet_id=pet_id,
        type_id=type_id,
        race=metadata.race,
        nick=metadata.nick,
        level=level,
        status=PET_STATUS_DEPOT,
        physique=metadata.physique,
        strength=metadata.strength,
        endurance=metadata.endurance,
        quick=metadata.quick,
        intelligence=metadata.intelligence,
        attr_point_remain=total_pet_attr_points_for_level(level),
        earth=metadata.earth,
        water=metadata.water,
        fire=metadata.fire,
        wind=metadata.wind,
        grow_value=metadata.grow_value,
        skills=skills,
    )
    normalize_pet_attr_point_pool(pet)
    refresh_pet_runtime_stats(pet)
    return pet


def is_pet_talent_skill(pet: PetInfo, skill_id: int) -> bool:
    return skill_id in get_pet_talent_skill_ids().get(pet.type_id, ())


def pet_skill_reincarnation_exp(pet: PetInfo, skill: PetSkill) -> int:
    if is_pet_talent_skill(pet, skill.skill_id):
        return PET_TALENT_SKILL_MARKER_EXP
    return 0


def stored_pet_skill_for_context(
    pet: PetInfo,
    skill_id: int,
    level: int,
    experience: int = 0,
) -> PetSkill:
    if is_pet_talent_skill(pet, skill_id):
        return PetSkill(
            skill_id=skill_id,
            level=PET_TALENT_SKILL_DB_LEVEL,
            experience=PET_TALENT_SKILL_MARKER_EXP,
        )
    return PetSkill(
        skill_id=skill_id,
        level=max(1, int(level)),
        experience=0,
    )


def normalize_pet_skill_storage(pet: PetInfo) -> bool:
    skills = []
    changed = False
    for skill in pet.skills:
        normalized = stored_pet_skill_for_context(
            pet,
            skill.skill_id,
            skill.level,
            skill.experience,
        )
        skills.append(normalized)
        if normalized != skill:
            changed = True
    if changed:
        pet.skills = tuple(skills)
    return changed


def pet_talent_skill_level_for_level(level: int) -> int:
    pet_level = max(1, min(PET_MAX_LEVEL, int(level)))
    if pet_level <= 10:
        return 1
    return min(PET_TALENT_SKILL_MAX_LEVEL, pet_level // 10 + 1)


def effective_pet_battle_skill_level(pet: PetInfo, skill: PetSkill) -> int:
    if is_pet_talent_skill(pet, skill.skill_id):
        return pet_talent_skill_level_for_level(pet.level)
    return max(1, skill.level)


def is_magic_pet_for_auto_attr(pet: PetInfo) -> bool:
    style_id = get_pet_style_ids().get(pet.type_id)
    if style_id is not None:
        return style_id == PET_STYLE_MAGIC
    return max(0, pet.intelligence) > max(0, pet.strength)


def allocated_attr_points(profile: RoleProfile) -> int:
    return (
        max(0, profile.stamina)
        + max(0, profile.strength)
        + max(0, profile.endurance)
        + max(0, profile.agility)
        + max(0, profile.intelligence)
    )


def role_injury_effect_ratio(profile: RoleProfile) -> int:
    ratios = (10, 9, 6, 2)
    index = max(0, min(int(profile.injured_level), len(ratios) - 1))
    return ratios[index]


def refresh_role_derived_stats(profile: RoleProfile) -> None:
    effect_ratio = role_injury_effect_ratio(profile)
    stamina = max(0, profile.stamina)
    strength = max(0, profile.strength)
    endurance = max(0, profile.endurance)
    agility = max(0, profile.agility)
    intelligence = max(0, profile.intelligence)

    hp_bonus = int(
        (8 * stamina + 2 * strength + 3 * endurance + 3 * agility + intelligence)
        * effect_ratio
        / 10
    ) * 5
    mp_bonus = int(
        (stamina + 2 * strength + 2 * endurance + 2 * agility + 10 * intelligence)
        * effect_ratio
        / 10
    )
    attack_bonus = int(
        (stamina + 20 * strength + 2 * endurance + 2 * agility + intelligence)
        * effect_ratio
        / 100
    )
    defense_bonus = int(
        (stamina + 2 * strength + 20 * endurance + 2 * agility + intelligence)
        * effect_ratio
        / 100
    )
    speed_bonus = int(
        (stamina + 2 * strength + 2 * endurance + 20 * agility + intelligence)
        * effect_ratio
        / 100
    )

    profile.max_health = BASE_HEALTH + hp_bonus
    profile.max_mana = BASE_MANA + mp_bonus
    profile.health = profile.max_health
    profile.mana = profile.max_mana
    profile.attack = BASE_ATTACK + attack_bonus
    profile.defense = BASE_DEFENSE + defense_bonus
    profile.magic_defense = BASE_MAGIC_DEFENSE
    profile.speed = BASE_SPEED + speed_bonus
    profile.spirit = int(
        (-3 * stamina - strength + 2 * endurance - agility + 8 * intelligence) / 10
        + BASE_SPIRIT
    )
    profile.recovery = int(
        (8 * stamina - strength - endurance + 2 * agility - 3 * intelligence) / 10
        + BASE_RECOVERY
    )
    profile.hit = BASE_HIT
    profile.dodge = BASE_DODGE
    profile.critical = BASE_CRITICAL
    profile.counter = BASE_COUNTER


def recalculate_remaining_points(profile: RoleProfile) -> None:
    profile.remaining_points = max(
        0,
        total_attr_points_for_level(profile.level) - allocated_attr_points(profile),
    )


def is_legacy_test_role_profile(profile: RoleProfile) -> bool:
    return (
        profile.stamina == 10
        and profile.strength == 10
        and profile.endurance == 10
        and profile.agility == 10
        and profile.intelligence == 10
        and allocated_attr_points(profile) > total_attr_points_for_level(profile.level)
    )


def apply_base_role_stats(profile: RoleProfile) -> None:
    profile.stamina = BASE_STAMINA
    profile.strength = BASE_STRENGTH
    profile.endurance = BASE_ENDURANCE
    profile.agility = BASE_AGILITY
    profile.intelligence = BASE_INTELLIGENCE
    profile.health = BASE_HEALTH
    profile.mana = BASE_MANA
    profile.max_health = BASE_HEALTH
    profile.max_mana = BASE_MANA
    profile.attack = BASE_ATTACK
    profile.defense = BASE_DEFENSE
    profile.magic_defense = BASE_MAGIC_DEFENSE
    profile.speed = BASE_SPEED
    profile.spirit = BASE_SPIRIT
    profile.recovery = BASE_RECOVERY
    profile.hit = BASE_HIT
    profile.dodge = BASE_DODGE
    profile.critical = BASE_CRITICAL
    profile.counter = BASE_COUNTER


def get_auto_attr_point_increments(remaining_points: int) -> Tuple[int, int, int, int, int]:
    remaining = max(0, int(remaining_points))
    if remaining <= 0:
        return 0, 0, 0, 0, 0

    total_weight = sum(AUTO_ATTR_POINT_WEIGHTS)
    increments = [
        remaining * weight // total_weight for weight in AUTO_ATTR_POINT_WEIGHTS
    ]
    distributed = sum(increments)
    index = 0
    while distributed < remaining:
        increments[index % len(increments)] += 1
        distributed += 1
        index += 1
    return tuple(increments)  # type: ignore


def apply_attr_point_increments(
    profile: RoleProfile, requests: Tuple[int, int, int, int, int]
) -> Tuple[int, int, int, int, int]:
    remaining = profile.remaining_points
    applied = []
    for requested in requests:
        value = max(0, int(requested))
        value = min(value, remaining)
        applied.append(value)
        remaining -= value

    profile.stamina += applied[0]
    profile.strength += applied[1]
    profile.endurance += applied[2]
    profile.agility += applied[3]
    profile.intelligence += applied[4]
    refresh_role_derived_stats(profile)
    recalculate_remaining_points(profile)
    return tuple(applied)  # type: ignore


def reset_role_attr_points(profile: RoleProfile) -> None:
    profile.stamina = BASE_STAMINA
    profile.strength = BASE_STRENGTH
    profile.endurance = BASE_ENDURANCE
    profile.agility = BASE_AGILITY
    profile.intelligence = BASE_INTELLIGENCE
    refresh_role_derived_stats(profile)
    recalculate_remaining_points(profile)


def refresh_pet_derived_stats(pet: PetInfo) -> None:
    physique = pet_stat_points(pet.physique)
    strength = pet_stat_points(pet.strength)
    endurance = pet_stat_points(pet.endurance)
    quick = pet_stat_points(pet.quick)
    intelligence = pet_stat_points(pet.intelligence)

    pet.hp_max = max(
        1,
        int(
            40 * physique
            + 10 * strength
            + 15 * endurance
            + 15 * quick
            + 5 * intelligence
            + 100
        ),
    )
    pet.mp_max = max(
        1,
        int(
            physique
            + 2 * strength
            + 2 * endurance
            + 2 * quick
            + 10 * intelligence
            + 20
        ),
    )
    pet.hp = pet.hp_max
    pet.mp = pet.mp_max
    pet.attack_value = max(
        1,
        int(
            physique
            + 13.5 * strength
            + 1.5 * endurance
            + 1.5 * quick
            + intelligence
            + 100
        ),
    )
    pet.defense_value = max(
        1,
        int(
            physique
            + 1.5 * strength
            + 15 * endurance
            + 1.5 * quick
            + intelligence
            + 100
        ),
    )
    pet.speed = max(
        1,
        int(
            0.5 * physique
            + strength
            + endurance
            + 10 * quick
            + 0.5 * intelligence
            + 100
        ),
    )
    pet.spirit = max(
        1,
        int(
            -0.3 * physique
            - 0.1 * strength
            + 0.2 * endurance
            - 0.1 * quick
            + 0.8 * intelligence
            + 100
        ),
    )
    pet.resume = max(
        1,
        int(
            0.8 * physique
            - 0.1 * strength
            - 0.1 * endurance
            + 0.2 * quick
            - 0.3 * intelligence
            + 100
        ),
    )
    pet.hit_rate = max(1, 80 + int(quick) // 2)
    pet.avoid_rate = max(0, int(quick) // 3)
    pet.bisha = max(0, int(strength) // 5)
    pet.fight_back = max(0, int(endurance) // 6)


def apply_pet_auto_attr_points(pet: PetInfo) -> int:
    normalize_pet_attr_point_pool(pet)
    allowed = total_pet_attr_points_for_level(pet.level)
    applied = pet.attr_point_applied
    available = min(max(0, pet.attr_point_remain), max(0, allowed - applied))
    if available <= 0:
        pet.attr_point_remain = min(max(0, pet.attr_point_remain), max(0, allowed - applied))
        refresh_pet_derived_stats(pet)
        return 0

    if is_magic_pet_for_auto_attr(pet):
        pet.intelligence += pet_stat_basis_from_allocated_points(available)
        applied_allocations = (0, 0, 0, 0, available)
    else:
        pet.strength += pet_stat_basis_from_allocated_points(available)
        applied_allocations = (0, available, 0, 0, 0)

    pet.attr_point_applied = applied + available
    pet.attr_point_remain = max(0, pet.attr_point_remain - available)
    add_pet_attr_point_allocations(pet, applied_allocations)
    refresh_pet_derived_stats(pet)
    return available


def apply_pet_attr_point_increments(
    pet: PetInfo, requests: Tuple[int, int, int, int, int]
) -> Tuple[int, int, int, int, int]:
    normalize_pet_attr_point_pool(pet)
    remaining = pet.attr_point_remain
    applied = []
    for requested in requests:
        value = max(0, int(requested))
        value = min(value, remaining)
        applied.append(value)
        remaining -= value

    pet.physique += pet_stat_basis_from_allocated_points(applied[0])
    pet.strength += pet_stat_basis_from_allocated_points(applied[1])
    pet.endurance += pet_stat_basis_from_allocated_points(applied[2])
    pet.quick += pet_stat_basis_from_allocated_points(applied[3])
    pet.intelligence += pet_stat_basis_from_allocated_points(applied[4])
    pet.attr_point_remain = remaining
    pet.attr_point_applied += sum(applied)
    add_pet_attr_point_allocations(pet, tuple(applied))  # type: ignore
    refresh_pet_derived_stats(pet)
    return tuple(applied)  # type: ignore


def reset_pet_attr_points(pet: PetInfo) -> int:
    normalize_pet_attr_point_pool(pet)
    allowed = total_pet_attr_points_for_level(pet.level)
    allocations = pet_attr_point_allocations(pet)
    base_stats = pet_base_stats_without_allocations(pet)
    removed = sum(allocations)
    pet.attr_point_applied = 0
    pet.attr_point_remain = allowed
    set_pet_attr_point_allocations(pet, (0, 0, 0, 0, 0))
    set_pet_stats_from_base(pet, base_stats, grow_value=pet.grow_value)
    pet.flag |= PET_RESET_ATTRIBUTE_FLAG
    refresh_pet_derived_stats(pet)
    return removed


def reset_pet_skills_for_reincarnation(pet: PetInfo) -> None:
    pet.skills = tuple(
        stored_pet_skill_for_context(
            pet,
            skill.skill_id,
            PET_REINCARNATION_SKILL_LEVEL,
            pet_skill_reincarnation_exp(pet, skill),
        )
        for skill in pet.skills
    )


def required_pet_reincarnation_level(reincarnation_degree: int) -> int:
    return min(
        PET_REINCARNATION_MAX_REQUIRED_LEVEL,
        PET_REINCARNATION_BASE_LEVEL
        + max(0, int(reincarnation_degree)) * PET_REINCARNATION_LEVEL_STEP,
    )


def has_pet_reincarnation_skill(role_skills: Dict[int, RoleSkill]) -> bool:
    return PET_REINCARNATION_ROLE_SKILL_ID in role_skills


def is_pet_reincarnation_level_met(pet: PetInfo) -> bool:
    return pet.level >= required_pet_reincarnation_level(pet.reincarnation_degree)


def can_pet_reincarnate(role_skills: Dict[int, RoleSkill], pet: PetInfo) -> bool:
    if not has_pet_reincarnation_skill(role_skills):
        return False
    if pet.reincarnation_degree >= PET_REINCARNATION_MAX_DEGREE:
        return False
    return is_pet_reincarnation_level_met(pet)


def pet_reincarnation_growth_after(grow_value: int) -> int:
    grow_value = max(0, int(grow_value))
    return (
        grow_value
        * PET_REINCARNATION_GROWTH_NUMERATOR
        // PET_REINCARNATION_GROWTH_DENOMINATOR
    )


def pet_reincarnation_growth_bonus(grow_value: int) -> int:
    grow_value = max(0, int(grow_value))
    return max(0, pet_reincarnation_growth_after(grow_value) - grow_value)


def normalize_role_progress(profile: RoleProfile) -> bool:
    previous = (
        profile.remaining_points,
        profile.health,
        profile.mana,
        profile.max_health,
        profile.max_mana,
        profile.attack,
        profile.defense,
        profile.magic_defense,
        profile.speed,
        profile.spirit,
        profile.recovery,
        profile.hit,
        profile.dodge,
        profile.critical,
        profile.counter,
    )
    changed = False
    if profile.level < 1:
        profile.level = 1
        changed = True
    if is_legacy_test_role_profile(profile):
        apply_base_role_stats(profile)
        changed = True
    refresh_role_derived_stats(profile)
    recalculate_remaining_points(profile)
    current = (
        profile.remaining_points,
        profile.health,
        profile.mana,
        profile.max_health,
        profile.max_mana,
        profile.attack,
        profile.defense,
        profile.magic_defense,
        profile.speed,
        profile.spirit,
        profile.recovery,
        profile.hit,
        profile.dodge,
        profile.critical,
        profile.counter,
    )
    return changed or current != previous


def normalize_role_runtime_status(profile: RoleProfile) -> bool:
    if profile.status == PERSON_NORMAL_STATUS_FREE:
        return False
    profile.status = PERSON_NORMAL_STATUS_FREE
    return True


def reset_create_stone_attribute(profile: RoleProfile) -> None:
    profile.earth = 0
    profile.water = 0
    profile.fire = 0
    profile.wind = 0


def get_initial_honor_id_for_profession(profession: int) -> int:
    return PROFESSION_INITIAL_HONOR_IDS.get(profession, DEFAULT_HONOR_ID)


def get_legacy_initial_honor_id_for_profession(profession: int) -> int:
    return LEGACY_PROFESSION_INITIAL_HONOR_IDS.get(profession, 0)


def parse_attr_point_request(body: bytes) -> Tuple[int, int, int, int, int]:
    if len(body) >= 20:
        return tuple(read_uint(body, index * 4, 0) for index in range(5))  # type: ignore
    return tuple(read_ushort(body, index * 2, 0) for index in range(5))  # type: ignore


def parse_walk_request(body: bytes) -> Tuple[int, int, int, int, int]:
    if len(body) >= 28:
        (
            _start_x,
            _start_y,
            end_x,
            end_y,
            step,
            direction,
            walk_type,
            _reserved,
            _timer,
        ) = struct.unpack(">hhIIhIIhI", body[:28])
        return end_x, end_y, step, direction, walk_type

    pos_x = read_uint(body, 0, INITIAL_POS_X)
    pos_y = read_uint(body, 4, INITIAL_POS_Y)
    direction = read_uint(body, 8, 0)
    walk_type = read_uint(body, 12, 0)
    return pos_x, pos_y, 0, direction, walk_type


def protocol_byte(value: int, default: int = 0) -> int:
    if -128 <= int(value) <= 127:
        return int(value)
    return default


def protocol_ubyte(value: int, default: int = 0) -> int:
    if 0 <= int(value) <= 255:
        return int(value)
    return default


def protocol_ushort(value: int, default: int = 0) -> int:
    if 0 <= int(value) <= 65535:
        return int(value)
    return default


def protocol_uint(value: int, default: int = 0) -> int:
    if 0 <= int(value) <= 0xFFFFFFFF:
        return int(value)
    return default


def protocol_uint_field(name: str, value: int, default: int = 0) -> int:
    packed_value = protocol_uint(value, default)
    if packed_value != int(value):
        logging.warning(
            "protocol uint field out of range name=%s value=%s default=%s",
            name,
            value,
            packed_value,
        )
    return packed_value


def protocol_mall_money(value: int) -> int:
    return protocol_uint_field("mall_money", max(0, int(value)) * 100, 0xFFFFFFFF)


def read_task_buffer(body: bytes, offset: int) -> bytes:
    if offset < 0 or offset >= len(body):
        return b"\x00" * TASK_BUFFER_LEN
    return normalize_task_buffer(body[offset : offset + TASK_BUFFER_LEN])


def normalize_task_buffer(buffer_data: bytes) -> bytes:
    return buffer_data[:TASK_BUFFER_LEN].ljust(TASK_BUFFER_LEN, b"\x00")


def get_task_buffer_finished_node(buffer_data: bytes) -> int:
    buffer_data = normalize_task_buffer(buffer_data)
    return buffer_data[0] if buffer_data else 0


def get_task_buffer_step_ids(buffer_data: bytes) -> Set[int]:
    buffer_data = normalize_task_buffer(buffer_data)
    return {
        step_id
        for step_id in buffer_data[1 : 1 + TASK_BUFFER_MAX_STEPS]
        if step_id > 0
    }


def get_task_reward_candidate_node_ids(
    state: TaskState,
    parent_nodes_by_task: TaskParentNodeMap,
) -> Tuple[int, ...]:
    candidates: List[int] = []

    def add_node(node_id: int) -> None:
        if node_id > 0 and node_id not in candidates:
            candidates.append(node_id)

    add_node(state.cur_node_id)
    add_node(get_task_buffer_finished_node(state.buffer))
    for step_id in sorted(get_task_buffer_step_ids(state.buffer)):
        add_node(step_id)

    parent_nodes = parent_nodes_by_task.get(state.task_id, {})
    index = 0
    while index < len(candidates):
        for parent_id in parent_nodes.get(candidates[index], ()):
            add_node(parent_id)
        index += 1

    return tuple(candidates)


def read_task_buffer_monster_id(buffer_data: bytes) -> int:
    buffer_data = normalize_task_buffer(buffer_data)
    offset = TASK_BUFFER_MONSTER_ID_OFFSET
    if offset + 4 > len(buffer_data):
        return 0
    return struct.unpack(">I", buffer_data[offset : offset + 4])[0]


def read_task_buffer_monster_count(buffer_data: bytes) -> int:
    buffer_data = normalize_task_buffer(buffer_data)
    if TASK_BUFFER_MONSTER_COUNT_OFFSET >= len(buffer_data):
        return 0
    return buffer_data[TASK_BUFFER_MONSTER_COUNT_OFFSET]


def read_task_buffer_monster_target_count(buffer_data: bytes) -> int:
    buffer_data = normalize_task_buffer(buffer_data)
    if TASK_BUFFER_MONSTER_TARGET_COUNT_OFFSET >= len(buffer_data):
        return 0
    return buffer_data[TASK_BUFFER_MONSTER_TARGET_COUNT_OFFSET]


def set_task_buffer_monster_progress(
    buffer_data: bytes,
    monster_id: int,
    monster_count: int,
    monster_target_count: int,
) -> bytes:
    buffer_bytes = bytearray(normalize_task_buffer(buffer_data))
    struct.pack_into(
        ">I",
        buffer_bytes,
        TASK_BUFFER_MONSTER_ID_OFFSET,
        protocol_uint(monster_id),
    )
    buffer_bytes[TASK_BUFFER_MONSTER_COUNT_OFFSET] = protocol_ubyte(monster_count)
    buffer_bytes[TASK_BUFFER_MONSTER_TARGET_COUNT_OFFSET] = protocol_ubyte(
        monster_target_count
    )
    return bytes(buffer_bytes)


def read_int_attr(element: ET.Element, name: str, default: int = 0) -> int:
    value = element.get(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def parse_parent_node_ids(value: str) -> Tuple[int, ...]:
    parent_ids: List[int] = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            parent_ids.append(int(part))
        except ValueError:
            continue
    return tuple(parent_ids)


def load_task_battle_conditions(
    task_dir: str = TASK_XML_DIR,
) -> Dict[int, Tuple[TaskBattleCondition, ...]]:
    conditions_by_battle_id: Dict[int, List[TaskBattleCondition]] = {}
    if not os.path.isdir(task_dir):
        logging.warning("task xml dir missing %s", task_dir)
        return {}

    for filename in sorted(os.listdir(task_dir)):
        if not filename.lower().endswith(".xml") or filename == "sample.xml":
            continue
        path = os.path.join(task_dir, filename)
        try:
            root = ET.parse(path).getroot()
        except Exception as exc:
            logging.debug("skip malformed task xml %s: %s", path, exc)
            continue

        task_id = read_int_attr(root, "ID")
        if task_id <= 0:
            continue
        for step in root.findall(".//Step"):
            node_id = read_int_attr(step, "ID")
            if node_id <= 0:
                continue
            parent_node_ids = parse_parent_node_ids(step.get("ParentList", ""))
            for battle in step.findall("./Condition/Battle"):
                battle_id = read_int_attr(battle, "ID")
                target_count = max(1, read_int_attr(battle, "Count", 1))
                if battle_id <= 0:
                    continue
                conditions_by_battle_id.setdefault(battle_id, []).append(
                    TaskBattleCondition(
                        task_id=task_id,
                        node_id=node_id,
                        parent_node_ids=parent_node_ids,
                        battle_id=battle_id,
                        target_count=target_count,
                    )
                )

    logging.info(
        "loaded task battle conditions for %s battle ids",
        len(conditions_by_battle_id),
    )
    return {
        battle_id: tuple(conditions)
        for battle_id, conditions in conditions_by_battle_id.items()
    }


def load_task_parent_nodes(task_dir: str = TASK_XML_DIR) -> TaskParentNodeMap:
    parent_nodes_by_task: TaskParentNodeMap = {}
    if not os.path.isdir(task_dir):
        logging.warning("task xml dir missing %s", task_dir)
        return parent_nodes_by_task

    for filename in sorted(os.listdir(task_dir)):
        if not filename.lower().endswith(".xml") or filename == "sample.xml":
            continue
        path = os.path.join(task_dir, filename)
        try:
            root = ET.parse(path).getroot()
        except Exception as exc:
            logging.debug("skip malformed task xml %s: %s", path, exc)
            continue

        task_id = read_int_attr(root, "ID")
        if task_id <= 0:
            continue
        parent_nodes: Dict[int, Tuple[int, ...]] = {}
        for step in root.findall(".//Step"):
            node_id = read_int_attr(step, "ID")
            if node_id <= 0:
                continue
            parent_node_ids = tuple(
                parent_id
                for parent_id in parse_parent_node_ids(step.get("ParentList", ""))
                if parent_id > 0
            )
            if parent_node_ids:
                parent_nodes[node_id] = parent_node_ids
        if parent_nodes:
            parent_nodes_by_task[task_id] = parent_nodes

    logging.info("loaded task parent nodes for %s tasks", len(parent_nodes_by_task))
    return parent_nodes_by_task


def is_task_battle_condition_active(
    state: TaskState,
    condition: TaskBattleCondition,
) -> bool:
    if state.cur_node_id == condition.node_id:
        return True
    if condition.node_id in get_task_buffer_step_ids(state.buffer):
        return True
    finished_node_id = get_task_buffer_finished_node(state.buffer)
    if not condition.parent_node_ids:
        return False
    if state.cur_node_id in condition.parent_node_ids:
        return True
    if finished_node_id in condition.parent_node_ids:
        return True
    return 0 in condition.parent_node_ids and state.cur_node_id == 0


def merge_claimed_task_rewards(reward_parts: Tuple[TaskReward, ...]) -> TaskReward:
    item_counts: Dict[int, int] = {}
    equip_counts: Dict[int, int] = {}
    pet_counts: Dict[int, int] = {}
    role_skill_levels: Dict[int, int] = {}
    honor_ids: Set[int] = set()
    application_flags = 0
    role_exp = 0
    exp_tree = 0
    skill_tree_exp = 0
    xiaomee = 0
    for reward in reward_parts:
        role_exp += reward.role_exp
        exp_tree += reward.exp_tree
        skill_tree_exp += reward.skill_tree_exp
        xiaomee += reward.xiaomee
        for item_id, count in reward.item_counts:
            item_counts[item_id] = item_counts.get(item_id, 0) + count
        for item_id, count in reward.equip_counts:
            equip_counts[item_id] = equip_counts.get(item_id, 0) + count
        for type_id, count in reward.pet_counts:
            pet_counts[type_id] = pet_counts.get(type_id, 0) + count
        for skill_id, level in reward.role_skill_levels:
            role_skill_levels[skill_id] = max(role_skill_levels.get(skill_id, 0), level)
        honor_ids.update(reward.honor_ids)
        application_flags |= reward.application_flags
    return TaskReward(
        role_exp=role_exp,
        exp_tree=exp_tree,
        skill_tree_exp=skill_tree_exp,
        xiaomee=xiaomee,
        item_counts=tuple(sorted(item_counts.items())),
        equip_counts=tuple(sorted(equip_counts.items())),
        pet_counts=tuple(sorted(pet_counts.items())),
        role_skill_levels=tuple(sorted(role_skill_levels.items())),
        honor_ids=tuple(sorted(honor_ids)),
        application_flags=application_flags,
    )


def merge_task_rewards(
    rewards: Dict[Tuple[int, int, int], TaskReward],
    task_id: int,
    node_id: int,
    output_id: int,
    reward: TaskReward,
) -> None:
    if (
        reward.role_exp <= 0
        and reward.exp_tree <= 0
        and reward.skill_tree_exp <= 0
        and reward.xiaomee <= 0
        and not reward.item_counts
        and not reward.equip_counts
        and not reward.pet_counts
        and not reward.role_skill_levels
        and not reward.honor_ids
        and reward.application_flags <= 0
    ):
        return
    current = rewards.get((task_id, node_id, output_id))
    if current is None:
        rewards[(task_id, node_id, output_id)] = reward
        return
    item_counts: Dict[int, int] = {}
    for item_id, count in current.item_counts + reward.item_counts:
        item_counts[item_id] = item_counts.get(item_id, 0) + count
    equip_counts: Dict[int, int] = {}
    for item_id, count in current.equip_counts + reward.equip_counts:
        equip_counts[item_id] = equip_counts.get(item_id, 0) + count
    pet_counts: Dict[int, int] = {}
    for type_id, count in current.pet_counts + reward.pet_counts:
        pet_counts[type_id] = pet_counts.get(type_id, 0) + count
    role_skill_levels: Dict[int, int] = {}
    for skill_id, level in current.role_skill_levels + reward.role_skill_levels:
        role_skill_levels[skill_id] = max(role_skill_levels.get(skill_id, 0), level)
    honor_ids = set(current.honor_ids)
    honor_ids.update(reward.honor_ids)
    rewards[(task_id, node_id, output_id)] = TaskReward(
        role_exp=current.role_exp + reward.role_exp,
        exp_tree=current.exp_tree + reward.exp_tree,
        skill_tree_exp=current.skill_tree_exp + reward.skill_tree_exp,
        xiaomee=current.xiaomee + reward.xiaomee,
        item_counts=tuple(sorted(item_counts.items())),
        equip_counts=tuple(sorted(equip_counts.items())),
        pet_counts=tuple(sorted(pet_counts.items())),
        role_skill_levels=tuple(sorted(role_skill_levels.items())),
        honor_ids=tuple(sorted(honor_ids)),
        application_flags=current.application_flags | reward.application_flags,
    )


def load_task_rewards(
    path: str = TASK_SUMMARY_XML_PATH,
) -> Dict[Tuple[int, int, int], TaskReward]:
    rewards: Dict[Tuple[int, int, int], TaskReward] = {}
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        logging.warning("failed to load task rewards %s: %s", path, exc)
        return rewards

    for task in root.findall(".//Tasks/Task"):
        task_id = read_int_attr(task, "ID")
        if task_id <= 0:
            continue
        for node in task.findall("Node"):
            node_id = read_int_attr(node, "ID")
            if node_id <= 0:
                continue
            for out_item in node.findall("OutItem"):
                out_id = read_int_attr(out_item, "ID")
                if out_id <= 0:
                    continue
                role_exp = 0
                exp_tree = 0
                skill_tree_exp = 0
                xiaomee = 0
                item_counts: Dict[int, int] = {}
                equip_counts: Dict[int, int] = {}
                pet_counts: Dict[int, int] = {}
                role_skill_levels: Dict[int, int] = {}
                honor_ids: Set[int] = set()
                application_flags = 0
                for item in out_item.findall("Item"):
                    out_type = read_int_attr(item, "OutType")
                    item_id = read_int_attr(item, "ItemId")
                    count = max(0, read_int_attr(item, "Count", 1))
                    if count <= 0:
                        continue
                    if out_type == TASK_OUTPUT_TYPE_APPLICATION:
                        application_flags |= count
                        continue
                    if item_id <= 0:
                        continue
                    if out_type == TASK_OUTPUT_TYPE_PERSON_PROPERTY:
                        if item_id == TASK_PERSON_PROP_EXP_UNASSIGN:
                            role_exp += count
                        elif item_id == TASK_PERSON_PROP_EXP_ASSIGN:
                            exp_tree += count
                        elif item_id == TASK_PERSON_PROP_SKILL_EXP_UNASSIGN:
                            skill_tree_exp += count
                        elif item_id == TASK_PERSON_PROP_XIAOMEE:
                            xiaomee += count
                    elif out_type in (TASK_OUTPUT_TYPE_ITEM, TASK_OUTPUT_TYPE_TEMP_ITEM):
                        item_counts[item_id] = item_counts.get(item_id, 0) + count
                    elif out_type == TASK_OUTPUT_TYPE_EQUIP:
                        equip_counts[item_id] = equip_counts.get(item_id, 0) + count
                    elif out_type == TASK_OUTPUT_TYPE_PET:
                        pet_counts[item_id] = pet_counts.get(item_id, 0) + count
                    elif out_type == TASK_OUTPUT_TYPE_ROLE_SKILL:
                        role_skill_levels[item_id] = max(
                            role_skill_levels.get(item_id, 0),
                            count,
                        )
                    elif out_type == TASK_OUTPUT_TYPE_HONOR:
                        honor_ids.add(item_id)
                merge_task_rewards(
                    rewards,
                    task_id,
                    node_id,
                    out_id,
                    TaskReward(
                        role_exp=role_exp,
                        exp_tree=exp_tree,
                        skill_tree_exp=skill_tree_exp,
                        xiaomee=xiaomee,
                        item_counts=tuple(sorted(item_counts.items())),
                        equip_counts=tuple(sorted(equip_counts.items())),
                        pet_counts=tuple(sorted(pet_counts.items())),
                        role_skill_levels=tuple(sorted(role_skill_levels.items())),
                        honor_ids=tuple(sorted(honor_ids)),
                        application_flags=application_flags,
                    ),
                )

    logging.info("loaded task rewards for %s task nodes", len(rewards))
    return rewards


def load_level_exp_values(path: str = LEVEL_EXP_XML_PATH) -> Tuple[int, ...]:
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        logging.warning("failed to load level exp %s: %s", path, exc)
        return tuple([0] + [index * index * 16 for index in range(1, 120)])

    values: List[int] = []
    for item in root.findall("item"):
        exp_text = item.get("exp")
        if exp_text is None:
            continue
        try:
            values.append(max(0, int(exp_text)))
        except ValueError:
            continue
    if not values:
        return tuple([0] + [index * index * 16 for index in range(1, 120)])
    return tuple(values)


LEVEL_EXP_VALUES = load_level_exp_values()


def total_level_exp(level: int) -> int:
    level = max(1, int(level))
    count = min(level, len(LEVEL_EXP_VALUES))
    total_exp = sum(LEVEL_EXP_VALUES[:count])
    if level > count:
        last = LEVEL_EXP_VALUES[-1] if LEVEL_EXP_VALUES else 0
        total_exp += (level - count) * last
    return total_exp


def total_pet_level_exp(level: int, reincarnation_degree: int) -> int:
    base_exp = total_level_exp(level)
    if reincarnation_degree <= 0:
        return base_exp
    return int(base_exp * (1.2 ** max(0, int(reincarnation_degree))))


def level_from_total_exp(
    experience: int, reincarnation_degree: int = 0, max_level: int = PET_MAX_LEVEL
) -> int:
    experience = max(0, int(experience))
    max_level = max(1, int(max_level))
    level = 1
    for next_level in range(2, max_level + 1):
        if experience < total_pet_level_exp(next_level, reincarnation_degree):
            break
        level = next_level
    return level


def load_task_end_nodes(path: str = TASK_SUMMARY_XML_PATH) -> Dict[int, Set[int]]:
    end_nodes: Dict[int, Set[int]] = {}
    try:
        tree = ET.parse(path)
    except Exception as exc:
        logging.warning("failed to load task summary %s: %s", path, exc)
        return {INITIAL_TASK_ID: {1}}

    root = tree.getroot()
    for task in root.findall(".//Tasks/Task"):
        task_id_text = task.get("ID")
        if not task_id_text:
            continue
        try:
            task_id = int(task_id_text)
        except ValueError:
            continue

        for node in task.findall("Node"):
            if node.get("IsEnd") != "1":
                continue
            node_id_text = node.get("ID")
            if not node_id_text:
                continue
            try:
                node_id = int(node_id_text)
            except ValueError:
                continue
            end_nodes.setdefault(task_id, set()).add(node_id)

    end_nodes.setdefault(INITIAL_TASK_ID, {1})
    logging.info("loaded terminal task nodes for %s tasks", len(end_nodes))
    return end_nodes


def is_valid_map_position(pos_x: int, pos_y: int) -> bool:
    return 0 < pos_x <= MAX_MAP_POS and 0 < pos_y <= MAX_MAP_POS


def is_valid_map_id(map_id: int) -> bool:
    return map_id > 0 and os.path.exists(os.path.join(MAP_XML_DIR, f"{map_id}.xml"))


def get_map_default_position(map_id: int) -> Tuple[int, int]:
    path = os.path.join(MAP_XML_DIR, f"{map_id}.xml")
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return INITIAL_POS_X, INITIAL_POS_Y

    transport = root.find("transport")
    if transport is not None:
        int_pos = transport.get("intPos", "")
        parts = int_pos.split(",", 1)
        if len(parts) == 2:
            try:
                pos_x = int(float(parts[0]))
                pos_y = int(float(parts[1]))
            except ValueError:
                pos_x = INITIAL_POS_X
                pos_y = INITIAL_POS_Y
            if is_valid_map_position(pos_x, pos_y):
                return pos_x, pos_y
    return INITIAL_POS_X, INITIAL_POS_Y


def parse_change_cloth_request(body: bytes) -> Tuple[Tuple[int, int, int], ...]:
    if len(body) < 4:
        return ()

    count = read_uint(body, 0, 0)
    offset = 4
    remaining = len(body) - offset
    if count == 0:
        return ()

    item_len = 10
    if remaining >= count * 12:
        item_len = 12
    elif remaining < count * 10:
        logging.warning("invalid change cloth body len=%s count=%s", len(body), count)
        return ()

    items = []
    for _index in range(count):
        unique_id = read_uint(body, offset, 0)
        good_id = read_uint(body, offset + 4, 0)
        if item_len == 12:
            level = read_uint(body, offset + 8, 0)
        else:
            level = struct.unpack(">H", body[offset + 8 : offset + 10])[0]
        items.append((unique_id, good_id, level))
        offset += item_len
    return tuple(items)


def next_equip_grid_id(equips: Dict[int, EquipItem]) -> int:
    used = {equip.grid_id for equip in equips.values()}
    grid_id = 1
    while grid_id in used:
        grid_id += 1
    return grid_id


def next_equip_unique_id(equips: Dict[int, EquipItem]) -> int:
    unique_id = int(time.time() * 1000) & 0x7FFFFFFF
    while unique_id in equips:
        unique_id += 1
    return unique_id


def next_item_grid_id(stacks: Dict[int, ItemStack]) -> int:
    used = {stack.grid_id for stack in stacks.values()}
    grid_id = 1
    while grid_id in used:
        grid_id += 1
    return grid_id


def next_pet_id(pets: Dict[int, PetInfo]) -> int:
    pet_id = 1
    while pet_id in pets:
        pet_id += 1
    return pet_id


def is_mall_equip_item(item_id: int) -> bool:
    return 80000 <= item_id < 200000


_COMMODITY_ITEMS: Optional[Dict[int, Tuple[Tuple[int, ...], Tuple[int, ...]]]] = None
_MALL_ITEM_INFOS: Optional[Dict[int, MallCommodityInfo]] = None
_EQUIP_STATS: Optional[Dict[int, Dict[int, EquipStats]]] = None
_EQUIP_PARTS: Optional[Dict[int, int]] = None
_PROFESSION_INITIAL_CLOTHES: Optional[Dict[int, Tuple[int, ...]]] = None
_TITLE_STATS: Optional[Dict[int, TitleStats]] = None
_PET_METADATA: Optional[Dict[int, PetMetadata]] = None
_PET_STYLE_IDS: Optional[Dict[int, int]] = None
_PET_TALENT_SKILL_IDS: Optional[Dict[int, Tuple[int, ...]]] = None
_ROLE_STUDY_SKILLS: Optional[Dict[int, RoleSkill]] = None
_SKILL_METADATA: Optional[Dict[int, SkillMetadata]] = None
_BATTLE_ACTION_METADATA: Optional[Dict[int, BattleActionMetadata]] = None
_EQUIP_WEAPONS: Optional[Dict[int, int]] = None
_MAP_MONSTER_SPAWNS: Optional[Dict[int, Tuple[MapMonsterSpawn, ...]]] = None
_MONSTER_TYPE_BY_GROUP: Optional[Dict[int, int]] = None
_MONSTER_COUNT_BY_GROUP: Optional[Dict[int, int]] = None
_BEAST_GROUP_MONSTERS: Optional[Dict[Tuple[int, int], Tuple[BeastGroupMonster, ...]]] = None
_MAP_MONSTER_LEVELS: Optional[Dict[Tuple[int, int], Tuple[int, ...]]] = None
_MONSTER_LEVELS_BY_TYPE: Optional[Dict[int, Tuple[int, ...]]] = None
_MAP_RANDOM_MONSTER_TYPES: Optional[Dict[int, Tuple[int, ...]]] = None
_MAP_RANDOM_MONSTER_COUNTS: Optional[Dict[int, Tuple[int, int]]] = None
_MAP_RANDOM_WALK_STEPS: Optional[Dict[int, Tuple[int, int]]] = None
_MAP_MONSTER_TYPES: Optional[Dict[int, int]] = None


def parse_int_attr(element: ET.Element, names: Tuple[str, ...], default: int = 0) -> int:
    for name in names:
        value = element.get(name)
        if value not in (None, ""):
            try:
                return int(value)
            except ValueError:
                return default
    return default


def parse_first_int(value: Optional[str], default: int = 0) -> int:
    for part in (value or "").replace(",", " ").split():
        try:
            return int(part, 0)
        except ValueError:
            continue
    return default


def parse_first_int_attr(element: ET.Element, names: Tuple[str, ...], default: int = 0) -> int:
    for name in names:
        value = element.get(name)
        if value not in (None, ""):
            return parse_first_int(value, default)
    return default


def parse_int_list_attr(value: str) -> Tuple[int, ...]:
    return tuple(int(part) for part in value.split() if part.isdigit())


def choose_from_values(values: Tuple[int, ...], default: int = 1) -> int:
    candidates = tuple(value for value in values if value > 0)
    if not candidates:
        return max(1, int(default))
    return secrets.choice(candidates)


def choose_from_weighted_values(values: Tuple[Tuple[int, int], ...], default: int) -> int:
    candidates = tuple((value, max(1, weight)) for value, weight in values if value > 0 and weight > 0)
    if not candidates:
        return default
    total_weight = sum(weight for _, weight in candidates)
    needle = secrets.randbelow(total_weight)
    running_weight = 0
    for value, weight in candidates:
        running_weight += weight
        if needle < running_weight:
            return value
    return candidates[-1][0]


def choose_level_from_range(values: Tuple[int, ...], default: int = 1) -> int:
    candidates = tuple(value for value in values if value > 0)
    if not candidates:
        return max(1, int(default))
    if len(candidates) >= 2:
        low = min(candidates[0], candidates[1])
        high = max(candidates[0], candidates[1])
        return secrets.randbelow(high - low + 1) + low
    return candidates[0]


_SKILL_DAMAGE_RATIO_PATTERN = re.compile(r"\u9020\u6210\s*([0-9]+(?:\.[0-9]+)?)\s*\u500d")
_SKILL_ATTACK_BOOST_PATTERN = re.compile(
    r"(?:\u63d0\u5347|\u63d0\u9ad8)\s*([0-9]+)%\s*\u7269\u7406\u653b\u51fb\u529b"
)


def parse_skill_damage_ratio(desc: Optional[str]) -> float:
    text = desc or ""
    damage_match = _SKILL_DAMAGE_RATIO_PATTERN.search(text)
    if damage_match is not None:
        return max(0.0, float(damage_match.group(1)))

    boost_match = _SKILL_ATTACK_BOOST_PATTERN.search(text)
    if boost_match is not None:
        return max(0.0, 1.0 + float(boost_match.group(1)) / 100.0)

    return 1.0


def parse_skill_damage_ratios(skill_node: ET.Element) -> Tuple[float, ...]:
    ratios = [1.0] * 10
    has_level = False
    for level_node in skill_node.findall("Lv"):
        level = parse_int_attr(level_node, ("SkillLevel",), 0)
        if level <= 0:
            continue
        has_level = True
        index = min(level, len(ratios)) - 1
        ratios[index] = parse_skill_damage_ratio(level_node.get("Desc"))
    if not has_level:
        return ()
    return tuple(ratios)


def get_battle_action_metadata_map() -> Dict[int, BattleActionMetadata]:
    global _BATTLE_ACTION_METADATA
    if _BATTLE_ACTION_METADATA is not None:
        return _BATTLE_ACTION_METADATA

    metadata: Dict[int, BattleActionMetadata] = {}
    if os.path.exists(BATTLE_ACTION_LIST_XML_PATH):
        try:
            root = ET.parse(BATTLE_ACTION_LIST_XML_PATH).getroot()
            for action_node in root.findall(".//Action"):
                action_id = parse_int_attr(action_node, ("ID",), 0)
                if action_id <= 0 or action_id in metadata:
                    continue
                metadata[action_id] = BattleActionMetadata(
                    action_type=parse_int_attr(action_node, ("Type",), 0),
                    apply_target=parse_int_attr(action_node, ("ApplyTarget",), 0),
                    apply_avatar=parse_int_attr(action_node, ("ApplyAvatar",), 0),
                    earth=parse_int_attr(action_node, ("Earth",), 0),
                    water=parse_int_attr(action_node, ("Water",), 0),
                    fire=parse_int_attr(action_node, ("Fire",), 0),
                    wind=parse_int_attr(action_node, ("Wind",), 0),
                )
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning(
                "failed to load battle action xml %s: %s",
                BATTLE_ACTION_LIST_XML_PATH,
                exc,
            )

    _BATTLE_ACTION_METADATA = metadata
    return _BATTLE_ACTION_METADATA


def get_battle_action_metadata(action_id: int) -> Optional[BattleActionMetadata]:
    return get_battle_action_metadata_map().get(action_id)


def choose_monster_battle_action(type_id: int) -> int:
    metadata = get_pet_metadata(type_id)
    defense_skills = get_monster_defense_skill_ids(type_id)
    if defense_skills and secrets.randbelow(5) == 0:
        return choose_from_values(defense_skills, defense_skills[0])
    skill_weights = tuple(
        (skill_id, weight)
        for skill_id, weight in metadata.battle_skill_weights
        if is_usable_monster_battle_skill(skill_id)
    )
    if not skill_weights:
        return BATTLE_PET_STANDBY_SKILL_ID
    return choose_from_weighted_values(skill_weights, BATTLE_PET_STANDBY_SKILL_ID)


def get_monster_battle_skill_ids(type_id: int) -> Tuple[int, ...]:
    metadata = get_pet_metadata(type_id)
    skill_ids = [
        skill_id
        for skill_id, _ in metadata.battle_skill_weights
        if is_usable_monster_battle_skill(skill_id)
    ]
    if not skill_ids:
        skill_ids = [BATTLE_PET_STANDBY_SKILL_ID]
    return tuple(skill_ids[:127])


def get_monster_defense_skill_ids(type_id: int) -> Tuple[int, ...]:
    metadata = get_pet_metadata(type_id)
    return tuple(
        skill_id
        for skill_id, _ in metadata.battle_skill_weights
        if is_monster_defense_battle_skill(skill_id)
    )


def is_usable_monster_battle_skill(skill_id: int) -> bool:
    if skill_id == BATTLE_PET_BASE_SKILL_IDS[0]:
        return False
    metadata = get_battle_action_metadata(skill_id)
    if metadata is None:
        return False
    if metadata.action_type in (
        BATTLE_ACTION_TYPE_DEFENSE,
        BATTLE_ACTION_TYPE_STATE_DEFENSE,
        BATTLE_ACTION_TYPE_DEFENSE_STATE,
        BATTLE_ACTION_TYPE_STANDBY,
    ):
        return False
    return True


def is_monster_defense_battle_skill(skill_id: int) -> bool:
    metadata = get_battle_action_metadata(skill_id)
    if metadata is None:
        return False
    return metadata.action_type in (
        BATTLE_ACTION_TYPE_DEFENSE,
        BATTLE_ACTION_TYPE_STATE_DEFENSE,
        BATTLE_ACTION_TYPE_DEFENSE_STATE,
    )


def get_map_monster_level_values(map_id: int, type_id: int) -> Tuple[int, ...]:
    return get_map_monster_level_map().get((map_id, type_id), ())


def get_monster_level_values(type_id: int) -> Tuple[int, ...]:
    if _MONSTER_LEVELS_BY_TYPE is None:
        get_map_monster_level_map()
    return (_MONSTER_LEVELS_BY_TYPE or {}).get(type_id, ())


def get_map_random_monster_types(map_id: int) -> Tuple[int, ...]:
    if _MAP_RANDOM_MONSTER_TYPES is None:
        get_map_monster_level_map()
    return (_MAP_RANDOM_MONSTER_TYPES or {}).get(map_id, ())


def get_map_random_monster_count_range(map_id: int) -> Tuple[int, int]:
    if _MAP_RANDOM_MONSTER_COUNTS is None:
        get_map_monster_level_map()
    return (_MAP_RANDOM_MONSTER_COUNTS or {}).get(
        map_id,
        (DEFAULT_BATTLE_MONSTER_COUNT, DEFAULT_BATTLE_MONSTER_COUNT),
    )


def get_map_random_walk_step_range(map_id: int) -> Tuple[int, int]:
    if _MAP_RANDOM_WALK_STEPS is None:
        get_map_monster_level_map()
    return (_MAP_RANDOM_WALK_STEPS or {}).get(map_id, (0, 0))


def choose_map_random_walk_step(map_id: int) -> int:
    if get_map_monster_type(map_id) != MAP_MONSTER_TYPE_UNVISIBLE_MONSTER:
        return 0
    if not get_map_random_monster_types(map_id):
        return 0
    base_step, random_step = get_map_random_walk_step_range(map_id)
    if base_step <= 0 and random_step <= 0:
        return 0
    return max(1, base_step + secrets.randbelow(max(0, random_step) + 1))


def load_map_monster_level_config(
    xml_path: str,
    levels_by_map_type: Dict[Tuple[int, int], Tuple[int, ...]],
    levels_by_type: Dict[int, Set[int]],
    types_by_map: Dict[int, List[int]],
    count_ranges_by_map: Dict[int, Tuple[int, int]],
    walk_steps_by_map: Dict[int, Tuple[int, int]],
) -> None:
    if not os.path.exists(xml_path):
        return
    try:
        root = ET.parse(xml_path).getroot()
        for map_node in root.findall("Map"):
            map_id = parse_int_attr(map_node, ("ID", "MapID"), 0)
            if map_id <= 0:
                continue
            base_step = max(0, parse_int_attr(map_node, ("BasicValue",), 0))
            random_step = max(0, parse_int_attr(map_node, ("RandomValue",), 0))
            if base_step > 0 or random_step > 0:
                walk_steps_by_map[map_id] = (base_step, random_step)
            min_count = max(1, parse_int_attr(map_node, ("MinBeastCnt",), DEFAULT_BATTLE_MONSTER_COUNT))
            max_count = max(min_count, parse_int_attr(map_node, ("MaxBeastCnt",), min_count))
            count_ranges_by_map[map_id] = (
                min(len(BATTLE_OPPONENT_POSITIONS), min_count),
                min(len(BATTLE_OPPONENT_POSITIONS), max_count),
            )
            for type_node in map_node.findall("Type"):
                type_id = normalize_beast_group_type_id(
                    parse_int_attr(type_node, ("ID", "TypeID"), 0)
                )
                levels = parse_int_list_attr(type_node.get("Lv", "") or "")
                levels = tuple(level for level in levels if level > 0)
                if type_id <= 0 or not levels:
                    continue
                levels_by_map_type[(map_id, type_id)] = levels
                levels_by_type.setdefault(type_id, set()).update(levels)
                map_types = types_by_map.setdefault(map_id, [])
                if type_id not in map_types:
                    map_types.append(type_id)
    except (ET.ParseError, OSError, ValueError) as exc:
        logging.warning("failed to load map monster levels %s: %s", xml_path, exc)


def get_map_monster_level_map() -> Dict[Tuple[int, int], Tuple[int, ...]]:
    global _MAP_MONSTER_LEVELS, _MONSTER_LEVELS_BY_TYPE
    global _MAP_RANDOM_MONSTER_TYPES, _MAP_RANDOM_MONSTER_COUNTS, _MAP_RANDOM_WALK_STEPS
    if _MAP_MONSTER_LEVELS is not None:
        return _MAP_MONSTER_LEVELS

    levels_by_map_type: Dict[Tuple[int, int], Tuple[int, ...]] = {}
    levels_by_type: Dict[int, Set[int]] = {}
    types_by_map: Dict[int, List[int]] = {}
    count_ranges_by_map: Dict[int, Tuple[int, int]] = {}
    walk_steps_by_map: Dict[int, Tuple[int, int]] = {}
    for xml_path in (MYMAPS_XML_PATH, MAP_XML_INFO_XML_PATH):
        load_map_monster_level_config(
            xml_path,
            levels_by_map_type,
            levels_by_type,
            types_by_map,
            count_ranges_by_map,
            walk_steps_by_map,
        )

    _MAP_MONSTER_LEVELS = levels_by_map_type
    _MONSTER_LEVELS_BY_TYPE = {
        type_id: tuple(sorted(levels))
        for type_id, levels in levels_by_type.items()
        if levels
    }
    _MAP_RANDOM_MONSTER_TYPES = {
        current_map_id: tuple(types)
        for current_map_id, types in types_by_map.items()
        if types
    }
    _MAP_RANDOM_MONSTER_COUNTS = count_ranges_by_map
    _MAP_RANDOM_WALK_STEPS = walk_steps_by_map
    return _MAP_MONSTER_LEVELS


def choose_monster_level(map_id: int, type_id: int, default: int = 1) -> int:
    levels = get_map_monster_level_values(map_id, type_id)
    if levels:
        return choose_from_values(levels, default)
    fallback_levels = tuple(level for level in get_monster_level_values(type_id) if level > 1)
    if fallback_levels:
        return min(fallback_levels)
    return max(1, int(default))


def get_map_monster_spawns(map_id: int) -> Tuple[MapMonsterSpawn, ...]:
    return get_map_monster_spawn_map().get(map_id, ())


def get_map_monster_type(map_id: int) -> int:
    return get_map_monster_type_map().get(map_id, MAP_MONSTER_TYPE_NO_MONSTER)


def load_map_monster_types(xml_path: str) -> Dict[int, int]:
    monster_types: Dict[int, int] = {}
    if not os.path.exists(xml_path):
        return monster_types

    try:
        root = ET.parse(xml_path).getroot()
        for map_node in root.findall("Map"):
            map_id = parse_int_attr(map_node, ("ID", "MapID"), 0)
            if map_id <= 0:
                continue
            monster_type = map_node.get("MonsterType")
            if monster_type in ("0", "1"):
                monster_types[map_id] = int(monster_type)
    except (ET.ParseError, OSError, ValueError) as exc:
        logging.warning("failed to load map monster types %s: %s", xml_path, exc)
    return monster_types


def get_map_monster_type_map() -> Dict[int, int]:
    global _MAP_MONSTER_TYPES
    if _MAP_MONSTER_TYPES is not None:
        return _MAP_MONSTER_TYPES

    monster_types: Dict[int, int] = {}
    monster_types.update(load_map_monster_types(MYMAPS_XML_PATH))
    monster_types.update(load_map_monster_types(MAP_XML_INFO_XML_PATH))

    _MAP_MONSTER_TYPES = monster_types
    return _MAP_MONSTER_TYPES


def should_send_map_monster_spawns(map_id: int) -> bool:
    return get_map_monster_type(map_id) != MAP_MONSTER_TYPE_UNVISIBLE_MONSTER


def get_monster_type_id_for_group(group_id: int) -> int:
    return get_monster_type_by_group().get(group_id, DEFAULT_BATTLE_MONSTER_TYPE_ID)


def get_monster_count_for_group(group_id: int) -> int:
    return max(1, min(5, get_monster_count_by_group().get(group_id, DEFAULT_BATTLE_MONSTER_COUNT)))


def get_map_monster_spawn(
    map_id: int,
    group_id: int,
    refresh_id: int = 0,
) -> Optional[MapMonsterSpawn]:
    for spawn in get_map_monster_spawns(map_id):
        if spawn.group_id != group_id:
            continue
        if refresh_id > 0 and spawn.refresh_id != refresh_id:
            continue
        return spawn
    return None


def get_map_monster_spawn_map() -> Dict[int, Tuple[MapMonsterSpawn, ...]]:
    global _MAP_MONSTER_SPAWNS, _MONSTER_TYPE_BY_GROUP, _MONSTER_COUNT_BY_GROUP
    if _MAP_MONSTER_SPAWNS is not None:
        return _MAP_MONSTER_SPAWNS

    spawns_by_map: Dict[int, List[MapMonsterSpawn]] = {}
    type_by_group: Dict[int, int] = {}
    count_by_group: Dict[int, int] = {}
    if os.path.exists(MONSTERS_XML_PATH):
        try:
            root = ET.parse(MONSTERS_XML_PATH).getroot()
            for map_node in root.findall("map"):
                map_id = parse_int_attr(map_node, ("mapID", "MapID", "ID"), 0)
                if map_id <= 0:
                    continue
                map_count = max(1, parse_int_attr(map_node, ("count", "Count"), DEFAULT_BATTLE_MONSTER_COUNT))
                positions = parse_monster_positions(map_node)
                refresh_id = 1
                for monster_node in list(map_node.findall("monster")) + list(map_node.findall("boss")):
                    type_id = parse_int_attr(monster_node, ("typeID", "TypeID"), DEFAULT_BATTLE_MONSTER_TYPE_ID)
                    group_id = parse_int_attr(monster_node, ("groupID", "GroupID"), type_id)
                    if group_id <= 0:
                        continue
                    type_by_group[group_id] = type_id
                    count = max(1, parse_int_attr(monster_node, ("count", "Count"), map_count))
                    count_by_group[group_id] = max(count_by_group.get(group_id, 0), count)
                    pos_x, pos_y = choose_monster_position(monster_node, positions)
                    spawns_by_map.setdefault(map_id, []).append(
                        MapMonsterSpawn(
                            refresh_id=refresh_id,
                            group_id=group_id,
                            type_id=type_id,
                            pos_x=pos_x,
                            pos_y=pos_y,
                            count=count,
                        )
                    )
                    refresh_id += 1
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load monster xml %s: %s", path, exc)

    _MAP_MONSTER_SPAWNS = {
        current_map_id: tuple(spawns)
        for current_map_id, spawns in spawns_by_map.items()
        if spawns
    }
    _MONSTER_TYPE_BY_GROUP = type_by_group
    _MONSTER_COUNT_BY_GROUP = count_by_group
    return _MAP_MONSTER_SPAWNS


def get_beast_group_monsters(map_id: int, group_id: int) -> Tuple[BeastGroupMonster, ...]:
    groups = get_beast_group_monster_map()
    return (
        groups.get((map_id, group_id))
        or groups.get((0, group_id))
        or groups.get((-1, group_id))
        or ()
    )


def get_exact_beast_group_monsters(map_id: int, group_id: int) -> Tuple[BeastGroupMonster, ...]:
    return get_beast_group_monster_map().get((map_id, group_id), ())


def get_beast_group_monster_map() -> Dict[Tuple[int, int], Tuple[BeastGroupMonster, ...]]:
    global _BEAST_GROUP_MONSTERS
    if _BEAST_GROUP_MONSTERS is not None:
        return _BEAST_GROUP_MONSTERS

    groups: Dict[Tuple[int, int], Tuple[BeastGroupMonster, ...]] = {}
    if os.path.exists(BEAST_GROUP_XML_PATH):
        try:
            root = ET.parse(BEAST_GROUP_XML_PATH).getroot()
            for group_node in root.findall("Grp"):
                group_id = parse_int_attr(group_node, ("ID",), 0)
                if group_id <= 0:
                    continue
                map_ids = parse_beast_group_map_ids(group_node.get("MapID", "") or "")
                monsters = parse_beast_group_monster_nodes(group_node)
                for current_map_id in map_ids:
                    groups[(current_map_id, group_id)] = monsters
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load beast group xml %s: %s", BEAST_GROUP_XML_PATH, exc)

    _BEAST_GROUP_MONSTERS = groups
    return _BEAST_GROUP_MONSTERS


def parse_beast_group_map_ids(value: str) -> Tuple[int, ...]:
    map_ids = parse_int_list_attr(value)
    return map_ids or (0,)


def parse_beast_group_monster_nodes(group_node: ET.Element) -> Tuple[BeastGroupMonster, ...]:
    monsters: List[BeastGroupMonster] = []
    used_positions: set = set()
    for type_node in group_node.findall("Type"):
        raw_type_id = parse_int_attr(type_node, ("ID", "TypeID"), 0)
        type_id = normalize_beast_group_type_id(raw_type_id)
        if type_id <= 0:
            continue
        positions = parse_int_list_attr(type_node.get("Position", "") or "")
        base_levels = parse_int_list_attr(type_node.get("BaseLv", "") or "")
        hp_coefficient = max(
            1,
            parse_int_attr(type_node, ("HPCoefficient",), 1000),
        )
        for pos_idx in choose_beast_group_positions(positions, used_positions):
            used_positions.add(pos_idx)
            monsters.append(
                BeastGroupMonster(
                    type_id=type_id,
                    pos_idx=pos_idx,
                    level=choose_level_from_range(base_levels, 1),
                    nick=type_node.get("Name") or "",
                    hp_coefficient=hp_coefficient,
                )
            )
    return tuple(monsters)


def normalize_beast_group_type_id(type_id: int) -> int:
    if type_id >= 100000:
        normalized = type_id % 100000
        if normalized > 0:
            return normalized
    return type_id


def choose_beast_group_position(positions: Tuple[int, ...], used_positions: set) -> int:
    for pos_idx in positions:
        if pos_idx in BATTLE_OPPONENT_POSITIONS and pos_idx not in used_positions:
            return pos_idx
    for pos_idx in BATTLE_OPPONENT_POSITIONS:
        if pos_idx not in used_positions:
            return pos_idx
    return BATTLE_POS_FRONT_CENTER


def choose_beast_group_positions(positions: Tuple[int, ...], used_positions: set) -> Tuple[int, ...]:
    valid_positions = tuple(
        pos_idx
        for pos_idx in positions
        if pos_idx in BATTLE_OPPONENT_POSITIONS and pos_idx not in used_positions
    )
    if valid_positions:
        return valid_positions
    return (choose_beast_group_position(positions, used_positions),)


def get_monster_type_by_group() -> Dict[int, int]:
    global _MONSTER_TYPE_BY_GROUP
    if _MONSTER_TYPE_BY_GROUP is None:
        get_map_monster_spawn_map()
    return _MONSTER_TYPE_BY_GROUP or {}


def get_monster_count_by_group() -> Dict[int, int]:
    global _MONSTER_COUNT_BY_GROUP
    if _MONSTER_COUNT_BY_GROUP is None:
        get_map_monster_spawn_map()
    return _MONSTER_COUNT_BY_GROUP or {}


def should_use_map_random_monsters(group_id: int, refresh_id: int, map_id: int) -> bool:
    if not get_map_random_monster_types(map_id):
        return False
    if group_id == DEFAULT_BATTLE_MONSTER_GROUP_ID:
        return True
    if group_id in get_monster_type_by_group():
        return False
    return group_id <= 0 or group_id == DEFAULT_BATTLE_MONSTER_GROUP_ID or refresh_id <= 0


def should_start_random_map_battle() -> bool:
    return secrets.randbelow(100) < RANDOM_MAP_BATTLE_ENCOUNTER_RATE


def should_skip_random_map_battle(map_id: int) -> bool:
    if get_map_monster_type(map_id) == MAP_MONSTER_TYPE_UNVISIBLE_MONSTER:
        return False
    return not should_start_random_map_battle()


def create_battle_monster_pet_info(
    type_id: int,
    pet_id: int,
    level: int,
    nick: str = "",
) -> PetInfo:
    metadata = get_pet_metadata(type_id)
    monster_level = max(1, min(PET_MAX_LEVEL, int(level)))
    pet = PetInfo(
        pet_id=pet_id,
        type_id=type_id,
        race=metadata.race,
        nick=nick or metadata.nick,
        level=monster_level,
        status=PET_STATUS_BATTLE,
        physique=metadata.physique,
        strength=metadata.strength,
        endurance=metadata.endurance,
        quick=metadata.quick,
        intelligence=metadata.intelligence,
        earth=metadata.earth,
        water=metadata.water,
        fire=metadata.fire,
        wind=metadata.wind,
        grow_value=metadata.grow_value,
    )
    refresh_pet_runtime_stats(pet)
    return pet


def create_battle_monster_state(
    type_id: int,
    pet_id: int,
    pos_idx: int,
    level: int = 1,
    nick: str = "",
    hp_coefficient: int = 1000,
) -> BattleMonsterState:
    metadata = get_pet_metadata(type_id)
    monster_level = max(1, min(PET_MAX_LEVEL, int(level)))
    pet = create_battle_monster_pet_info(type_id, pet_id, monster_level, nick)
    hp_max = max(1, pet.hp_max * max(1, int(hp_coefficient)) // 1000)
    return BattleMonsterState(
        pet_id=pet_id,
        type_id=type_id,
        pos_idx=pos_idx,
        nick=nick or metadata.nick,
        level=monster_level,
        hp=hp_max,
        hp_max=hp_max,
        mp=pet.mp_max,
        mp_max=pet.mp_max,
    )


def choose_random_map_monster_count(map_id: int) -> int:
    min_count, max_count = get_map_random_monster_count_range(map_id)
    min_count = max(1, min(len(BATTLE_OPPONENT_POSITIONS), min_count))
    max_count = max(min_count, min(len(BATTLE_OPPONENT_POSITIONS), max_count))
    return secrets.randbelow(max_count - min_count + 1) + min_count


def create_random_map_battle_monsters(map_id: int) -> List[BattleMonsterState]:
    type_ids = get_map_random_monster_types(map_id)
    if not type_ids:
        return []
    count = choose_random_map_monster_count(map_id)
    monsters: List[BattleMonsterState] = []
    for idx, pos_idx in enumerate(choose_battle_monster_positions(count)):
        type_id = choose_from_values(type_ids, DEFAULT_BATTLE_MONSTER_TYPE_ID)
        pet_id = type_id if idx == 0 else type_id + idx * 100000
        monsters.append(
            create_battle_monster_state(
                type_id=type_id,
                pet_id=pet_id,
                pos_idx=pos_idx,
                level=choose_monster_level(map_id, type_id, 1),
            )
        )
    return monsters


def create_battle_monsters(type_id: int, count: int, map_id: int = 0) -> List[BattleMonsterState]:
    monsters: List[BattleMonsterState] = []
    position_count = max(1, min(len(BATTLE_OPPONENT_POSITIONS), count))
    for idx, pos_idx in enumerate(choose_battle_monster_positions(position_count)):
        pet_id = type_id if idx == 0 else type_id + idx * 100000
        monsters.append(
            create_battle_monster_state(
                type_id=type_id,
                pet_id=pet_id,
                pos_idx=pos_idx,
                level=choose_monster_level(map_id, type_id, 1),
            )
        )
    return monsters


def create_battle_monsters_from_beast_group(
    group_monsters: Tuple[BeastGroupMonster, ...],
) -> List[BattleMonsterState]:
    monsters: List[BattleMonsterState] = []
    for idx, group_monster in enumerate(group_monsters[:len(BATTLE_OPPONENT_POSITIONS)]):
        pet_id = group_monster.type_id if idx == 0 else group_monster.type_id + idx * 100000
        monsters.append(
            create_battle_monster_state(
                type_id=group_monster.type_id,
                pet_id=pet_id,
                pos_idx=group_monster.pos_idx,
                level=group_monster.level,
                nick=group_monster.nick,
                hp_coefficient=group_monster.hp_coefficient,
            )
        )
    return monsters


def choose_battle_monster_positions(count: int) -> List[int]:
    count = max(1, min(len(BATTLE_OPPONENT_POSITIONS), count))
    if count == 1:
        return [BATTLE_POS_FRONT_CENTER]
    rng = secrets.SystemRandom()
    return rng.sample(BATTLE_OPPONENT_POSITIONS, count)


def parse_monster_positions(map_node: ET.Element) -> Dict[int, Tuple[int, int]]:
    positions: Dict[int, Tuple[int, int]] = {}
    for pos_node in map_node.findall("pos"):
        pos_id = parse_int_attr(pos_node, ("id", "ID"), 0)
        if pos_id <= 0:
            continue
        point = parse_int_list(pos_node.get("point", "") or "")
        width = parse_int_attr(pos_node, ("width", "Width"), 0)
        height = parse_int_attr(pos_node, ("height", "Height"), 0)
        if len(point) >= 2:
            positions[pos_id] = (
                max(1, point[0] + max(0, width) // 2),
                max(1, point[1] + max(0, height) // 2),
            )
    return positions


def choose_monster_position(
    monster_node: ET.Element,
    positions: Dict[int, Tuple[int, int]],
) -> Tuple[int, int]:
    pos_ids = parse_int_list(monster_node.get("pos", "") or "")
    for pos_id in pos_ids:
        if pos_id in positions:
            return positions[pos_id]
    if positions:
        return positions[sorted(positions)[0]]
    return INITIAL_POS_X, INITIAL_POS_Y


def get_equip_stats_map() -> Dict[int, Dict[int, EquipStats]]:
    global _EQUIP_STATS
    if _EQUIP_STATS is not None:
        return _EQUIP_STATS

    stats_map: Dict[int, Dict[int, EquipStats]] = {}
    if os.path.exists(EQUIP_XML_PATH):
        try:
            root = ET.parse(EQUIP_XML_PATH).getroot()
            for item in root.findall(".//Item"):
                good_id = parse_int_attr(item, ("ID", "ItemID"), 0)
                if not good_id:
                    continue

                levels: Dict[int, EquipStats] = {}
                for level_node in item.findall("Level"):
                    level = parse_int_attr(level_node, ("Lv", "Level"), 0)
                    duration = max(0, parse_first_int_attr(level_node, ("Duration",), 0))
                    levels[level] = EquipStats(
                        level=level,
                        color_id=parse_first_int_attr(level_node, ("EquipColor", "ColorID"), 0),
                        valid_day=max(0, parse_first_int_attr(level_node, ("ValidDay",), 0)),
                        duration_max=protocol_ushort(duration),
                        duration=protocol_ushort(duration),
                        hp_max=parse_first_int_attr(level_node, ("HpMax", "HPMax"), 0),
                        mp_max=parse_first_int_attr(level_node, ("MpMax", "MPMax"), 0),
                        attack=parse_first_int_attr(level_node, ("Atk", "Attack"), 0),
                        mattact=parse_first_int_attr(level_node, ("Matk", "MAtk", "Mattact"), 0),
                        defense=parse_first_int_attr(level_node, ("Def", "Defense"), 0),
                        mdefense=parse_first_int_attr(level_node, ("Mdef", "MDefense"), 0),
                        speed=parse_first_int_attr(level_node, ("Speed",), 0),
                        spirit=parse_first_int_attr(level_node, ("Spirit",), 0),
                        resume=parse_first_int_attr(level_node, ("Resume",), 0),
                        hit=parse_first_int_attr(level_node, ("Hit",), 0),
                        dodge=parse_first_int_attr(level_node, ("Dodge",), 0),
                        crit=parse_first_int_attr(level_node, ("Crit",), 0),
                        fightback=parse_first_int_attr(level_node, ("FightBack",), 0),
                        rpoison=parse_first_int_attr(level_node, ("ResistPoison",), 0),
                        rlithification=parse_first_int_attr(level_node, ("ResistLithification",), 0),
                        rlethargy=parse_first_int_attr(level_node, ("ResistLethargy",), 0),
                        rinebriation=parse_first_int_attr(level_node, ("ResistCommination",), 0),
                        rconfusion=parse_first_int_attr(level_node, ("ResistConfusion",), 0),
                        roblivion=parse_first_int_attr(level_node, ("ResistOblivion",), 0),
                        earth=parse_first_int_attr(level_node, ("Earth",), 0),
                        water=parse_first_int_attr(level_node, ("Water",), 0),
                        fire=parse_first_int_attr(level_node, ("Fire",), 0),
                        wind=parse_first_int_attr(level_node, ("Wind",), 0),
                        crystal_attr=parse_first_int_attr(level_node, ("CrystalAttr",), 0),
                        bless_type=parse_first_int_attr(level_node, ("BlessType",), 0),
                        activated=parse_first_int_attr(level_node, ("Activated",), 0),
                        add_bless_value=parse_first_int_attr(level_node, ("AddBlessValue",), 0),
                    )

                if levels:
                    stats_map[good_id] = levels
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load equip xml %s: %s", EQUIP_XML_PATH, exc)

    _EQUIP_STATS = stats_map
    return _EQUIP_STATS


def get_equip_part_map() -> Dict[int, int]:
    global _EQUIP_PARTS
    if _EQUIP_PARTS is not None:
        return _EQUIP_PARTS

    equip_parts: Dict[int, int] = {}
    if os.path.exists(EQUIP_XML_PATH):
        try:
            root = ET.parse(EQUIP_XML_PATH).getroot()
            for item in root.findall(".//Item"):
                good_id = parse_int_attr(item, ("ID", "ItemID"), 0)
                if good_id:
                    equip_parts[good_id] = parse_int_attr(item, ("EquipPart",), 0)
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load equip parts %s: %s", EQUIP_XML_PATH, exc)

    _EQUIP_PARTS = equip_parts
    return _EQUIP_PARTS


def get_equip_weapon_map() -> Dict[int, int]:
    global _EQUIP_WEAPONS
    if _EQUIP_WEAPONS is not None:
        return _EQUIP_WEAPONS

    equip_weapons: Dict[int, int] = {}
    if os.path.exists(EQUIP_XML_PATH):
        try:
            root = ET.parse(EQUIP_XML_PATH).getroot()
            for item in root.findall(".//Item"):
                good_id = parse_int_attr(item, ("ID", "ItemID"), 0)
                if good_id:
                    equip_weapons[good_id] = parse_int_attr(item, ("Weapon",), 0)
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load equip weapons %s: %s", EQUIP_XML_PATH, exc)

    _EQUIP_WEAPONS = equip_weapons
    return _EQUIP_WEAPONS


def get_dressed_weapon_type(equips: Tuple[EquipItem, ...]) -> int:
    equip_weapons = get_equip_weapon_map()
    for equip in equips:
        weapon_type = equip_weapons.get(equip.good_id, 0)
        if weapon_type > 0:
            return weapon_type
    return 0


def get_profession_initial_clothes(profession: int) -> Tuple[int, ...]:
    global _PROFESSION_INITIAL_CLOTHES
    if _PROFESSION_INITIAL_CLOTHES is None:
        clothes_by_profession: Dict[int, Tuple[int, ...]] = {}
        if os.path.exists(PROFESSION_XML_PATH):
            try:
                root = ET.parse(PROFESSION_XML_PATH).getroot()
                for prof_node in root.findall(".//Prof"):
                    prof_id = parse_int_attr(prof_node, ("ID",), 0)
                    if prof_id:
                        clothes_by_profession[prof_id] = parse_int_list_attr(
                            prof_node.get("Clothes", "") or ""
                        )
            except (ET.ParseError, OSError, ValueError) as exc:
                logging.warning(
                    "failed to load profession initial clothes %s: %s",
                    PROFESSION_XML_PATH,
                    exc,
                )
        _PROFESSION_INITIAL_CLOTHES = clothes_by_profession
    return _PROFESSION_INITIAL_CLOTHES.get(profession, ())


def get_title_stats_map() -> Dict[int, TitleStats]:
    global _TITLE_STATS
    if _TITLE_STATS is not None:
        return _TITLE_STATS

    stats_map: Dict[int, TitleStats] = {}
    if os.path.exists(TITLE_XML_PATH):
        try:
            root = ET.parse(TITLE_XML_PATH).getroot()
            for title in root.findall(".//Title"):
                honor_id = parse_int_attr(title, ("ID", "HonorID"), 0)
                if not honor_id or parse_int_attr(title, ("FunType",), 0) != 1:
                    continue
                stats_map[honor_id] = TitleStats(
                    hp_max=parse_first_int_attr(title, ("HpMax", "HPMax"), 0),
                    mp_max=parse_first_int_attr(title, ("MpMax", "MPMax"), 0),
                    attack=parse_first_int_attr(title, ("Atk", "Attack"), 0),
                    mattact=parse_first_int_attr(title, ("Matk", "MAtk", "Mattact"), 0),
                    defense=parse_first_int_attr(title, ("Def", "Defense"), 0),
                    mdefense=parse_first_int_attr(title, ("Mdef", "MDefense"), 0),
                    speed=parse_first_int_attr(title, ("Speed",), 0),
                    spirit=parse_first_int_attr(title, ("Spirit",), 0),
                    resume=parse_first_int_attr(title, ("Resume",), 0),
                    hit=parse_first_int_attr(title, ("Hit",), 0),
                    dodge=parse_first_int_attr(title, ("Dodge",), 0),
                    crit=parse_first_int_attr(title, ("Crit",), 0),
                    fightback=parse_first_int_attr(title, ("FightBack",), 0),
                )
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load title xml %s: %s", TITLE_XML_PATH, exc)

    _TITLE_STATS = stats_map
    return _TITLE_STATS


def get_commodity_items() -> Dict[int, Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    global _COMMODITY_ITEMS
    if _COMMODITY_ITEMS is not None:
        return _COMMODITY_ITEMS

    items: Dict[int, Tuple[Tuple[int, ...], Tuple[int, ...]]] = {}
    if os.path.exists(COMMODITY_XML_PATH):
        try:
            root = ET.parse(COMMODITY_XML_PATH).getroot()
            for mall in root.findall(".//Mall"):
                merchandise_id = int(mall.get("MerchandiseID", "0") or "0")
                item_ids = parse_int_list_attr(mall.get("ItemID", "") or "")
                if merchandise_id and item_ids:
                    item_counts = parse_int_list_attr(mall.get("count", "") or "")
                    if len(item_counts) < len(item_ids):
                        item_counts = item_counts + (1,) * (len(item_ids) - len(item_counts))
                    items[merchandise_id] = (item_ids, item_counts[: len(item_ids)])
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load commodity xml %s: %s", COMMODITY_XML_PATH, exc)

    _COMMODITY_ITEMS = items
    return _COMMODITY_ITEMS


def get_commodity_item_ids(commodity_id: int) -> Tuple[int, ...]:
    return get_commodity_items().get(commodity_id, ((), ()))[0]


def get_mall_item_infos() -> Dict[int, MallCommodityInfo]:
    global _MALL_ITEM_INFOS
    if _MALL_ITEM_INFOS is not None:
        return _MALL_ITEM_INFOS

    infos: Dict[int, MallCommodityInfo] = {}
    for commodity_id, item_data in get_commodity_items().items():
        item_ids, item_counts = item_data
        infos[commodity_id] = MallCommodityInfo(
            commodity_id=commodity_id,
            item_ids=item_ids,
            item_counts=item_counts,
        )

    if os.path.exists(MALL_MODULE_XML_PATH):
        try:
            root = ET.parse(MALL_MODULE_XML_PATH).getroot()
            for type_node in root.findall(".//type"):
                category = parse_int_attr(type_node, ("kind",), 0)
                for mall in type_node.findall("Mall"):
                    commodity_id = parse_int_attr(mall, ("MerchandiseID",), 0)
                    if not commodity_id:
                        continue
                    item_ids, item_counts = get_commodity_items().get(commodity_id, ((commodity_id,), (1,)))
                    price = parse_int_attr(mall, ("Price", "price"), DEFAULT_MALL_PRICE)
                    vip_price = parse_int_attr(mall, ("VipPrice", "vipPrice", "VIPPrice"), DEFAULT_MALL_VIP_PRICE)
                    novip_price = parse_int_attr(mall, ("NoVipPrice", "novipPrice", "NoVIPPrice"), price)
                    infos[commodity_id] = MallCommodityInfo(
                        commodity_id=commodity_id,
                        item_ids=item_ids,
                        item_counts=item_counts,
                        item_type=parse_int_attr(mall, ("type", "Type"), 0),
                        category=category,
                        price=price,
                        vip_price=vip_price,
                        novip_price=novip_price,
                        gift_money_num=parse_int_attr(mall, ("GiftMoney", "gift_money_num"), 0),
                        must_vip=parse_int_attr(mall, ("MustVip", "must_vip"), 0),
                        max_limit=parse_int_attr(mall, ("MaxLimit", "max_limit"), DEFAULT_MALL_MAX_LIMIT),
                        total_count=parse_int_attr(mall, ("TotalCount", "total_count"), DEFAULT_MALL_TOTAL_COUNT),
                        current_count=parse_int_attr(mall, ("CurrentCount", "current_count"), 0),
                        is_valid=parse_int_attr(mall, ("IsValid", "is_valid"), 1),
                        flag=parse_int_attr(mall, ("Flag", "flag"), 0),
                    )
        except (ET.ParseError, OSError, ValueError) as exc:
            logging.warning("failed to load mall module xml %s: %s", MALL_MODULE_XML_PATH, exc)

    _MALL_ITEM_INFOS = infos
    return _MALL_ITEM_INFOS


def get_mall_item_info(commodity_id: int) -> MallCommodityInfo:
    info = get_mall_item_infos().get(commodity_id)
    if info is not None:
        return info
    item_ids, item_counts = get_commodity_items().get(commodity_id, ((commodity_id,), (1,)))
    return MallCommodityInfo(
        commodity_id=commodity_id,
        item_ids=item_ids,
        item_counts=item_counts,
    )


def pack_mall_item_info(commodity_id: int) -> bytes:
    info = get_mall_item_info(commodity_id)
    return struct.pack(
        ">IIIIIIIIIIIII",
        info.commodity_id,
        info.price,
        info.vip_price,
        info.novip_price,
        info.item_type,
        info.category,
        info.gift_money_num,
        info.must_vip,
        info.max_limit,
        info.total_count,
        info.current_count,
        info.is_valid,
        info.flag,
    )


ZERO_COUNT_COMMANDS = {
    CMD_BAG_GETEQUIP,
    CMD_BAG_GET_ITEMLIST,
    CMD_ACTIVITY_GET_BUFF,
    CMD_GET_RAND_RANGE,
    CMD_MAIL_GETLIST,
    CMD_BAG_GETEDRESSEDCLOTH,
    CMD_GET_XING,
    CMD_GET_NEW_VIP_REWARD_STATUS,
    CMD_TREASURE_GET_SERVER_TREASURES,
}


def pack_packet(
    cmd: int,
    user_id: int,
    *,
    result: int = 0,
    error: int = 0,
    body: bytes = b"",
) -> bytes:
    packet_len = HEADER_LEN + len(body)
    return struct.pack(">IHIiI", packet_len, cmd, user_id, result, error) + body


def pack_server_info(server: GameServer) -> bytes:
    ip_bytes = server.ip.encode("ascii")[:16].ljust(16, b"\x00")
    return (
        struct.pack(">II", server.online_id, server.user_count)
        + ip_bytes
        + struct.pack(">HI", server.port, server.friends)
    )


def pack_playing_task_info(state: TaskState) -> bytes:
    return (
        struct.pack(
            ">IIIIIII",
            state.task_id,
            state.cur_node_id,
            state.finish_count,
            state.first_finish_time,
            state.expend_item_id,
            state.expend_item_count,
            state.opt_time,
        )
        + normalize_task_buffer(state.buffer)
    )


def pack_finished_task_info(state: TaskState) -> bytes:
    return struct.pack(
        ">IIII",
        state.task_id,
        TASK_STATE_DISABLE_FINISH,
        state.finish_count,
        state.first_finish_time,
    )


def pack_item_stack(stack: ItemStack) -> bytes:
    return struct.pack(">IIi", stack.good_id, stack.grid_id, stack.count)


def pack_role_attr_points(profile: RoleProfile) -> bytes:
    return struct.pack(
        ">HHHHHH",
        protocol_ushort(profile.stamina),
        protocol_ushort(profile.strength),
        protocol_ushort(profile.endurance),
        protocol_ushort(profile.agility),
        protocol_ushort(profile.intelligence),
        protocol_ushort(profile.remaining_points),
    )


def pack_auto_attr_points(profile: RoleProfile) -> bytes:
    bonus = collect_person_stat_bonus(profile)
    return (
        pack_role_attr_points(profile)
        + struct.pack(
            ">II",
            profile.max_health + bonus.hp_max,
            profile.max_mana + bonus.mp_max,
        )
        + struct.pack(
            ">HHHHHHHHH",
            protocol_ushort(profile.attack + bonus.attack),
            protocol_ushort(profile.defense + bonus.defense),
            protocol_ushort(profile.speed + bonus.speed),
            protocol_ushort(profile.spirit + bonus.spirit),
            protocol_ushort(profile.recovery + bonus.resume),
            protocol_ushort(profile.hit + bonus.hit),
            protocol_ushort(profile.dodge + bonus.dodge),
            protocol_ushort(profile.critical + bonus.crit),
            protocol_ushort(profile.counter + bonus.fightback),
        )
    )


def pack_role_skill_info(skill: RoleSkill) -> bytes:
    return struct.pack(
        ">IBI",
        protocol_uint(skill.skill_id),
        protocol_ubyte(skill.level, DEFAULT_ROLE_SKILL_LEVEL),
        protocol_uint(skill.experience),
    )


def pack_role_skill_list(skills: Dict[int, RoleSkill], total_exp: int) -> bytes:
    ordered_skills = tuple(sorted(skills.values(), key=lambda skill: skill.skill_id))
    body = struct.pack(
        ">II",
        protocol_uint(total_exp),
        protocol_uint(len(ordered_skills)),
    )
    for skill in ordered_skills:
        body += pack_role_skill_info(skill)
    return body


def pack_role_skill_study(skill: RoleSkill, profile: RoleProfile, cost: int = 0) -> bytes:
    return (
        pack_role_skill_info(skill)
        + struct.pack(">II", protocol_uint(profile.xiaomee), protocol_uint(cost))
    )


def pack_skill_exp_share(skill: RoleSkill) -> bytes:
    return struct.pack(
        ">III",
        protocol_uint(skill.skill_id),
        protocol_uint(skill.level),
        protocol_uint(skill.experience),
    )


def pack_reset_attr_point_response(
    pet_id: int,
    remaining_points: int,
    health: int,
    mana: int,
    max_health: int,
    max_mana: int,
) -> bytes:
    return struct.pack(
        ">IHIIII",
        protocol_uint(pet_id),
        protocol_ushort(remaining_points),
        protocol_uint(health),
        protocol_uint(mana),
        protocol_uint(max_health),
        protocol_uint(max_mana),
    )


def pack_pet_info(pet: PetInfo, reincarnation_enabled: bool = False) -> bytes:
    body = struct.pack(
        ">IIBI",
        protocol_uint(pet.pet_id),
        protocol_uint(pet.type_id),
        protocol_ubyte(pet.race),
        protocol_uint(pet.flag),
    )
    body += fixed_bytes(pet.nick, 16)
    body += struct.pack(">II", protocol_uint(pet.level), protocol_uint(pet.experience))
    body += struct.pack(
        ">HHHHHHH",
        protocol_ushort(pet_stat_display_value(pet.physique)),
        protocol_ushort(pet_stat_display_value(pet.strength)),
        protocol_ushort(pet_stat_display_value(pet.endurance)),
        protocol_ushort(pet_stat_display_value(pet.quick)),
        protocol_ushort(pet_stat_display_value(pet.intelligence)),
        protocol_ushort(pet.attr_point_remain),
        protocol_ushort(pet.attr_point_applied),
    )
    body += struct.pack(">II", protocol_uint(pet.hp), protocol_uint(pet.mp))
    body += struct.pack(
        ">BBBB",
        protocol_ubyte(pet.earth),
        protocol_ubyte(pet.water),
        protocol_ubyte(pet.fire),
        protocol_ubyte(pet.wind),
    )
    body += struct.pack(
        ">IBII",
        protocol_uint(pet.injury_lv),
        protocol_ubyte(pet.status),
        protocol_uint(pet.hp_max),
        protocol_uint(pet.mp_max),
    )
    body += struct.pack(
        ">HHHHHHHHHH",
        protocol_ushort(pet.attack_value),
        protocol_ushort(pet.defense_value),
        protocol_ushort(pet.speed),
        protocol_ushort(pet.spirit),
        protocol_ushort(pet.resume),
        protocol_ushort(pet.hit_rate),
        protocol_ushort(pet.avoid_rate),
        protocol_ushort(pet.bisha),
        protocol_ushort(pet.fight_back),
        protocol_ushort(pet.grow_value),
    )
    body += struct.pack(">I", len(pet.skills))
    for skill in pet.skills:
        skill_level = effective_pet_battle_skill_level(pet, skill)
        body += struct.pack(
            ">IBI",
            protocol_uint(skill.skill_id),
            protocol_ubyte(skill_level, 1),
            protocol_uint(skill.experience),
        )
    body += struct.pack(
        ">?BI",
        bool(reincarnation_enabled),
        protocol_ubyte(pet.reincarnation_degree),
        protocol_uint(pet.additional_growth),
    )
    return body


def pack_pet_storehouse_info(pet: PetInfo) -> bytes:
    return (
        struct.pack(
            ">IIB",
            protocol_uint(pet.pet_id),
            protocol_uint(pet.type_id),
            protocol_ubyte(pet.race),
        )
        + fixed_bytes(pet.nick, 16)
        + struct.pack(
            ">II",
            protocol_uint(pet.level),
            protocol_uint(PET_STOREHOUSE_LIST_LOCATION),
        )
    )


def pack_pet_summary(pet: Optional[PetInfo]) -> bytes:
    if pet is None:
        return struct.pack(">IIB", 0, 0, 0) + fixed_bytes("", 16) + struct.pack(">I", 0)
    return (
        struct.pack(
            ">IIB",
            protocol_uint(pet.pet_id),
            protocol_uint(pet.type_id),
            protocol_ubyte(pet.race),
        )
        + fixed_bytes(pet.nick, 16)
        + struct.pack(">I", protocol_uint(pet.level))
    )


def pack_pet_follow_response(user_id: int, pet: Optional[PetInfo]) -> bytes:
    return struct.pack(">I", protocol_uint(user_id)) + pack_pet_summary(pet)


def pack_house_get_info(profile: RoleProfile, house_state: HouseState) -> bytes:
    house_values = (
        protocol_uint(profile.user_id),
        0,
        0,
        1,
        0,
    )
    fitment_values = (
        0,  # photo
        0,  # blackBoard
        0,  # bookShelf
        0,  # honorBox
        0,  # petFun
        0,  # expBox
        0,  # effigy
        0,  # postBox
        0,  # itemBox
        0,  # petBox
        0,  # compose1
        0,  # compose2
        0,  # compose3
        0,  # compose4
        0,  # wall
        0,  # floor
        0,  # bed
        0,  # desk
        0,  # ladder
        0,  # petBox_cnt
        protocol_uint(house_state.tree_exp),
        protocol_uint(house_state.experience),
    )
    return (
        struct.pack(">IIIII", *house_values)
        + fixed_bytes(profile.nick, 16)
        + struct.pack(">" + "I" * len(fitment_values), *fitment_values)
    )


def pack_house_exp_change(user_id: int, tree_exp: int) -> bytes:
    return struct.pack(">II", protocol_uint(user_id), protocol_uint(tree_exp))


def pack_exp_tree_status(
    target_id: int,
    level: int,
    experience: int,
    remain_add: int,
    hp: int,
    hp_max: int,
    mp: int,
    mp_max: int,
) -> bytes:
    return struct.pack(
        ">IIIIIIII",
        protocol_uint(target_id),
        protocol_uint(level),
        protocol_uint(experience),
        protocol_uint(remain_add),
        protocol_uint(hp),
        protocol_uint(hp_max),
        protocol_uint(mp),
        protocol_uint(mp_max),
    )


def pack_change_cloth_notice(profile: RoleProfile, equips: Tuple[EquipItem, ...]) -> bytes:
    body = struct.pack(
        ">IIII",
        profile.user_id,
        profile.flag,
        profile.honor_id,
        len(equips),
    )
    for equip in equips:
        body += pack_cloth_info(equip)
    return body


def pack_cloth_info(equip: EquipItem) -> bytes:
    return struct.pack(">IIH", equip.unique_id, equip.good_id, equip.level)


def pack_map_monster_spawn(spawn: MapMonsterSpawn) -> bytes:
    return struct.pack(
        ">IIIhhI",
        protocol_uint(spawn.refresh_id),
        protocol_uint(spawn.group_id),
        protocol_uint(spawn.type_id),
        protocol_ushort(spawn.pos_x),
        protocol_ushort(spawn.pos_y),
        protocol_uint(spawn.count),
    )


def pack_person_set_walk_step(step_count: int) -> bytes:
    return struct.pack(">I", protocol_uint(max(0, step_count)))


def pack_person_status_change(user_id: int, status_type: int, status: int) -> bytes:
    return struct.pack(
        ">III",
        protocol_uint(user_id),
        protocol_uint(status_type),
        protocol_uint(status),
    )


def pack_reset_role_walk(
    step_count: int,
    start_x: int,
    start_y: int,
    pos_x: int,
    pos_y: int,
) -> bytes:
    return struct.pack(
        ">IIIII",
        protocol_uint(max(0, step_count)),
        protocol_uint(start_x),
        protocol_uint(start_y),
        protocol_uint(pos_x),
        protocol_uint(pos_y),
    )


def pack_map_monster_battle_notice(refresh_id: int, group_id: int, count: int) -> bytes:
    return struct.pack(
        ">III",
        protocol_uint(refresh_id),
        protocol_uint(group_id),
        protocol_uint(max(0, count)),
    )


def pack_battle_avatar_header(
    user_id: int,
    pet_id: int,
    pet_type_id: int,
    pos_idx: int,
    nick: str,
    vip_level: int,
    color: int,
    level: int,
    hp: int,
    hp_max: int,
    mp: int,
    mp_max: int,
    health_level: int,
    change_body_id: int,
    pet_state: int,
    race: int,
    can_catch: bool,
    earth: int,
    water: int,
    fire: int,
    wind: int,
    profession: int,
) -> bytes:
    body = struct.pack(
        ">IIII",
        protocol_uint(user_id),
        protocol_uint(pet_id),
        protocol_uint(pet_type_id),
        protocol_uint(pos_idx),
    )
    body += fixed_bytes(nick, 16)
    body += struct.pack(
        ">IIIIIIIII",
        protocol_uint(vip_level),
        protocol_uint(color),
        protocol_uint(level),
        protocol_uint(hp),
        protocol_uint(hp_max),
        protocol_uint(mp),
        protocol_uint(mp_max),
        protocol_uint(health_level),
        protocol_uint(change_body_id),
    )
    body += struct.pack(">II", 0, 0)
    body += struct.pack(
        ">bbhbbbbb",
        protocol_byte(pet_state),
        protocol_byte(race),
        1 if can_catch else 0,
        protocol_byte(earth),
        protocol_byte(water),
        protocol_byte(fire),
        protocol_byte(wind),
        protocol_byte(profession, DEFAULT_PROFESSION),
    )
    return body


def pack_battle_avatar_skill(skill_id: int, max_level: int, current_level: int) -> bytes:
    return struct.pack(
        ">Ibbb",
        protocol_uint(skill_id),
        protocol_byte(max_level, 1),
        protocol_byte(current_level, 1),
        0,
    )


def pack_pet_battle_avatar(
    user_id: int,
    pet: PetInfo,
    pos_idx: int = 1,
    pet_state: Optional[int] = None,
) -> bytes:
    if pet_state is None:
        pet_state = pet.status
    body = pack_battle_avatar_header(
        user_id=user_id,
        pet_id=pet.pet_id,
        pet_type_id=pet.type_id,
        pos_idx=pos_idx,
        nick=pet.nick,
        vip_level=0,
        color=0xFFFFFF,
        level=pet.level,
        hp=pet.hp,
        hp_max=pet.hp_max,
        mp=pet.mp,
        mp_max=pet.mp_max,
        health_level=pet.injury_lv,
        change_body_id=0,
        pet_state=pet_state,
        race=pet.race,
        can_catch=False,
        earth=pet.earth,
        water=pet.water,
        fire=pet.fire,
        wind=pet.wind,
        profession=DEFAULT_PROFESSION,
    )
    body += struct.pack(">b", 0)
    skills = pet.skills or tuple(
        PetSkill(skill_id=skill_id, level=DEFAULT_ROLE_SKILL_LEVEL)
        for skill_id in BATTLE_PET_BASE_SKILL_IDS
    )
    body += struct.pack(">b", min(len(skills), 127))
    for skill in skills[:127]:
        skill_level = effective_pet_battle_skill_level(pet, skill)
        body += pack_battle_avatar_skill(skill.skill_id, skill_level, skill_level)
    return body


def pack_monster_battle_avatar(
    monster_type_id: int,
    level: int = 1,
    hp: Optional[int] = None,
    hp_max: Optional[int] = None,
    mp: Optional[int] = None,
    mp_max: Optional[int] = None,
    nick: str = "",
    pet_id: Optional[int] = None,
    pos_idx: int = 0,
) -> bytes:
    metadata = get_pet_metadata(monster_type_id)
    level = max(1, min(PET_MAX_LEVEL, int(level)))
    if hp_max is None:
        temp_pet = PetInfo(
            pet_id=pet_id or monster_type_id,
            type_id=monster_type_id,
            race=metadata.race,
            nick=nick or metadata.nick,
            level=level,
            status=PET_STATUS_BATTLE,
            physique=metadata.physique,
            strength=metadata.strength,
            endurance=metadata.endurance,
            quick=metadata.quick,
            intelligence=metadata.intelligence,
            earth=metadata.earth,
            water=metadata.water,
            fire=metadata.fire,
            wind=metadata.wind,
            grow_value=metadata.grow_value,
        )
        refresh_pet_runtime_stats(temp_pet)
        hp_max = temp_pet.hp_max
        if mp_max is None:
            mp_max = temp_pet.mp_max
    hp_max = max(1, int(hp_max))
    if mp_max is None:
        mp_max = max(10, 10 + level * 2)
    mp_max = max(1, int(mp_max))
    if hp is None:
        hp = hp_max
    if mp is None:
        mp = mp_max
    if pet_id is None:
        pet_id = monster_type_id
    body = pack_battle_avatar_header(
        user_id=0,
        pet_id=pet_id,
        pet_type_id=monster_type_id,
        pos_idx=pos_idx,
        nick=nick or metadata.nick,
        vip_level=0,
        color=0xFFFFFF,
        level=level,
        hp=max(0, min(hp, hp_max)),
        hp_max=hp_max,
        mp=max(0, min(mp, mp_max)),
        mp_max=mp_max,
        health_level=0,
        change_body_id=0,
        pet_state=0,
        race=metadata.race,
        can_catch=True,
        earth=metadata.earth,
        water=metadata.water,
        fire=metadata.fire,
        wind=metadata.wind,
        profession=DEFAULT_PROFESSION,
    )
    body += struct.pack(">b", 0)
    skills = get_monster_battle_skill_ids(monster_type_id)
    body += struct.pack(">b", min(len(skills), 127))
    for skill_id in skills[:127]:
        body += pack_battle_avatar_skill(skill_id, 1, 1)
    return body


def protocol_short(value: int, default: int = 0) -> int:
    try:
        packed = int(value)
    except (TypeError, ValueError):
        packed = default
    return max(-32768, min(32767, packed))


def chase_hit_count(level: int) -> int:
    return max(2, min(6, (max(1, level) + 1) // 2 + 1))


def douqi_target_count(level: int) -> int:
    safe_level = max(1, min(10, level))
    min_count = (safe_level + 1) // 2
    if safe_level % 2 == 1:
        return min_count
    return secrets.randbelow(2) + min_count


def chase_damage_ratio(level: int) -> float:
    if level >= 9:
        return 0.3
    if level >= 7:
        return 0.34
    if level >= 5:
        return 0.4
    if level >= 3:
        return 0.5
    return 0.7


def battle_t_shape_positions(center_pos: int) -> Tuple[int, ...]:
    return (center_pos,) + BATTLE_T_SHAPE_NEARBY_POSITIONS.get(center_pos, ())


def battle_skill_mp_cost(skill_id: int, level: int, job_id: int = 1) -> int:
    metadata = get_skill_metadata_map().get(skill_id)
    if metadata is None or not metadata.mp_cost_by_job:
        return 0
    mp_cost = metadata.mp_cost_by_job.get(job_id)
    if mp_cost is None:
        mp_cost = metadata.mp_cost_by_job.get(1)
    if mp_cost is None:
        mp_cost = next(iter(metadata.mp_cost_by_job.values()))
    mp_a, mp_b = mp_cost
    return max(0, mp_a + max(0, level - 1) * mp_b)


def battle_skill_damage_ratio(skill_id: int, level: int) -> float:
    metadata = get_skill_metadata_map().get(skill_id)
    if metadata is None or not metadata.damage_ratios:
        return 1.0
    index = max(1, min(len(metadata.damage_ratios), int(level))) - 1
    return max(0.0, metadata.damage_ratios[index])


def safe_battle_magic_level(level: int) -> int:
    return max(1, min(10, int(level)))


def is_battle_magic_skill(skill_id: int) -> bool:
    return int(skill_id) in BATTLE_MAGIC_SKILL_IDS


def battle_magic_skill_shape(skill_id: int) -> int:
    skill_id = int(skill_id)
    if skill_id in BATTLE_SINGLE_MAGIC_SKILL_IDS:
        return BATTLE_MAGIC_SHAPE_SINGLE
    if skill_id in BATTLE_T_SHAPE_MAGIC_SKILL_IDS:
        return BATTLE_MAGIC_SHAPE_T_SHAPE
    if skill_id in BATTLE_ALL_MAGIC_SKILL_IDS:
        return BATTLE_MAGIC_SHAPE_ALL
    return BATTLE_MAGIC_SHAPE_NONE


def battle_magic_caster_category(actor: BattleUnit, shape: int) -> int:
    if actor.unit_type != BATTLE_UNIT_ROLE or actor.weapon_type != BATTLE_WEAPON_STAFF:
        return BATTLE_MAGIC_CASTER_NORMAL

    profession = int(actor.profession)
    if profession in BATTLE_PROFESSION_BLACK_MAGE_VALUES:
        return BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY
    if shape != BATTLE_MAGIC_SHAPE_ALL and profession in BATTLE_PROFESSION_HOLY_WORD_VALUES:
        return BATTLE_MAGIC_CASTER_STAFF_BLACK_HOLY
    if shape != BATTLE_MAGIC_SHAPE_ALL and profession in (
        BATTLE_PROFESSION_MAGE,
        BATTLE_PROFESSION_PRIEST,
    ):
        return BATTLE_MAGIC_CASTER_STAFF_MAGE_PRIEST
    return BATTLE_MAGIC_CASTER_NORMAL


def battle_magic_base_damage(shape: int, caster_category: int, level: int) -> int:
    table = BATTLE_MAGIC_BASE_DAMAGE_TABLES.get((shape, caster_category))
    if table is None:
        table = BATTLE_MAGIC_BASE_DAMAGE_TABLES.get((shape, BATTLE_MAGIC_CASTER_NORMAL), ())
    if not table:
        return 0
    return table[safe_battle_magic_level(level) - 1]


def battle_element_values(
    earth: int,
    water: int,
    fire: int,
    wind: int,
) -> Tuple[int, int, int, int]:
    return (
        max(0, int(earth)),
        max(0, int(water)),
        max(0, int(fire)),
        max(0, int(wind)),
    )


def battle_unit_element_values(unit: BattleUnit) -> Tuple[int, int, int, int]:
    return battle_element_values(unit.earth, unit.water, unit.fire, unit.wind)


def battle_target_element_values(target: BattleTarget) -> Tuple[int, int, int, int]:
    return battle_element_values(target.earth, target.water, target.fire, target.wind)


def battle_action_element_values(action_type: int) -> Tuple[int, int, int, int]:
    metadata = get_battle_action_metadata(action_type)
    if metadata is None:
        return (0, 0, 0, 0)
    return battle_element_values(metadata.earth, metadata.water, metadata.fire, metadata.wind)


def battle_element_cross(
    attacker_values: Tuple[int, int, int, int],
    target_values: Tuple[int, int, int, int],
) -> float:
    earth, water, fire, wind = attacker_values
    target_earth, target_water, target_fire, target_wind = target_values
    return float(
        (earth - fire) * (target_water - target_wind)
        - (target_earth - target_fire) * (water - wind)
    )


def battle_magic_cross_multiplier(
    attacker_values: Tuple[int, int, int, int],
    target_values: Tuple[int, int, int, int],
    factor: float,
) -> float:
    return 1.0 + factor * battle_element_cross(attacker_values, target_values) / 100.0


def battle_magic_crystal_multiplier(actor: BattleUnit, target: BattleTarget) -> float:
    return battle_magic_cross_multiplier(
        battle_unit_element_values(actor),
        battle_target_element_values(target),
        0.3,
    )


def battle_magic_element_multiplier(action_type: int, target: BattleTarget) -> float:
    return battle_magic_cross_multiplier(
        battle_action_element_values(action_type),
        battle_target_element_values(target),
        0.35,
    )


def battle_magic_spirit_correction(caster_spirit: int, target_spirit: int) -> float:
    target_spirit = int(target_spirit)
    if target_spirit <= 0:
        return 1.0
    ratio = float(max(0, int(caster_spirit))) / float(target_spirit)
    if ratio >= 1.2:
        return 1.0
    if ratio > 1.14:
        return 0.9
    if ratio > 1.05:
        return 0.82
    if ratio >= 0.98:
        return 0.63
    if ratio > 0.90:
        return 0.55
    if ratio >= 0.80:
        return 0.36
    if ratio > 0.70:
        return 0.27
    return 0.09


def battle_magic_resist_multiplier(caster_magic_attack: int, target_magic_defense: int) -> float:
    net_magic_defense = max(
        0.0,
        float(max(0, int(target_magic_defense))) - 0.3 * float(max(0, int(caster_magic_attack))),
    )
    if net_magic_defense > 1200.0:
        return 0.2
    return 1.0 - net_magic_defense / 1500.0


def battle_magic_attack_boost(caster_category: int, caster_magic_attack: int, level: int) -> float:
    denominators = BATTLE_MAGIC_ATTACK_BOOST_DENOMINATORS.get(caster_category)
    if not denominators:
        return 1.0
    denominator = denominators[safe_battle_magic_level(level) - 1]
    if denominator <= 0:
        return 1.0
    return min(1.0, float(max(0, int(caster_magic_attack))) / float(denominator))


def battle_magic_spirit_boost(caster_spirit: int, level: int) -> float:
    denominator = BATTLE_MAGIC_SPIRIT_BOOST_DENOMINATORS[safe_battle_magic_level(level) - 1]
    if denominator <= 0:
        return 1.0
    return min(1.0, float(max(0, int(caster_spirit))) / float(denominator))


def battle_magic_race_multiplier(
    attacker_race: int,
    target_race: int,
    element_multiplier: float,
) -> float:
    race_multiplier = battle_race_multiplier(attacker_race, target_race)
    if race_multiplier >= 1.2:
        relation_level = 2
    elif race_multiplier > 1.0:
        relation_level = 1
    elif race_multiplier <= 0.8:
        relation_level = -2
    elif race_multiplier < 1.0:
        relation_level = -1
    else:
        return 1.0
    divisor = max(0.01, float(element_multiplier))
    return max(0.0, 1.0 + 0.1 * relation_level / divisor)


def battle_holy_undead_multiplier(actor: BattleUnit, target: BattleTarget, level: int) -> float:
    if (
        actor.unit_type == BATTLE_UNIT_ROLE
        and int(actor.profession) in BATTLE_PROFESSION_HOLY_WORD_VALUES
        and int(target.race) == BATTLE_RACE_UNDEAD
    ):
        return BATTLE_HOLY_UNDEAD_MULTIPLIERS[safe_battle_magic_level(level) - 1]
    return 1.0


def battle_magic_level_multiplier(attacker_level: int, target_level: int) -> float:
    attacker_level = max(1, int(attacker_level))
    target_level = max(1, int(target_level))
    if attacker_level >= target_level:
        return (float(attacker_level) / float(target_level)) ** 0.5
    return 1.0


def real_battle_stat(panel_value: int) -> float:
    return BATTLE_REAL_STAT_BASE + BATTLE_REAL_STAT_SCALE * (
        float(panel_value) - BATTLE_REAL_STAT_BASE
    )


def battle_crystal_multiplier(
    attacker: BattleUnit,
    target: BattleTarget,
) -> float:
    attack_values = (attacker.earth, attacker.water, attacker.fire, attacker.wind)
    target_values = (target.earth, target.water, target.fire, target.wind)
    attacker_total = sum(max(0, int(value)) for value in attack_values)
    target_total = sum(max(0, int(value)) for value in target_values)
    if attacker_total <= 0 or target_total <= 0:
        return 1.0

    earth, water, fire, wind = [max(0, int(value)) for value in attack_values]
    target_earth, target_water, target_fire, target_wind = [
        max(0, int(value)) for value in target_values
    ]
    advantage = (
        earth * target_water
        + water * target_fire
        + fire * target_wind
        + wind * target_earth
        - earth * target_wind
        - water * target_earth
        - fire * target_water
        - wind * target_fire
    )
    normalized_advantage = advantage / float(max(1, attacker_total, target_total))
    return max(0.7, min(1.3, 1.0 + normalized_advantage * 0.03))


def battle_race_multiplier(attacker_race: int, target_race: int) -> float:
    return BATTLE_RACE_MULTIPLIERS.get(
        (int(attacker_race), int(target_race)),
        1.0,
    )


def battle_critical_level_multiplier(attacker_level: int, target_level: int) -> float:
    attacker_level = max(1, int(attacker_level))
    target_level = max(1, int(target_level))
    if attacker_level == target_level:
        return 1.0
    if attacker_level > target_level:
        return (float(attacker_level) / float(target_level)) ** 0.5
    return float(attacker_level) / float(target_level)


def pohun_mp_reduce_ratio(level: int) -> float:
    return min(0.5, max(1, level) * 0.05)


def battle_percent_reduction(value: int, ratio: float) -> int:
    current = max(0, int(value))
    if current <= 0 or ratio <= 0:
        return 0
    return min(current, max(1, int(current * ratio)))


def bengya_damage_ratio(level: int) -> float:
    ratios = (1.2, 1.43, 1.68, 1.95, 2.24, 2.55, 2.88, 3.23, 3.6, 4.0)
    safe_level = max(1, min(10, level))
    return ratios[safe_level - 1]


def pack_battle_action_loop(result: BattleActionLoopResult) -> bytes:
    action_type = result.display_action_type or result.action_type
    return struct.pack(
        ">IIbIbhhhIIIbIIhh",
        protocol_uint(result.attacker_user_id),
        protocol_uint(result.attacker_pet_id),
        protocol_byte(result.rebound_state),
        protocol_uint(max(1, action_type)),
        protocol_byte(max(1, result.action_level), 1),
        protocol_short(result.increase_hp),
        protocol_short(result.rebound_hp),
        protocol_short(result.rebound_mp),
        protocol_uint(result.use_item_id),
        protocol_uint(result.target_user_id),
        protocol_uint(result.target_pet_id),
        BATTLE_PROTECTOR_NONE,
        protocol_uint(result.state1),
        protocol_uint(result.state2),
        protocol_short(result.change_hp),
        protocol_short(result.change_mp),
    )


def pack_battle_round_action_list(results: List[BattleActionResult]) -> bytes:
    actions: List[Tuple[int, Tuple[BattleActionLoopResult, ...], int, int]] = []
    seq = 1
    for result in results:
        if not result.loops:
            continue
        if result.split_loops_as_same_sequence:
            for loop_idx, loop in enumerate(result.loops):
                actions.append((
                    seq,
                    (loop,),
                    result.actor_hp_change if loop_idx == 0 else 0,
                    result.actor_mp_change if loop_idx == 0 else 0,
                ))
        else:
            actions.append((seq, result.loops, result.actor_hp_change, result.actor_mp_change))
        seq += 1

    body = struct.pack(">I", len(actions))
    for action_seq, loops, actor_hp_change, actor_mp_change in actions:
        first_loop = loops[0]
        body += struct.pack(
            ">IIIIIiiiIIhH",
            action_seq,
            protocol_uint(first_loop.attacker_user_id),
            protocol_uint(first_loop.attacker_pet_id),
            0,
            0,
            0,
            protocol_short(actor_hp_change),
            protocol_short(actor_mp_change),
            0,
            0,
            0,
            len(loops),
        )
        for loop_result in loops:
            body += pack_battle_action_loop(loop_result)
    return body


def pack_battle_result_avatar(
    pet_id: int,
    change_level: int,
    change_exp: int,
    remain_exp: int,
) -> bytes:
    return struct.pack(
        ">IIiIH",
        protocol_uint(pet_id),
        protocol_uint(change_level),
        int(change_exp),
        0,
        protocol_ushort(remain_exp),
    )


def pack_battle_result_role_rewards(
    rewards: Tuple[BattleRoleSkillReward, ...],
) -> bytes:
    body = struct.pack(">b", min(len(rewards), 127))
    for reward in rewards[:127]:
        body += struct.pack(
            ">IbI",
            protocol_uint(reward.skill.skill_id),
            0,
            protocol_uint(reward.experience),
        )
    body += struct.pack(">bb", 0, 0)
    return body


def pack_battle_result_task_info(info: BattleResultTaskInfo) -> bytes:
    return struct.pack(
        ">IIIHHHHH",
        protocol_uint(info.task_id),
        protocol_uint(info.node_id),
        protocol_uint(info.monster_type_id),
        protocol_ushort(info.monster_count),
        protocol_ushort(info.monster_target_count),
        protocol_ushort(info.opponent_count),
        protocol_ushort(info.opponent_target_count),
        protocol_ushort(info.target_skill_used_times),
    )


def pack_battle_over_notice(
    profile: RoleProfile,
    result: int = BATTLE_RESULT_WIN,
    flag: int = 0,
    task_infos: Tuple[BattleResultTaskInfo, ...] = (),
) -> bytes:
    body = struct.pack(
        ">IIIII",
        BATTLE_TYPE_PVE,
        protocol_uint(result, BATTLE_RESULT_WIN),
        protocol_uint(flag),
        0,
        protocol_uint(len(task_infos)),
    )
    for task_info in task_infos:
        body += pack_battle_result_task_info(task_info)
    return (
        body
        + struct.pack(">IiIiIii", 0, 0, 0, 0, 0, 0, 0)
        + struct.pack(">II", protocol_uint(profile.auto_hp), protocol_uint(profile.auto_mp))
    )


def get_equip_stats(good_id: int, level: int = 0) -> EquipStats:
    levels = get_equip_stats_map().get(good_id)
    if not levels:
        return EquipStats()
    if level in levels:
        return levels[level]
    if 0 in levels:
        return levels[0]
    return levels[sorted(levels)[0]]


def get_title_stats(honor_id: int) -> TitleStats:
    return get_title_stats_map().get(honor_id, TitleStats())


def collect_person_stat_bonus(
    profile: RoleProfile,
    equips: Tuple[EquipItem, ...] = (),
    include_equips: bool = False,
) -> PersonStatBonus:
    title_stats = get_title_stats(profile.honor_id)
    bonus = PersonStatBonus(
        hp_max=title_stats.hp_max,
        mp_max=title_stats.mp_max,
        attack=title_stats.attack,
        mattact=title_stats.mattact,
        defense=title_stats.defense,
        mdefense=title_stats.mdefense,
        speed=title_stats.speed,
        spirit=title_stats.spirit,
        resume=title_stats.resume,
        hit=title_stats.hit,
        dodge=title_stats.dodge,
        crit=title_stats.crit,
        fightback=title_stats.fightback,
    )

    if include_equips:
        for equip in equips:
            stats = get_equip_stats(equip.good_id, equip.level)
            bonus.hp_max += stats.hp_max
            bonus.mp_max += stats.mp_max
            bonus.attack += stats.attack
            bonus.mattact += stats.mattact
            bonus.defense += stats.defense
            bonus.mdefense += stats.mdefense
            bonus.speed += stats.speed
            bonus.spirit += stats.spirit
            bonus.resume += stats.resume
            bonus.hit += stats.hit
            bonus.dodge += stats.dodge
            bonus.crit += stats.crit
            bonus.fightback += stats.fightback
            bonus.earth += stats.earth
            bonus.water += stats.water
            bonus.fire += stats.fire
            bonus.wind += stats.wind

    return bonus


def pack_person_battle_stats(profile: RoleProfile, bonus: PersonStatBonus) -> bytes:
    return struct.pack(
        ">HHHHHHHHHHHHHHHH",
        protocol_ushort(profile.attack + bonus.attack),
        protocol_ushort(profile.defense + bonus.defense),
        protocol_ushort(profile.magic_defense + bonus.mdefense),
        protocol_ushort(profile.speed + bonus.speed),
        protocol_ushort(profile.spirit + bonus.spirit),
        protocol_ushort(profile.recovery + bonus.resume),
        protocol_ushort(profile.hit + bonus.hit),
        protocol_ushort(profile.dodge + bonus.dodge),
        protocol_ushort(profile.critical + bonus.crit),
        protocol_ushort(profile.counter + bonus.fightback),
        protocol_ushort(profile.poison_resist),
        protocol_ushort(profile.stone_resist),
        protocol_ushort(profile.sleep_resist),
        protocol_ushort(profile.curse_resist),
        protocol_ushort(profile.confusion_resist),
        protocol_ushort(profile.forget_resist),
    )


def pack_equip_item(equip: EquipItem) -> bytes:
    stats = get_equip_stats(equip.good_id, equip.level)
    body = struct.pack(
        ">IIIHIIHHii",
        equip.unique_id,
        equip.good_id,
        equip.grid_id,
        equip.level or stats.level,
        stats.color_id,
        stats.valid_day,
        stats.duration_max,
        stats.duration,
        stats.hp_max,
        stats.mp_max,
    )

    # attack, magic attack, defense, magic defense, speed, spirit, restore,
    # hit, dodge, crit, fightback, and six anti-status values.
    body += struct.pack(
        ">hhhhhhhhhhhhhhhhh",
        stats.attack,
        stats.mattact,
        stats.defense,
        stats.mdefense,
        stats.speed,
        stats.spirit,
        stats.resume,
        stats.hit,
        stats.dodge,
        stats.crit,
        stats.fightback,
        stats.rpoison,
        stats.rlithification,
        stats.rlethargy,
        stats.rinebriation,
        stats.rconfusion,
        stats.roblivion,
    )

    # crystal_attr, blessType, activated, addBlessValue.
    body += struct.pack(
        ">IIII",
        stats.crystal_attr,
        stats.bless_type,
        stats.activated,
        stats.add_bless_value,
    )

    # gem count, equipKindIdentified, equipLevelIdentify, stone count.
    body += struct.pack(
        ">IIII",
        0,
        stats.equip_kind_identified,
        stats.equip_level_identify,
        0,
    )
    return body


def fixed_bytes(value: str, size: int) -> bytes:
    return value.encode("utf-8")[:size].ljust(size, b"\x00")


def pack_login_protocol(
    profile: RoleProfile,
    equips: Tuple[EquipItem, ...],
    pet: Optional[PetInfo] = None,
) -> bytes:
    body = pack_person_info(profile, equips, pet)

    # LoginProtocol.as reads these after PersonInfo.
    body += struct.pack(">IIIi", int(time.time()), 0, 0, 0)

    # VipMutilExpBuffInfo: uint,int,uint,int,uint,int,int.
    body += struct.pack(">IiIiIii", 0, 0, 0, 0, 0, 0, 0)

    # GetRelationShipProtocol(data, roleInfo.userID) does not read uid when
    # userID is supplied by the caller. It reads six uint fields and a count.
    body += struct.pack(">IIIIIII", 0, 0, 0, 0, 0, 0, 0)
    return body


def pack_honor_change(profile: RoleProfile) -> bytes:
    bonus = collect_person_stat_bonus(profile)
    return struct.pack(
        ">IIIIIIII",
        protocol_uint_field("user_id", profile.user_id),
        protocol_uint_field("honor_id", profile.honor_id),
        0,
        protocol_uint_field("health", profile.health + bonus.hp_max),
        protocol_uint_field("max_health", profile.max_health + bonus.hp_max),
        protocol_uint_field("mana", profile.mana + bonus.mp_max),
        protocol_uint_field("max_mana", profile.max_mana + bonus.mp_max),
        protocol_uint_field("profession_pharse", profile.profession_pharse),
    )


def pack_init_user_info(profile: RoleProfile) -> bytes:
    bonus = collect_person_stat_bonus(profile)
    body = fixed_bytes(profile.nick, 16)
    body += struct.pack(
        ">IIII",
        profile.flag,
        protocol_uint_field("profession", profile.profession),
        protocol_uint_field("color", profile.color, 0xFFFFFF),
        protocol_uint_field("reg_time", profile.reg_time),
    )
    body += struct.pack(
        ">HHHHHH",
        protocol_ushort(profile.stamina),
        protocol_ushort(profile.strength),
        protocol_ushort(profile.endurance),
        protocol_ushort(profile.agility),
        protocol_ushort(profile.intelligence),
        protocol_ushort(profile.remaining_points),
    )
    body += struct.pack(
        ">IIbbbbII",
        protocol_uint_field("health", profile.health + bonus.hp_max),
        protocol_uint_field("mana", profile.mana + bonus.mp_max),
        protocol_byte(profile.earth),
        protocol_byte(profile.water),
        protocol_byte(profile.fire),
        protocol_byte(profile.wind),
        protocol_uint_field("injured_level", profile.injured_level),
        protocol_uint_field("change_body_id", profile.change_body_id),
    )

    # setForInitInfo reads and discards these four uint fields.
    body += struct.pack(
        ">IIII",
        protocol_uint_field("map_id", profile.map_id),
        protocol_uint_field("map_type", profile.map_type),
        protocol_uint_field("pos_x", profile.pos_x),
        protocol_uint_field("pos_y", profile.pos_y),
    )
    body += struct.pack(
        ">II",
        protocol_uint_field("max_health", profile.max_health + bonus.hp_max),
        protocol_uint_field("max_mana", profile.max_mana + bonus.mp_max),
    )
    body += struct.pack(
        ">HHHHHHHHHHHHHHHHH",
        protocol_ushort(profile.attack + bonus.attack),
        0,
        protocol_ushort(profile.defense + bonus.defense),
        protocol_ushort(profile.magic_defense + bonus.mdefense),
        protocol_ushort(profile.speed + bonus.speed),
        protocol_ushort(profile.spirit + bonus.spirit),
        protocol_ushort(profile.recovery + bonus.resume),
        protocol_ushort(profile.hit + bonus.hit),
        protocol_ushort(profile.dodge + bonus.dodge),
        protocol_ushort(profile.critical + bonus.crit),
        protocol_ushort(profile.counter + bonus.fightback),
        protocol_ushort(profile.poison_resist),
        protocol_ushort(profile.stone_resist),
        protocol_ushort(profile.sleep_resist),
        protocol_ushort(profile.curse_resist),
        protocol_ushort(profile.confusion_resist),
        protocol_ushort(profile.forget_resist),
    )
    return body


def pack_more_person_info(
    profile: RoleProfile,
    equips: Tuple[EquipItem, ...],
) -> bytes:
    bonus = collect_person_stat_bonus(profile, equips, include_equips=True)
    body = b""
    body += struct.pack(">I", profile.user_id)
    body += fixed_bytes(profile.nick, 16)

    # ProtocolAnalyzer.setForMoreInfo reads flag, then VIP fields. Unlike the
    # login parser, this protocol has no flag2 field.
    body += struct.pack(
        ">IIIII",
        profile.flag,
        profile.vip_level,
        profile.vip_energy,
        profile.vip_begin,
        profile.vip_end,
    )

    # heroCupTeamID, color, reg_time
    body += struct.pack(">III", profile.hero_cup_team_id, profile.color, profile.reg_time)

    # race, profession
    body += struct.pack(
        ">bb",
        protocol_byte(profile.race, 1),
        protocol_byte(profile.profession, DEFAULT_PROFESSION),
    )

    # professionPharse, honor, xiaomee, pkPoint, energy, level, experience
    body += struct.pack(
        ">IIIIIII",
        protocol_uint_field("profession_pharse", profile.profession_pharse),
        protocol_uint_field("honor_id", profile.honor_id),
        protocol_uint_field("xiaomee", profile.xiaomee),
        protocol_uint_field("pk_point", profile.pk_point),
        protocol_uint_field("energy", profile.energy),
        protocol_uint_field("level", profile.level),
        protocol_uint_field("experience", profile.experience),
    )

    # stamina, strength, endurance, agility, intelligence, remaining points.
    body += struct.pack(
        ">HHHHHH",
        profile.stamina,
        profile.strength,
        profile.endurance,
        profile.agility,
        profile.intelligence,
        profile.remaining_points,
    )

    # hp, mp
    body += struct.pack(
        ">II",
        profile.health + bonus.hp_max,
        profile.mana + bonus.mp_max,
    )

    # earth, water, fire, wind
    body += struct.pack(
        ">bbbb",
        protocol_byte(profile.earth + bonus.earth),
        protocol_byte(profile.water + bonus.water),
        protocol_byte(profile.fire + bonus.fire),
        protocol_byte(profile.wind + bonus.wind),
    )

    # injuredLevel, changeBodyID, mapID, mapType, posX, posY, baseAction, advAction
    body += struct.pack(
        ">IIIIIIII",
        profile.injured_level,
        profile.change_body_id,
        profile.map_id,
        profile.map_type,
        profile.pos_x,
        profile.pos_y,
        profile.base_action,
        profile.adv_action,
    )

    # dir, battleInFront, teamID, teamMemberIndex
    body += struct.pack(
        ">bbII",
        protocol_byte(profile.direction),
        protocol_byte(profile.battle_in_front),
        profile.team_id,
        profile.team_member_index,
    )

    # max health, max mana.
    body += struct.pack(
        ">II",
        profile.max_health + bonus.hp_max,
        profile.max_mana + bonus.mp_max,
    )

    # attack, defense, magic defense, speed, spirit, recovery,
    # hit, dodge, critical, counter, six resistance values.
    body += pack_person_battle_stats(profile, bonus)

    # 32-byte unused string, then detailed equipped item count.
    body += fixed_bytes("", 32)
    body += struct.pack(">b", len(equips))
    for equip in equips:
        body += pack_equip_item(equip)
    return body


def pack_simple_person_info(
    profile: RoleProfile,
    equips: Tuple[EquipItem, ...] = (),
    pet: Optional[PetInfo] = None,
) -> bytes:
    bonus = collect_person_stat_bonus(profile, equips, include_equips=True)
    body = b""
    body += struct.pack(">I", profile.user_id)
    body += fixed_bytes(profile.nick, 16)

    # flag, vipLevel, vipEnergy, vipBegin, vipEnd.
    # FLAG_CREATE makes PersonInfo.isInitInfo true; without it the client
    # replays res/movie/movie_1.swf through movie_3.swf on every login.
    body += struct.pack(
        ">IIIII",
        profile.flag,
        profile.vip_level,
        profile.vip_energy,
        profile.vip_begin,
        profile.vip_end,
    )

    # heroCupTeamID, color, race, profession
    body += struct.pack(
        ">IIbb",
        profile.hero_cup_team_id,
        profile.color,
        protocol_byte(profile.race, 1),
        protocol_byte(profile.profession, DEFAULT_PROFESSION),
    )

    # professionPharse, honor, pkPoint, level
    body += struct.pack(
        ">IIII",
        profile.profession_pharse,
        profile.honor_id,
        profile.pk_point,
        profile.level,
    )

    # health, mana, max health, max mana, injuredLevel, changeBodyID.
    body += struct.pack(
        ">IIIIII",
        profile.health + bonus.hp_max,
        profile.mana + bonus.mp_max,
        profile.max_health + bonus.hp_max,
        profile.max_mana + bonus.mp_max,
        profile.injured_level,
        profile.change_body_id,
    )

    # mapID, mapType, posX, posY, baseAction, advAction
    body += struct.pack(
        ">IIIIII",
        profile.map_id,
        profile.map_type,
        profile.pos_x,
        profile.pos_y,
        profile.base_action,
        profile.adv_action,
    )

    # dir, teamID, teamMemberIndex, isTeamRegistered
    body += struct.pack(
        ">bIII",
        protocol_byte(profile.direction),
        profile.team_id,
        profile.team_member_index,
        profile.is_team_registered,
    )
    body += fixed_bytes("", 16)

    # teamStatus, pkStatus, status, unused 32-byte string
    body += struct.pack(
        ">bbb",
        protocol_byte(profile.team_status),
        protocol_byte(profile.pk_status),
        protocol_byte(profile.status),
    )
    body += fixed_bytes("", 32)

    body += struct.pack(">b", min(len(equips), 127))
    for equip in equips[:127]:
        body += pack_cloth_info(equip)

    body += pack_pet_summary(pet)
    return body


def pack_person_info(
    profile: RoleProfile,
    equips: Tuple[EquipItem, ...] = (),
    pet: Optional[PetInfo] = None,
) -> bytes:
    bonus = collect_person_stat_bonus(profile, equips, include_equips=True)
    body = b""
    body += struct.pack(">I", profile.user_id)
    body += fixed_bytes(profile.nick, 16)

    # flag, flag2, vipLevel, vipEnergy, vipBegin, vipEnd.
    # MainEntry.as skips the opening story movies only when
    # MainManager.roleInfo.isInitInfo is true, which is derived from
    # RoleFlagType.FLAG_CREATE in this flag field.
    body += struct.pack(
        ">IIIIII",
        profile.flag,
        profile.flag2,
        profile.vip_level,
        profile.vip_energy,
        profile.vip_begin,
        profile.vip_end,
    )

    # heroCupTeamID, color, reg_time
    body += struct.pack(">III", profile.hero_cup_team_id, profile.color, profile.reg_time)

    # race, profession. Profession 0 opens CareerSelectModule.swf.
    body += struct.pack(
        ">bb",
        protocol_byte(profile.race, 1),
        protocol_byte(profile.profession, DEFAULT_PROFESSION),
    )

    # professionPharse, honor, xiaomee, pkPoint, energy, level, experience
    body += struct.pack(
        ">IIIIIII",
        protocol_uint_field("profession_pharse", profile.profession_pharse),
        protocol_uint_field("honor_id", profile.honor_id),
        protocol_uint_field("xiaomee", profile.xiaomee),
        protocol_uint_field("pk_point", profile.pk_point),
        protocol_uint_field("energy", profile.energy),
        protocol_uint_field("level", profile.level),
        protocol_uint_field("experience", profile.experience),
    )

    # stamina, strength, endurance, agility, intelligence, remaining points.
    body += struct.pack(
        ">HHHHHH",
        profile.stamina,
        profile.strength,
        profile.endurance,
        profile.agility,
        profile.intelligence,
        profile.remaining_points,
    )

    # health, mana.
    body += struct.pack(
        ">II",
        profile.health + bonus.hp_max,
        profile.mana + bonus.mp_max,
    )

    # earth, water, fire, wind
    body += struct.pack(
        ">bbbb",
        protocol_byte(profile.earth + bonus.earth),
        protocol_byte(profile.water + bonus.water),
        protocol_byte(profile.fire + bonus.fire),
        protocol_byte(profile.wind + bonus.wind),
    )

    # injuredLevel, changeBodyID, mapID, mapType, posX, posY, baseAction, advAction
    body += struct.pack(
        ">IIIIIIII",
        profile.injured_level,
        profile.change_body_id,
        profile.map_id,
        profile.map_type,
        profile.pos_x,
        profile.pos_y,
        profile.base_action,
        profile.adv_action,
    )

    # dir, battleInFront
    body += struct.pack(
        ">bb",
        protocol_byte(profile.direction),
        protocol_byte(profile.battle_in_front),
    )

    # autoHP, autoMP, max health, max mana.
    body += struct.pack(
        ">IIII",
        profile.auto_hp,
        profile.auto_mp,
        profile.max_health + bonus.hp_max,
        profile.max_mana + bonus.mp_max,
    )

    # attack, defense, magic defense, speed, spirit, recovery,
    # hit, dodge, critical, counter, six resistance values.
    body += pack_person_battle_stats(profile, bonus)

    # continueLoginDays and a 28-byte unused string.
    body += struct.pack(">I", profile.continue_login_days)
    body += fixed_bytes("", 28)

    body += struct.pack(">b", min(len(equips), 127))
    for equip in equips[:127]:
        body += pack_cloth_info(equip)

    body += pack_pet_summary(pet)
    return body


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal Mole Hero Flash login server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8989)
    parser.add_argument("--game-ip", default="127.0.0.1")
    parser.add_argument("--game-port", type=int, default=8989)
    parser.add_argument(
        "--db",
        default=os.environ.get("MOER_DB", default_db_path()),
        help="sqlite database path for persisted role, task, item, and equip data",
    )
    parser.add_argument("--log-level", default=os.environ.get("LOG_LEVEL", "INFO"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(message)s",
    )
    login_server = HeroLoginServer(
        host=args.host,
        port=args.port,
        game_ip=args.game_ip,
        game_port=args.game_port,
        db_path=args.db,
    )
    asyncio.run(login_server.serve_forever())


if __name__ == "__main__":
    main()
