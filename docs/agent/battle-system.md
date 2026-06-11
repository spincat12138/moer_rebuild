# 战斗系统修改规则

## 适用范围

处理以下任务时先阅读本文档：

- 进入战斗、地图怪物、战斗区/非战斗区。
- `1304/1305/1306/1307/1308/1310/1311/1313/1317/1318/1319/1338/1339/1350/1351` 协议。
- 战斗站位、目标选择、自动战斗、逃跑、防御、恢复类技能、追击、多怪战斗。
- `server/res/config/mapArea.xml`、`server/res/config/monsters.xml`、`BattleActionListConfig`、`SkillXMLConfig`。

本文记录本轮战斗系统补全后的事实来源、协议约定和验证方式。修改战斗前仍应先查客户端反编译代码，不要凭现象猜包体字段。

## 关键入口

- 服务端协议处理：`server/server.py`
- 客户端战斗管理：`decompiled/battle_module_as3/scripts/com/mole2/module/battle/manager/BattleManager.as`
- 客户端动作播放：`decompiled/battle_module_as3/scripts/com/mole2/module/battle/manager/actionPlayBack/BattleActionManager.as`
- 动作阶段处理：`decompiled/battle_module_as3/scripts/com/mole2/module/battle/manager/actionPlayBack/ActionPlayBackProcessor.as`
- 战斗命令发送：`decompiled/ClientCoreDLL_pcode/scripts/com/mole2/core/battle/BattleProgressManager.pcode`
- 协议号：`decompiled/ClientCoreDLL_pcode/scripts/com/mole2/core/net/CommandID.pcode`
- 战斗动作配置资料：`decompiled/ClientCoreDLL_binary/196_com.mole2.core.config.BattleActionListConfig_actionListClass_com.mole2.core.config.BattleActionListConfig_actionListClass.bin`
- 人物/宠物技能配置资料：`decompiled/ClientCoreDLL_binary/157_com.mole2.core.config.SkillXMLConfig_skillXmlCls2_com.mole2.core.config.SkillXMLConfig_skillXmlCls2.bin`
- 服务端战斗动作配置副本：`server/decompiled/ClientCoreDLL_binary/196_com.mole2.core.config.BattleActionListConfig_actionListClass_com.mole2.core.config.BattleActionListConfig_actionListClass.bin`
- 服务端技能配置副本：`server/decompiled/ClientCoreDLL_binary/157_com.mole2.core.config.SkillXMLConfig_skillXmlCls2_com.mole2.core.config.SkillXMLConfig_skillXmlCls2.bin`
- 服务端地图怪物配置：`server/res/config/monsters.xml`
- 客户端地图怪物配置：`client/res/config/monsters.xml`
- 战斗区/非战斗区配置：`server/res/config/mapArea.xml`，客户端副本为 `client/res/config/mapArea.xml`

## 协议事实

### `1608 BATTLE_SET_SKILL_LEVEL`

客户端在战斗中切换技能等级时会发送：

```text
petID:uint
skillID:uint
skillLevel:uint
```

服务端处理位置：

```text
server/server.py:handle_battle_set_skill_level
```

规则：

- `petID == 0` 表示人物技能，非 0 表示宠物技能。
- `skillLevel` 必须大于 0，且不能超过角色/宠物已经学会的技能等级。
- 非法等级应返回 `error=1`，不要静默成功。
- 客户端技能列表只应下发实际可选等级，避免玩家在客户端选择未学习等级后触发 `1608` warning。

### `1308 BATTLE_ROUND_ACTION`

客户端发送位置：

```text
BattleProgressManager.sendAction(atkPetID, aptIsOpponent, aptPos, actionType, actionLevel)
```

服务端读取顺序：

```text
atkPetID:uint
aptIsOpponent:uint
aptPos:uint
actionType:int/uint
actionLevel:uint
```

要点：

- `atkPetID == 0` 表示人物出手，非 0 表示宠物出手。
- `aptIsOpponent == 1` 表示目标在敌方；`0` 表示己方。
- `aptPos` 是目标站位 `posIdx`，不是 petID。
- 没有目标时客户端可能传 `aptPos = -1`，服务端读到 uint 时是 `0xFFFFFFFF`，需要转回 `-1`。
- 自动战斗发送 `actionType = 1000000`，没有目标时应默认选择第一个存活敌方目标。

