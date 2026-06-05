import argparse
import asyncio
import logging
import os
import secrets
import sqlite3
import struct
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Dict, Optional, Set, Tuple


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
CMD_SEEPLAYER_SERVER_ID = 1016
CMD_PERSON_STATUS_CHANGE_NOTICE = 1030
CMD_SET_NOT_ADD_POINT = 1031
CMD_VIP_GET_SESSION = 1040
CMD_CHANGE_CLOTH = 1105
CMD_BAG_GETEDRESSEDCLOTH = 1106
CMD_BAG_GETEQUIP = 1102
CMD_BAG_GET_ITEMLIST = 1109
CMD_TASK_GET_ALL_TASK_INFO = 1161
CMD_TASK_SUBMIT_BUFFER_AND_ACCEPT_TASK = 1162
CMD_TASK_SUBMIT_BUFFER_AND_NODE = 1163
CMD_TASK_SUBMIT_BUFFER = 1165
CMD_TASK_GET_SERVER_BUFFER = 1166
CMD_TASK_GET_LOOP_TASK = 1169
CMD_ACTIVITY_GET_BUFF = 1167
CMD_TITLE_LIST_REQUEST = 1200
CMD_TITLE_EQUIP = 1201
CMD_MAP_GET_MONSTERS = 1350
CMD_PET_GETLIST = 1554
CMD_STORAGE_PET_LIST = 1559
CMD_GET_HOUSE_PET_COUNT = 1564
CMD_SKILL_GETLIST = 1602
CMD_GET_XING = 1610
CMD_GET_RAND_RANGE = 1706
CMD_TREASURE_GET_SERVER_TREASURES = 1904
CMD_MAZE_GET_STATE = 1909
CMD_MAIL_GETLIST = 1952
CMD_GET_NEW_VIP_REWARD_STATUS = 1974
CMD_HERO_GETMAPCUT_SERVER = 2100
CMD_GET_MALL_MONEY = 3200
CMD_GET_MALL_ITEMSINFO = 3201
CMD_GET_MALL_ITEMINFO = 3202
CMD_BUY_MALL_ITEM = 3203

HEADER_LEN = 18
MAX_PACKET_LEN = 8 * 1024 * 1024
TASK_BUFFER_LEN = 128
INITIAL_TASK_ID = 1
INITIAL_TASK_END_NODE_ID = 1
INITIAL_MAP_ID = 11102
INITIAL_POS_X = 400
INITIAL_POS_Y = 200
POST_TUTORIAL_MAP_ID = 11104
POST_TUTORIAL_POS_X = 554
POST_TUTORIAL_POS_Y = 253
TASK_STATE_DISABLE_FINISH = 2
ROLE_FLAG_CREATE = 1 << 1
ROLE_FLAG_NORMAL = 1 << 3
ROLE_FLAG_DRESS_MODE = 1 << 15
DEFAULT_ROLE_FLAG = ROLE_FLAG_CREATE | ROLE_FLAG_NORMAL
DEFAULT_PROFESSION = 1
DEFAULT_HONOR_ID = 2
DEFAULT_HONOR_IDS = (1, 2, 3, 1038)
DEFAULT_MALL_PRICE = 100
DEFAULT_MALL_VIP_PRICE = 80
DEFAULT_MALL_MAX_LIMIT = 99
DEFAULT_MALL_TOTAL_COUNT = 9999
MALL_MODULE_XML_PATH = os.path.join("res", "config", "mallmodule.xml")
COMMODITY_XML_PATH = os.path.join(
    "decompiled",
    "ClientCoreDLL_binary",
    "3_com.mole2.core.config.xml.CommodityXMLConfig_itemsXmlCls_com.mole2.core.config.xml.CommodityXMLConfig_itemsXmlCls.bin",
)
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
    stamina: int = 10
    strength: int = 10
    endurance: int = 10
    agility: int = 10
    intelligence: int = 10
    remaining_points: int = 0
    health: int = 100
    mana: int = 100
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
    status: int = 0
    auto_hp: int = 0
    auto_mp: int = 0
    max_health: int = 100
    max_mana: int = 100
    attack: int = 10
    defense: int = 10
    magic_defense: int = 10
    speed: int = 10
    spirit: int = 10
    recovery: int = 10
    hit: int = 100
    dodge: int = 5
    critical: int = 0
    counter: int = 0
    poison_resist: int = 0
    stone_resist: int = 0
    sleep_resist: int = 0
    curse_resist: int = 0
    confusion_resist: int = 0
    forget_resist: int = 0
    continue_login_days: int = 1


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
    crystal_attr: int = 0
    bless_type: int = 0
    activated: int = 0
    add_bless_value: int = 0
    equip_kind_identified: int = 1
    equip_level_identify: int = 1