不要再忽略 `aptIsOpponent/aptPos`，否则会出现“无论点谁都攻击默认敌人”。

### `1310 BATTLE_ROUND_ACTION_RETURN`

`BattleActionInfo` 顶层结构包含：

```text
seq:uint
userID:uint
petID:uint
state1:uint
state2:uint
talkId:int
hp_change:int
mp_change:int
jisheng_userID:uint
jisheng_petID:uint
jisheng_hp_change:short
loop_count:ushort
BattleActionLoopInfo * loop_count
```

单次普通动作通常是一个 `BattleActionInfo` 带一个 loop。追击这类多段技能必须打包成一个 `BattleActionInfo` 带多个 loop，不能拆成多条独立 action。

### `1311 BATTLE_ROUND_SYNC_INFO_RETURN`

客户端用 `_dataBackCount` 等待两个条件：

- `1311` 同步包到达。
- `BattleActionManager.EVENT_ROUND_PLAY_DONE` 动作播放完成。

非结算回合不要把 `1311` 和 `1310` 在同一个响应中立即连续发回，否则客户端可能过早进入下一轮读秒。当前服务端对普通回合延迟发送 `1311`，延迟常量为：

```text
DEFAULT_BATTLE_ROUND_SYNC_DELAY_SECONDS
```

结算回合可在 `1310` 后立即发 `1318/1319`，客户端 `_battleIsOver` 分支会在动作播放完成后退出战斗。

## 战斗状态

当前 `BattleState` 至少需要维护：

- `monsters: List[BattleMonsterState]`：当前战斗内所有怪物。
- `monster_hp`：兼容旧逻辑的总血量或汇总血量。
- `round_actions`：当前回合人物/宠物已提交动作，是回合就绪、重复提交替换和出手顺序的事实来源；人物无主战宠时允许 `petID=0` 提交两次。
- `defending_pet_ids`：本轮按速度轮到后进入防御的己方 petID，人物使用 `0`。
- `role_action_skill_counts`：胜利后需要加技能经验的人物技能次数；人物无主战宠的双动作中每回合最多一次技能计数。
- `awaiting_round_sync`：本回合是否需要延迟发送 `1311`。

`BattleMonsterState` 使用唯一 `pet_id` 表示战斗内怪物实例，`type_id` 表示怪物资源类型。多只同类怪物不能复用同一个 `pet_id`，否则客户端 avatar ID 会冲突。

## 伤害计算

服务端伤害计算入口集中在 `server/server.py`：

- 战斗单位数据：`BattleUnit`、`BattleTarget`
- 总伤害入口：`calculate_battle_unit_skill_damage`
- 普攻公式：`calculate_battle_normal_attack_damage`
- 暴击加成：`calculate_battle_critical_bonus`
- 法术公式：`calculate_battle_magic_damage`
- 技能倍率：`battle_skill_damage_ratio`
- 水晶克制：`battle_crystal_multiplier`
- 种族克制：`battle_race_multiplier`

`BattleUnit` 和 `BattleTarget` 必须携带面板攻防、等级、种族、水晶属性和暴击值；法术伤害还需要施法者魔攻、双方魔防/精神、施法者武器类型和法术元素。单体、多目标、斗气、追击等造成伤害的动作都应逐个目标调用统一伤害入口，不要在动作外预先算一个固定伤害后复用到所有目标。

真实攻防：

```text
真实攻击 = 1500 + 0.3 * (宠物面板攻击 - 1500)
真实防御 = 1500 + 0.3 * (宠物面板防御 - 1500)
```

普攻伤害：

```text
普攻伤害 = 3.5 * 真实攻击^2 / (真实攻击 + 3.1 * 真实防御) * 水晶克制倍率 * 种族克制倍率
```

技能伤害：

```text
技能伤害 = 普攻伤害 * 技能倍率
```

物理暴击总伤害：

```text
物理暴击总伤害 = 技能伤害 + 暴击加成
```

暴击加成：

```text
暴击加成 = 0.5 * 真实防御 * 1.15 * 种族克制倍率 * 技能倍率 * 等级压制倍率
```

这里的 `1.15` 是固定水晶克制倍率，表示暴击加成默认按水晶半克计算；暴击加成不读取当前双方真实水晶克制状况。

暴击加成等级压制：

```text
高等级 A 打低等级 B：等级压制倍率 = (A / B) ^ 0.5
低等级 B 打高等级 A：等级压制倍率 = B / A
同等级：等级压制倍率 = 1
```

暴击触发当前使用出手者的 `critical/bisha` 面板值作为百分比概率，并夹在 `0..100`。触发暴击时，服务端在 loop 的 `state2` 中追加 `BATTLE_STATE2_CRITICAL = 0x0400`，对应客户端 `AvatarState.BISHA`。

技能倍率来源：

- 优先从 `server/res/config/client_core/skill.xml` 的等级描述解析 `造成 X 倍`。
- 对“提升/提高 X% 物理攻击力，对目标进行物理攻击”这类描述，倍率按 `1 + X%` 解析。
- 解析不到倍率时默认 `1.0`。
- 追击、崩牙等已有专用规则继续通过 `chase_damage_ratio`、`bengya_damage_ratio` 传入倍率。
- 法术技能 `2001..2012` 和 `7001..7012` 不使用物理技能倍率，统一走下方“法术伤害”公式。

水晶克制当前按双方地、水、火、风四属性配比计算：半克约 `1.15`，全克最高 `1.3`，被全克最低 `0.7`，无可比较属性时为 `1.0`。若后续找到官方水晶克制表，应只替换 `battle_crystal_multiplier`。

种族克制当前通过 `BATTLE_RACE_MULTIPLIERS` 集中表达。仓库内暂未找到权威种族克制表，因此默认 `1.0`；后续补表时不要在各技能分支里散写倍率。

### 法术伤害

法术伤害公式来源于 `普适法伤计算公式.docx`。服务端入口为 `calculate_battle_magic_damage`，动作元素从 `server/res/config/client_core/battle_action_list.xml` 的 `Earth/Water/Fire/Wind` 读取。

法术技能范围：

```text
单体法术：2001-2004、7001-7004
T 型法术：2005-2008、7005-7008
全体法术：2009-2012、7009-7012
```

基准值 `x`：

```text
单体：
法宠/无杖人物          415 715 1015 1315 1615 1915 2215 2515 2815 3115
带杖魔法师/传教        524 904 1283 1663 2042 2422 2801 3181 3560 3940
带杖黑魔/圣言          620 1068 1517 1965 2414 2862 3311 3759 4208 4656

T 型：
法宠/无杖人物          249 429 609 789 969 1149 1329 1509 1689 1869
带杖魔法师/传教        314 542 770 998 1225 1453 1681 1908 2136 2364
带杖黑魔/圣言          372 641 910 1179 1448 1717 1986 2255 2525 2794

全体：
法宠/无杖人物          166 286 406 526 646 766 886 1006 1126 1246
带杖黑魔               248 427 606 786 965 1145 1324 1503 1683 1862
```

最终法伤：

```text
最终法伤 = x * z * y * k * m * e * f * t (* g) * h
```

各倍率含义：

- `z` 精神修正。记 `A = 施法者精神 / 目标精神`：`A >= 1.2` 为 `1.0`；`1.20 > A > 1.14` 为 `0.9`；`1.14 >= A > 1.05` 为 `0.82`；`1.05 >= A >= 0.98` 为 `0.63`；`0.98 > A > 0.90` 为 `0.55`；`0.90 >= A >= 0.80` 为 `0.36`；`0.80 > A > 0.70` 为 `0.27`；`0.70 >= A` 为 `0.09`。
- `y` 魔抗削弱。施法者魔攻 `w = 称号 + 装备 + 法杖 + 智慧石`；`净魔抗 = max(0, 目标魔抗 - 0.3 * w)`。净魔抗 `<= 1200` 时 `y = 1 - 净魔抗 / 1500`，否则 `y = 0.2`。
- `k` 水晶克制。`k = 1 + 0.3 * [(a1-c1)(b2-d2) - (a2-c2)(b1-d1)] / 100`，其中 `a/b/c/d` 依次表示地/水/火/风，`1` 为施法者水晶，`2` 为目标水晶。
- `m` 元素魔法克制。`m = 1 + 0.35 * [(a1-c1)(b2-d2) - (a2-c2)(b1-d1)] / 100`，其中 `1` 为法术元素，`2` 为目标水晶；单属性法术对应属性为 `10`，其它属性为 `0`，无属性法术四项都为 `0`。
- `e` 魔攻增伤。法宠和无杖人物跳过此步，按 `1.0` 处理。带杖魔法师/传教按 `w / (11,44,77,110,143,176,209,242,275,308)`，带杖黑魔/圣言按 `w / (100,390,685,975,1270,1560,1855,2145,2440,2730)`，并封顶 `1.0`。
- `f` 精神增伤。按 `施法者精神 / (123,143,163,183,203,223,243,263,283,303)`，并封顶 `1.0`。
- `t` 种族克制。种族全克 `1 + 0.2 / m`，半克 `1 + 0.1 / m`，被半克 `1 - 0.1 / m`，被全克 `1 - 0.2 / m`。当前由 `BATTLE_RACE_MULTIPLIERS` 推导克制档位；表为空时为 `1.0`。
- `g` 圣言对不死系克制。仅圣言职业攻击不死系目标时启用，1-10 级分别为 `1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4, 1.45, 1.5, 1.55`。
- `h` 等级压制。施法者等级 `M >= N` 时 `h = (M / N) ^ 0.5`；`M < N` 时 `h = 1.0`。