EQUIP_TEMPLATES: Dict[int, EquipStats] = {
    # IDs are from ./摩尔勇士装备.txt. Values are conservative starter stats.
    90001: EquipStats(defense=3, mdefense=1, hp_max=20),
    90002: EquipStats(defense=5, mdefense=2, hp_max=30),
    90003: EquipStats(defense=2, hit=1),
    90004: EquipStats(defense=2, speed=1, dodge=1),
    90005: EquipStats(attack=6, hit=1),
    90006: EquipStats(defense=4, fightback=1),
}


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
                continue_login_days INTEGER NOT NULL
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
            """
        )
        self.conn.commit()
        self.migrate_equip_item_columns()
        self.migrate_role_profile_columns()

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

    def close(self) -> None:
        self.conn.close()


class HeroLoginServer:
    def __init__(
        self,
        host: str,
        port: int,
        game_ip: str,
        game_port: int,
        existing_role: bool = False,
        db_path: str = "moer_server.sqlite3",
    ):
        self.host = host
        self.port = port
        self.existing_role = existing_role
        self.db = ServerDatabase(db_path)
        self.servers = [
            GameServer(online_id=1, ip=game_ip, port=game_port, user_count=1),
        ]
        self.sessions: Dict[int, bytes] = {}
        self.created_users: Dict[int, bool] = self.db.load_created_users()
        self.task_states: Dict[int, Dict[int, TaskState]] = {}
        self.task_end_nodes = load_task_end_nodes()
        self.role_profiles: Dict[int, RoleProfile] = {}
        self.item_stacks: Dict[int, Dict[int, ItemStack]] = {}
        self.equip_items: Dict[int, Dict[int, EquipItem]] = {}
        self.user_titles: Dict[int, Set[int]] = {}
        self.current_titles: Dict[int, int] = {}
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
        if packet.cmd not in (CMD_WALK, CMD_CHANGE_CLOTH):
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
            return pack_packet(
                packet.cmd,
                packet.user_id,
                body=pack_simple_person_info(
                    profile,
                    self.get_dressed_equips(packet.user_id),
                ),
            )
        if packet.cmd == CMD_GET_MORE_USERINFO:
            return self.handle_get_more_userinfo(packet)
        if packet.cmd == CMD_WALK:
            return self.handle_walk(packet)
        if packet.cmd == CMD_SET_ROLE_FLAG:
            return self.handle_set_role_flag(packet)
        if packet.cmd == CMD_PERSON_STATUS_CHANGE_NOTICE:
            return self.handle_person_status_change(packet)
        if packet.cmd == CMD_SET_NOT_ADD_POINT:
            return self.handle_set_not_add_point(packet)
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
        if packet.cmd == CMD_SKILL_GETLIST:
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">II", 0, 0))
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
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">III", 0, 0, 0))
        if packet.cmd == CMD_MAZE_GET_STATE:
            return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))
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
        # uint32 roleCreate: 0 opens create-role/new-player flow, 1 enters directly.
        role_create = 1 if self.existing_role or self.created_users.get(user_id) else 0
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
            body += pack_simple_person_info(profile, self.get_dressed_equips(user_id))
        logging.info(
            "list map player user=%s map=%s count=%s players=%s",
            packet.user_id,
            self.get_role_profile(packet.user_id).map_id,
            len(user_ids),
            list(user_ids),
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_create_role(self, packet: Packet) -> bytes:
        self.created_users[packet.user_id] = True
        self.db.save_user_created(packet.user_id, True)
        self.complete_initial_task(packet.user_id)
        self.get_role_profile(packet.user_id)
        logging.info("create role user=%s", packet.user_id)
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
        body = pack_login_protocol(profile, self.get_dressed_equips(packet.user_id))
        return pack_packet(packet.cmd, packet.user_id, body=body)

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
        pos_x, pos_y, step, direction, walk_type = parse_walk_request(packet.body)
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
        body = struct.pack(
            ">IIIHII",
            packet.user_id,
            pos_x,
            pos_y,
            max(0, min(step, 0xFFFF)),
            direction,
            walk_type,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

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

    def handle_person_status_change(self, packet: Packet) -> bytes:
        status_type = read_uint(packet.body, 0, 0)
        status = read_uint(packet.body, 4, 0)
        profile = self.get_role_profile(packet.user_id)
        if status_type == 1:
            profile.team_status = status
        elif status_type == 2:
            profile.pk_status = status
        else:
            profile.status = status
        self.db.save_role_profile(profile)
        body = struct.pack(">III", packet.user_id, status_type, status)
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_set_not_add_point(self, packet: Packet) -> bytes:
        # SET_NOT_ADD_POINT is registered as LoadAwardProtocol on the client:
        # uint count, followed by count pairs of uint itemID and uint num.
        logging.info("set not add point user=%s", packet.user_id)
        return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">I", 0))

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

    def handle_get_mall_money(self, packet: Packet) -> bytes:
        profile = self.get_role_profile(packet.user_id)
        body = struct.pack(">I", max(0, profile.xiaomee) * 100)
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
        current_money = max(0, profile.xiaomee) * 100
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
        body += struct.pack(">II", used_money, surplus_money)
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
                    level=level or get_equip_stats(good_id).level,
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
        self.upsert_task_state(packet.user_id, task_id, buffer_data=buffer_data)
        logging.info("task submit buffer task_id=%s data_id=%s", task_id, data_id)
        return pack_packet(packet.cmd, packet.user_id, body=struct.pack(">II", task_id, data_id))

    def handle_get_server_buffer(self, packet: Packet) -> bytes:
        task_id = read_uint(packet.body, 0, 0)
        state = self.get_task_state(packet.user_id, task_id)
        body = struct.pack(
            ">IIIIIIIIIII",
            task_id,
            state.cur_node_id if state is not None else 0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
        )
        return pack_packet(packet.cmd, packet.user_id, body=body)

    def handle_title_equip(self, packet: Packet) -> bytes:
        # HonorChangeProtocol reads eight uint fields. TITLE_EQUIP and
        # TITLE_NOW_UPDATE both use command 1201 on the client.
        honor_id = read_uint(packet.body, 0, 0)
        if honor_id != 0 and honor_id not in self.get_user_titles(packet.user_id):
            self.add_user_title(packet.user_id, honor_id)
        self.set_current_title(packet.user_id, honor_id)
        profile = self.get_role_profile(packet.user_id)
        body = struct.pack(
            ">IIIIIIII",
            packet.user_id,
            honor_id,
            0,
            profile.health,
            profile.max_health,
            profile.mana,
            profile.max_mana,
            profile.level,
        )
        logging.info("title equip user=%s honor_id=%s", packet.user_id, honor_id)
        return pack_packet(packet.cmd, packet.user_id, body=body)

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
        self.db.save_task(user_id, state)
        return state

    def seed_initial_task(self, user_id: int) -> None:
        user_tasks = self.get_task_states(user_id)
        if INITIAL_TASK_ID not in user_tasks:
            state = TaskState(
                task_id=INITIAL_TASK_ID,
                cur_node_id=0,
                opt_time=int(time.time()),
            )
            user_tasks[INITIAL_TASK_ID] = state
            self.db.save_task(user_id, state)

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
                    honor_id=honor_id,
                    reg_time=int(time.time()),
                    map_id=map_id,
                    pos_x=pos_x,
                    pos_y=pos_y,
                )
                self.db.save_role_profile(profile)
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
                self.db.save_role_profile(profile)
            self.role_profiles[user_id] = profile
        return self.role_profiles[user_id]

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

    def reconcile_task_finish(self, user_id: int, state: TaskState) -> None:
        if self.is_task_finished(state):
            return
        end_nodes = self.task_end_nodes.get(state.task_id)
        if not end_nodes:
            return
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

    def get_item_stacks(self, user_id: int) -> Dict[int, ItemStack]:
        if user_id not in self.item_stacks:
            stacks = self.db.load_item_stacks(user_id)
            if not stacks:
                stacks = {
                    150001: ItemStack(good_id=150001, grid_id=1, count=10),
                    280001: ItemStack(good_id=280001, grid_id=2, count=1),
                }
                for stack in stacks.values():
                    self.db.save_item_stack(user_id, stack)
            self.item_stacks[user_id] = stacks
        return self.item_stacks[user_id]

    def add_mall_item(self, user_id: int, item_id: int, count: int) -> None:
        if is_mall_equip_item(item_id):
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
            return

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

    def get_user_titles(self, user_id: int) -> Set[int]:
        if user_id not in self.user_titles:
            titles = self.db.load_user_titles(user_id)
            if not titles:
                titles = set(DEFAULT_HONOR_IDS)
                for honor_id in titles:
                    self.db.save_user_title(user_id, honor_id)
            self.user_titles[user_id] = titles
        return self.user_titles[user_id]

    def add_user_title(self, user_id: int, honor_id: int) -> None:
        titles = self.get_user_titles(user_id)
        if honor_id not in titles:
            titles.add(honor_id)
            self.db.save_user_title(user_id, honor_id)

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


def read_uint(body: bytes, offset: int, default: int = 0) -> int:
    if offset < 0 or offset + 4 > len(body):
        return default
    return struct.unpack(">I", body[offset : offset + 4])[0]


def read_ushort(body: bytes, offset: int, default: int = 0) -> int:
    if offset < 0 or offset + 2 > len(body):
        return default
    return struct.unpack(">H", body[offset : offset + 2])[0]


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


def read_task_buffer(body: bytes, offset: int) -> bytes:
    if offset < 0 or offset >= len(body):
        return b"\x00" * TASK_BUFFER_LEN
    return normalize_task_buffer(body[offset : offset + TASK_BUFFER_LEN])


def normalize_task_buffer(buffer_data: bytes) -> bytes:
    return buffer_data[:TASK_BUFFER_LEN].ljust(TASK_BUFFER_LEN, b"\x00")


def get_task_buffer_finished_node(buffer_data: bytes) -> int:
    buffer_data = normalize_task_buffer(buffer_data)
    return buffer_data[0] if buffer_data else 0


def load_task_end_nodes(path: str = os.path.join("res", "task", "summary.xml")) -> Dict[int, Set[int]]:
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


def get_map_default_position(map_id: int) -> Tuple[int, int]:
    path = os.path.join("res", "map", f"{map_id}.xml")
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


def is_mall_equip_item(item_id: int) -> bool:
    return 80000 <= item_id < 200000


_COMMODITY_ITEMS: Optional[Dict[int, Tuple[Tuple[int, ...], Tuple[int, ...]]]] = None
_MALL_ITEM_INFOS: Optional[Dict[int, MallCommodityInfo]] = None


def parse_int_attr(element: ET.Element, names: Tuple[str, ...], default: int = 0) -> int:
    for name in names:
        value = element.get(name)
        if value not in (None, ""):
            try:
                return int(value)
            except ValueError:
                return default
    return default


def parse_int_list_attr(value: str) -> Tuple[int, ...]:
    return tuple(int(part) for part in value.split() if part.isdigit())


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
    CMD_PET_GETLIST,
    CMD_GET_HOUSE_PET_COUNT,
    CMD_ACTIVITY_GET_BUFF,
    CMD_GET_RAND_RANGE,
    CMD_MAIL_GETLIST,
    CMD_BAG_GETEDRESSEDCLOTH,
    CMD_GET_XING,
    CMD_GET_NEW_VIP_REWARD_STATUS,
    CMD_MAP_GET_MONSTERS,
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


def get_equip_stats(good_id: int) -> EquipStats:
    return EQUIP_TEMPLATES.get(good_id, EquipStats())


def pack_equip_item(equip: EquipItem) -> bytes:
    stats = get_equip_stats(equip.good_id)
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


def pack_login_protocol(profile: RoleProfile, equips: Tuple[EquipItem, ...]) -> bytes:
    body = pack_person_info(profile, equips)

    # LoginProtocol.as reads these after PersonInfo.
    body += struct.pack(">IIIi", int(time.time()), 0, 0, 0)

    # VipMutilExpBuffInfo: uint,int,uint,int,uint,int,int.
    body += struct.pack(">IiIiIii", 0, 0, 0, 0, 0, 0, 0)

    # GetRelationShipProtocol(data, roleInfo.userID) does not read uid when
    # userID is supplied by the caller. It reads six uint fields and a count.
    body += struct.pack(">IIIIIII", 0, 0, 0, 0, 0, 0, 0)
    return body


def pack_more_person_info(
    profile: RoleProfile,
    equips: Tuple[EquipItem, ...],
) -> bytes:
    equip_hp = 0
    equip_mp = 0
    equip_attack = 0
    equip_defense = 0
    equip_mdefense = 0
    equip_speed = 0
    equip_spirit = 0
    equip_restore = 0
    equip_hit = 0
    equip_dodge = 0
    equip_crit = 0
    equip_fightback = 0

    for equip in equips:
        stats = get_equip_stats(equip.good_id)
        equip_hp += stats.hp_max
        equip_mp += stats.mp_max
        equip_attack += stats.attack
        equip_defense += stats.defense
        equip_mdefense += stats.mdefense
        equip_speed += stats.speed
        equip_spirit += stats.spirit
        equip_restore += stats.resume
        equip_hit += stats.hit
        equip_dodge += stats.dodge
        equip_crit += stats.crit
        equip_fightback += stats.fightback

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
        profile.profession_pharse,
        profile.honor_id,
        profile.xiaomee,
        profile.pk_point,
        profile.energy,
        profile.level,
        profile.experience,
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
    body += struct.pack(">II", profile.health + equip_hp, profile.mana + equip_mp)

    # earth, water, fire, wind
    body += struct.pack(
        ">bbbb",
        protocol_byte(profile.earth),
        protocol_byte(profile.water),
        protocol_byte(profile.fire),
        protocol_byte(profile.wind),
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
    body += struct.pack(">II", profile.max_health + equip_hp, profile.max_mana + equip_mp)

    # attack, defense, magic defense, speed, spirit, recovery,
    # hit, dodge, critical, counter, six resistance values.
    body += struct.pack(
        ">HHHHHHHHHHHHHHHH",
        profile.attack + equip_attack,
        profile.defense + equip_defense,
        profile.magic_defense + equip_mdefense,
        profile.speed + equip_speed,
        profile.spirit + equip_spirit,
        profile.recovery + equip_restore,
        profile.hit + equip_hit,
        profile.dodge + equip_dodge,
        profile.critical + equip_crit,
        profile.counter + equip_fightback,
        profile.poison_resist,
        profile.stone_resist,
        profile.sleep_resist,
        profile.curse_resist,
        profile.confusion_resist,
        profile.forget_resist,
    )

    # 32-byte unused string, then detailed equipped item count.
    body += fixed_bytes("", 32)
    body += struct.pack(">b", len(equips))
    for equip in equips:
        body += pack_equip_item(equip)
    return body


def pack_simple_person_info(
    profile: RoleProfile, equips: Tuple[EquipItem, ...] = ()
) -> bytes:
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
        profile.health,
        profile.mana,
        profile.max_health,
        profile.max_mana,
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

    # petID, petTypeID, petRace, petNick, petLevel
    body += struct.pack(">II", 0, 0)
    body += struct.pack(">B", 0)
    body += fixed_bytes("", 16)
    body += struct.pack(">I", 0)
    return body


def pack_person_info(profile: RoleProfile, equips: Tuple[EquipItem, ...] = ()) -> bytes:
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
        profile.profession_pharse,
        profile.honor_id,
        profile.xiaomee,
        profile.pk_point,
        profile.energy,
        profile.level,
        profile.experience,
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
    body += struct.pack(">II", profile.health, profile.mana)

    # earth, water, fire, wind
    body += struct.pack(
        ">bbbb",
        protocol_byte(profile.earth),
        protocol_byte(profile.water),
        protocol_byte(profile.fire),
        protocol_byte(profile.wind),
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
        profile.max_health,
        profile.max_mana,
    )

    # attack, defense, magic defense, speed, spirit, recovery,
    # hit, dodge, critical, counter, six resistance values.
    body += struct.pack(
        ">HHHHHHHHHHHHHHHH",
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
        profile.poison_resist,
        profile.stone_resist,
        profile.sleep_resist,
        profile.curse_resist,
        profile.confusion_resist,
        profile.forget_resist,
    )

    # continueLoginDays and a 28-byte unused string.
    body += struct.pack(">I", profile.continue_login_days)
    body += fixed_bytes("", 28)

    body += struct.pack(">b", min(len(equips), 127))
    for equip in equips[:127]:
        body += pack_cloth_info(equip)

    # petID, petTypeID, petRace, petNick, petLevel
    body += struct.pack(">II", 0, 0)
    body += struct.pack(">B", 0)
    body += fixed_bytes("", 16)
    body += struct.pack(">I", 0)
    return body


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal Mole Hero Flash login server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8989)
    parser.add_argument("--game-ip", default="127.0.0.1")
    parser.add_argument("--game-port", type=int, default=8989)
    parser.add_argument(
        "--existing-role",
        action="store_true",
        help="skip create-role flow and enter the game as an existing character",
    )
    parser.add_argument(
        "--db",
        default=os.environ.get("MOER_DB", "moer_server.sqlite3"),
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
        existing_role=args.existing_role,
        db_path=args.db,
    )
    asyncio.run(login_server.serve_forever())


if __name__ == "__main__":
    main()