当前实现边界：

- 人物魔攻来自 `TitleStats.mattact + EquipStats.mattact`；智慧石若后续有独立来源，应汇入同一 `magic_attack` 字段，不要在公式里另开分支。
- 人物魔防使用 `RoleProfile.magic_defense + mdefense`；宠物和怪物当前没有独立魔防持久化字段，战斗内按 `0` 处理，精神使用宠物/怪物面板精神。
- 全体法术文档只给了“法宠/无杖人物”和“带杖黑魔”两行基准值；当前只有带杖黑魔使用黑魔全体表，其它施法者使用普通全体表。
- 法术伤害不进入物理暴击分支；若后续找到法术暴击规则，应新增独立公式，不要复用物理暴击加成。

## 站位约定

战斗站位不能按简单的 `0 1 2 3 4 / 5 6 7 8 9` 横排理解。客户端 `BattleFieldPosConfig.getNearByThreePosIdx(posIdx)` 使用的视觉排列是：

```text
前排: 3   1   0   2   4
后排: 8   6   5   7   9
```

单人战斗己方常用站位：

- 主战宠：前排中间，`posIdx = 0`
- 人物：后排中间，`posIdx = 5`
- 第一助战宠：前排右侧，`posIdx = 1`
- 第二助战宠：前排左侧，`posIdx = 2`

敌方怪物：

- 使用 `posIdx = 0..4`。
- 目标选择按 `aptPos` 匹配怪物 `posIdx`。
- 如果目标无效、死亡或没有目标，默认选第一个存活怪物。

### T 型范围

T 型法术范围以客户端表为准。服务端应先取“当前选中的目标位 + 该目标位的相邻 T 位”，再按实际存在且存活的单位过滤目标；不要把不存在的位置补成其它单位，也不要按普通横排邻接推导。

服务端对应常量：

```text
BATTLE_T_SHAPE_NEARBY_POSITIONS
```

范围表：

```text
0 -> 1,2,5
1 -> 3,0,6
2 -> 0,4,7
3 -> 1,8
4 -> 2,9
5 -> 6,7,0
6 -> 8,5,1
7 -> 5,9,2
8 -> 6,3
9 -> 7,4
```

示例：

- 选择 `0` 时，理论命中 `0,1,2,5`；单人战斗己方四个常用位置都存在时会全部受击。
- 选择 `1` 时，理论命中 `1,3,0,6`；单人战斗己方通常只有 `1,0` 存在，因此只命中 `1,0`。
- 选择 `2` 时，理论命中 `2,0,4,7`；单人战斗己方通常只有 `2,0` 存在，因此只命中 `2,0`。
- 选择 `5` 时，理论命中 `5,6,7,0`；单人战斗己方通常只有 `5,0` 存在，因此只命中 `5,0`。

## 地图怪物

地图怪物来源：

```text
server/res/config/monsters.xml
```

规则：

- `map` 节点的 `count` 是该地图怪物数量上限。
- `monster/boss` 节点自己的 `count` 优先于 map `count`。
- 服务端生成战斗怪物时最多生成 5 只，和常见敌方站位数保持一致。
- XML 注释里的 map 不参与解析。
- 同一个 `groupID` 可能出现在多张地图；触发战斗时应优先用当前角色 `map_id + group_id + refresh_id` 找具体 spawn，找不到再用 groupID fallback。

`1350 MAP_GET_MONSTERS` 只应返回战斗区实际可见怪物；非战斗区返回 0。

## 动作规则

### 普通攻击和目标选择

攻击动作必须使用 `aptIsOpponent/aptPos` 选择目标：

- 敌方目标：按怪物 `posIdx` 找存活怪物。
- 己方目标：按己方 `posIdx` 找人物、主战宠或辅助宠。
- 自动战斗没有目标时默认敌方第一个存活目标。

### 自动战斗

客户端自动战斗发送：

```text
actionType = 1000000
aptIsOpponent = 0
aptPos = -1
```

服务端应翻译为：

- 人物：普通攻击 `10`
- 宠物：普通攻击 `5010`

并强制按敌方默认目标处理，否则会误判成己方目标，导致动画不播放或卡住。

### 防御

防御动作类型来自 `BattleActionListConfig`：

- 人物防御 `701`
- 宠物防御 `5701`

客户端配置中 `701/5701` 是近身动作，直接放进 `1310` 会导致角色走位或翻转。当前规则：

- 选择防御时不把本方防御动作放进 `1310` 播放列表。
- 按速度轮到防御动作时，只在服务端把出手者加入 `defending_pet_ids`。
- 怪物攻击命中防御目标时，在怪物攻击 loop 的目标状态里带 `state2 = BATTLE_STATE2_DEFENSE`。
- 防御动画只在受击响应阶段播放，不在选择防御时主动播放。

### 恢复类技能

`Type=4` 走回血逻辑，目标应按 `aptIsOpponent/aptPos` 选择己方目标，不应默认攻击敌方。

### 斗气

人物斗气：`107`。

相关来源：

```text
server/decompiled/ClientCoreDLL_binary/157_com.mole2.core.config.SkillXMLConfig_skillXmlCls2_com.mole2.core.config.SkillXMLConfig_skillXmlCls2.bin
server/decompiled/ClientCoreDLL_binary/196_com.mole2.core.config.BattleActionListConfig_actionListClass_com.mole2.core.config.BattleActionListConfig_actionListClass.bin
```

客户端配置要点：

- `SkillXMLConfig` 中必须启用 `ID=107` 的人物技能配置，否则技能栏不显示。
- `BattleActionListConfig` 中必须启用 `Action ID=107`。
- 斗气是人物技能，武器限制需要覆盖当前可用武器；本轮已补 `Weapon=1` 和 `Weapon=2`，否则释放时会报武器不符。

服务端处理位置：

```text
server/server.py:resolve_douqi_battle_action
server/server.py:douqi_target_count
server/server.py:pack_battle_round_action_list
```

目标数量规则：

- 斗气按技能等级决定目标数量，不是连续释放多次技能。
- 奇数等级固定目标数：`1级=1`、`3级=2`、`5级=3`。
- 偶数等级随机在相邻区间内取值：`2级=1~2`、`4级=2~3`。
- 服务端先选客户端指定 `aptPos` 对应的存活怪物，再按敌方 `posIdx` 从小到大补足其它存活怪物。

动作打包规则：

- 每个目标对应一个光球/loop。
- 多个光球必须保持同一个 `seq`，即 `BattleActionResult(split_loops_as_same_sequence=True)`。
- `pack_battle_round_action_list` 遇到 `split_loops_as_same_sequence=True` 时，会把多个 loop 拆成多条 action，但共用同一个 `seq`；客户端会表现为同一次技能同时攻击多个目标。
- 不要把斗气实现成连续多次释放，也不要用不同 `seq` 表示多个目标，否则视觉和回合语义都会变成多次独立出手。

### 逃跑

逃跑是普通回合动作，不能点击后立即结束：

- 人物选择逃跑后，主战宠仍需要选择动作。
- 进入速度队列后，轮到逃跑者出手才设置 `escaped=True`。
- 逃跑成功发 `1319`，结果为 `LOSE` 且 `flag=1`；不要发胜利奖励 `1318`。

### 追击

人物追击：`102`。

宠物追击：`5102`。

技能 XML 描述的多段规则：

- 1-2 级：2 下，每下约 0.7 倍伤害。
- 3-4 级：3 下，每下约 0.5 倍伤害。
- 5-6 级：4 下，每下约 0.4 倍伤害。
- 7-8 级：5 下，每下约 0.34 倍伤害。
- 9-10 级：6 下，每下约 0.3 倍伤害。

追击打包要求：

- 追击必须保持为同一个播放序号 `seq`。
- 每一击可以打包成同一 `seq` 下的一条 `BattleActionInfo`，每条带一个 `BattleActionLoopInfo`。
- 这样客户端会把它识别为同一次多目标近战，并在随机目标变化时重新走到目标前方。

不要把追击拆成不同 `seq` 的多条独立行动，否则客户端会当成多次独立出手。

## 胜负结算

胜利判断应以所有怪物实例 `hp <= 0` 为准，不要只看单个 `monster_hp`。

注意血量显示和服务端内部血量必须同源。当前怪物显示血量和服务端结算血量都使用：

```text
DEFAULT_BATTLE_MONSTER_HP
```

如果客户端显示 0 血但服务端不结算，优先检查 `pack_monster_battle_avatar` 的 `hp/hp_max` 是否与 `BattleState` 内部 HP 一致。

## 已验证过的冒烟点

修改 `server/server.py` 后至少运行：

```text
python -m py_compile server/server.py
```

本轮已做过的协议级冒烟包括：

- 普通非结算回合返回 `[1308, 1313, 1310]`，不再立即携带 `1311`。
- `1311` 由服务端延迟写回。
- 怪物显示血量为 `120/120`，与服务端内部 HP 一致。
- AUTO 自动战斗命中敌方默认目标。
- 追击 7 级打包为 1 个 action、5 个 loop。
- `1608` 已支持战斗中选择技能等级，非法等级返回 `error=1`。
- 技能列表下发等级改为已学习等级，客户端只显示可选等级。
- 斗气 `107` 可在技能栏显示，释放时不再报武器不符。
- 斗气 2 级按 `1~2` 个目标随机命中，不固定为 2 个。
- 斗气 5 级以同一 `seq` 同时生成 3 个光球攻击 3 个敌人，不是连续释放 3 次技能。
- `11201/group3306` 可生成 2 只怪物。
- 指定 `aptPos` 可以命中对应怪物实例。
- 怪物 HP 归零后不再追加怪物攻击，并进入胜利结算。

## 已知边界

- 当前服务端没有完整持久化战斗内人物/宠物 HP，怪物攻击主要用于动作播放和回合同步。
- `1311` 延迟是服务端侧近似动作播放完成的方案；若后续补客户端回放完成回执，应改成由客户端回执触发同步。
- 多怪物实例使用派生 petID 保证 avatar ID 唯一；后续如果找到官方怪物实例 ID 规则，应优先按官方规则替换。

## 战斗回合等待与 SWF 更新

### 背景

客户端 `BattleManager` 进入下一轮操作需要两个条件：

- 收到服务端 `1311 BATTLE_ROUND_SYNC_INFO_RETURN`。
- 收到客户端本地 `BattleActionManager.EVENT_ROUND_PLAY_DONE`。

`EVENT_ROUND_PLAY_DONE` 是 Flash 客户端内部事件，默认不会上报服务端。因此服务端无法精确知道动画是否真正播放完；客户端需要在收到该事件后继续确认本地视觉表现已经空闲，再开放下一轮选择。

### 服务端等待逻辑

位置：`server/server.py`

相关常量：

```python
DEFAULT_BATTLE_ROUND_SYNC_DELAY_SECONDS = 4.5
MAX_BATTLE_ROUND_SYNC_DELAY_SECONDS = 15.0
BATTLE_ROUND_SYNC_BASE_DELAY_SECONDS = 1.8
BATTLE_ROUND_SYNC_ACTION_DELAY_SECONDS = 1.35
BATTLE_ROUND_SYNC_LOOP_DELAY_SECONDS = 0.75
```

普通非结算回合流程：

1. 服务端收到本回合全部己方行动。
2. 解析并生成 `1310 BATTLE_ROUND_ACTION_RETURN`。
3. 根据本回合 `BattleActionResult` 数量和 loop 数估算 `1311` 延迟。
4. 异步延迟发送 `1311 BATTLE_ROUND_SYNC_INFO_RETURN`。

估算函数：

```python
estimate_battle_round_sync_delay(round_results)
```

当前规则：

```text
delay = 1.8 + action_count * 1.35 + loop_count * 0.75
delay = max(4.5, min(delay, 15.0))
```

### 客户端等待逻辑

源码备份：

```text
src/battle_module_as3/scripts/com/mole2/module/battle/manager/BattleManager.as
src/battle_module_as3/scripts/com/mole2/module/battle/model/AvatarModel.as
```

反编译工作源码：

```text
decompiled/battle_module_as3/scripts/com/mole2/module/battle/manager/BattleManager.as
decompiled/battle_module_as3/scripts/com/mole2/module/battle/model/AvatarModel.as
```

运行 SWF：

```text
client/module/com/mole2/module/battle/battle.swf
client/module/com/mole2/module/app/battle/battle.swf
```

客户端现在使用播放状态门闩，不再使用固定 `800ms + 1000ms` 兜底：

1. `BattleManager.onRoundPlayDone` 只记录 `_waitingRoundPlayDoneSignal`，不立即让 `_dataBackCount` 加一。
2. `BattleManager.roundPlayDone` 在非结算回合只记录 `_waitingBeginUserOperation`，不立即调用 `BattleUIManager.beginUserOperation()`。
3. `BattleManager.checkBattlePresentationDone` 挂在 `BattleLevelManager.fighterLevel` 的 `ENTER_FRAME` 上，持续检查 `BattleActionManager.isPlaying` 和所有 avatar 的 `battlePresentationBusy`。
4. `AvatarModel.battlePresentationBusy` 会覆盖 TweenLite 位移、飞行物弹道、播放中的特效 MovieClip 和特殊技能列表。
5. 只有播放队列与所有 avatar 视觉表现都空闲后，客户端才接收本地回合播放完成信号并开放下一轮技能选择。

这样客户端等待依据来自实际播放状态，而不是按固定毫秒数猜测动画时长。

### 更新 SWF 流程

1. 修改反编译工作源码：

```text
decompiled/battle_module_as3/scripts/com/mole2/module/battle/manager/BattleManager.as
```

2. 同步备份到 `src/`：

```powershell
Copy-Item -LiteralPath 'decompiled\battle_module_as3\scripts\com\mole2\module\battle\manager\BattleManager.as' `
  -Destination 'src\battle_module_as3\scripts\com\mole2\module\battle\manager\BattleManager.as' -Force

Copy-Item -LiteralPath 'decompiled\battle_module_as3\scripts\com\mole2\module\battle\model\AvatarModel.as' `
  -Destination 'src\battle_module_as3\scripts\com\mole2\module\battle\model\AvatarModel.as' -Force
```

3. 使用 FFDEC 导入两个 SWF：

```powershell
tools\ffdec\ffdec-cli.exe -onerror abort -importScript `
  client\module\com\mole2\module\battle\battle.swf `
  client\module\com\mole2\module\battle\battle.codex-test.swf `
  decompiled\battle_module_as3\scripts

tools\ffdec\ffdec-cli.exe -onerror abort -importScript `
  client\module\com\mole2\module\app\battle\battle.swf `
  client\module\com\mole2\module\app\battle\battle.codex-test.swf `
  decompiled\battle_module_as3\scripts
```

4. 反编译测试 SWF 并确认固定延时常量已不存在、新门闩逻辑存在：

```powershell
tools\ffdec\ffdec-cli.exe -onerror ignore -export script tmp\battle-test-export `
  client\module\com\mole2\module\battle\battle.codex-test.swf

tools\ffdec\ffdec-cli.exe -onerror ignore -export script tmp\app-battle-test-export `
  client\module\com\mole2\module\app\battle\battle.codex-test.swf

rg -n "ROUND_PLAY_DONE_DELAY_MS|BEGIN_USER_OPERATION_DELAY_MS" tmp
rg -n "battlePresentationBusy|checkBattlePresentationDone|beginBattleMotion|beginFlyObject" tmp
```

5. 覆盖正式 SWF 前，在各自目录创建 `backup/` 并保存原文件。

6. 覆盖正式 SWF 后清理 `*.codex-test.swf` 和 `tmp/`。

### 已知限制

- 服务端仍不能直接接收客户端动作播放完成事件。
- 最精确方案是新增客户端 ACK 协议：客户端在 `EVENT_ROUND_PLAY_DONE` 且视觉表现确认结束后上报服务端，服务端收到 ACK 再发 `1311`。
- 当前方案是兼容性更好的本地播放状态门闩方案，避免新增协议和客户端网络层改动。
