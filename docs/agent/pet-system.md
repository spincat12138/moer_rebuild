# 宠物系统与经验树修改规则

## 适用范围

处理以下任务时读取本文档：

- 宠物背包、宠物详情、宠物状态、宠物仓库
- 宠物技能新增、删除、解锁、显示异常
- 宠物转生、成长值、等级重置
- 精灵经验树、房屋经验树信息、给角色或宠物分经验
- `1551/1552/1553/1554/1558/1559/1564/1565/1586/1587`
- `1601/1602/1603/1605/1606/1607/1611`
- `1036/2000/2001/4003`

本文档记录本轮宠物系统补全后的事实来源、协议入口、数据库约束和验证方式。修改前仍应以客户端反编译读取顺序为准，不要凭字段名猜包体。

## 关键入口

- 服务端协议处理：`server/server.py`
- 数据库访问：`ServerDatabase`
- 协议命令号：`decompiled\ClientCoreDLL_pcode\scripts\com\mole2\core\net\CommandID.pcode`
- 宠物信息结构：`decompiled\ClientCoreDLL\scripts\com\mole2\core\info\PetInfo.as`
- 宠物仓库简表结构：`decompiled\ClientCoreDLL\scripts\com\mole2\core\info\PetStorehouseInfo.as`
- 宠物管理器：`decompiled\ClientCoreDLL\scripts\com\mole2\core\manager\PetsManager.as`
- 宠物仓库模块：`client\module\com\mole2\module\app\PetStorehouseShowModule.swf`
- 房屋管理器：`decompiled\verify_core_mallconfig_current\scripts\com\mole2\core\manager\HouseManager.as`
- 经验树模块源码导出目录：
  - `decompiled\ExpTreeModule_as3`
  - `decompiled\MatureExperienceModule_as3`
  - `decompiled\MatureExperiencePanelModule_as3`
- 宠物静态配置资料：`decompiled\ClientCoreDLL_binary\169_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls.bin`
- 等级经验资料：`decompiled\ClientCoreDLL_binary\172_com.mole2.core.config.xml.LevelExp_expXmlCls_com.mole2.core.config.xml.LevelExp_expXmlCls.bin`
- 服务端宠物静态配置副本：`server\decompiled\ClientCoreDLL_binary\169_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls.bin`
- 服务端等级经验副本：`server\decompiled\ClientCoreDLL_binary\172_com.mole2.core.config.xml.LevelExp_expXmlCls_com.mole2.core.config.xml.LevelExp_expXmlCls.bin`

## 数据库事实来源

宠物数据只从 SQLite 读取，不要在服务端函数里默认初始化一只宠物。

当前相关表：

- `pets`：宠物主体属性、等级、状态、成长、转生字段。
- `pet_skills`：宠物技能列表。
- `house_states`：房屋/经验树状态。

`house_states` 字段：

- `user_id`：主键。
- `tree_exp`：精灵经验树剩余经验，`2000` 打开经验树时返回，`1036` 分配成功后扣减。
- `experience`：成熟经验/阶段值，`HouseGetInfoProtocol.experience` 读取。
- `updated_at`：更新时间。

## 默认宠物数据约定

用户要求默认宠物不要在服务端初始化函数里创建，而是直接在数据库中初始化。

- 每个精灵的初始天赋技能应优先使用 `PetXMLConfig` 中对应 `Type` 节点下的 `TalentSkill` 子节点作为候选来源，不要手写推测技能列表。

后续改技能时优先查资源、配置和反编译模块，不要只按面板显示补硬编码。

## 宠物静态配置

宠物名字、种族、偏向、属性相性、种族基数、捕捉地点、描述等静态资料，以客户端内置 `PetXMLConfig` XML 为准：

```text
server\decompiled\ClientCoreDLL_binary\169_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls.bin
```

不要在服务端按宠物 ID 手写名字、种族、物理/魔法偏向或五项成长系数；需要这些资料时，应解析该 XML 的 `Type` 节点。

常用字段：

- `ID`：宠物类型 ID，对应 `PetInfo.type_id` / 客户端 `typeID`。
- `Name`：宠物名字，客户端 `PetXMLConfig.getPetName()` 读取；如果 `MonsterName` 不为空，客户端会优先显示 `MonsterName`。
- `Race`：宠物种族，客户端 `PetXMLConfig.getPetRace()` 读取。
- `Style`：宠物偏向，客户端 `PetXMLConfig.getPetStyleID()` 读取；`0/1` 为物理型，`2` 为魔法型。
- `Earth/Water/Fire/Wind`：地、水、火、风属性相性。
- `PhysiFactor/StrenFactor/EndurFactor/QuickFactor/IntelFactor`：体力、力量、耐力、速度、智力种族基数。
- `SkillsBar`：技能格相关配置。
- `TalentSkill` 子节点：天赋技能候选 ID 列表，读取其 `ID` 属性中的空格分隔整数。例如 `<TalentSkill ID="5102 5106 8701 8801" ...>` 表示该宠物的天赋技能候选 ID 为 `5102`、`5106`、`8701`、`8801`。客户端 `PetXMLConfig.getPetTalentSkillList()` 会读取该子节点。
- `CaptureAdd/CaptureArea`：捕捉地图和面板显示捕捉地点。
- `Desc`：宠物描述。
- `ResID`：存在时用于覆盖资源 ID；客户端 `getPetResID()` 会优先返回 `ResID`。

五项基数与成长规则：

```text
成长 = 体基数 + 力基数 + 耐基数 + 敏基数 + 智基数
满成长值 = pet.xml 中标准五项基数之和
```

`pet.xml` 中的 `PhysiFactor/StrenFactor/EndurFactor/QuickFactor/IntelFactor` 是该宠物的标准五项基数。实际宠物五项基数允许在一定范围内波动，但五项基础基数之和必须等于该宠物成长值；没有明确随机规则时，服务端按 `pet.xml` 标准基数生成。后天分配的努力点不计入成长值。

这里的五项基数和成长值描述的是宠物 `1` 级基础。升级后，服务端按以下规则增加当前等级的五项基础总点数：

```text
0转每升1级，五项基础总点数平均增加 = 0.045 * 成长
当前等级五项基础总点数 = 成长 / 5 + (level - 1) * 0.045 * 成长
```

服务端内部用基数存储，点数和基数换算比例为 `1 点 = 5 基数`，因此每升 1 级对应总基数平均增加 `0.225 * 成长`。新增的等级基础基数按宠物 1 级五项基数比例分配；转生后使用转生后的 `grow_value` 继续套用该规则。

服务端 `PetInfo.physique/strength/endurance/quick/intelligence` 存储当前等级有效五项基数，不存储面板显示点数。当前等级有效五项基数包含 `1` 级基础、等级成长和已分配努力点；`grow_value` 始终表示 `1` 级基础成长，不得用当前等级五项总和覆盖。面板左侧显示值由有效基数除以 `5` 后取整得到；右侧能力值计算必须使用除以 `5` 后带小数的实际点数。

```text
体力 = 体基数 / 5
力量 = 力基数 / 5
耐力 = 耐基数 / 5
敏捷 = 敏基数 / 5
智力 = 智基数 / 5

生命 = 40*体力 + 10*力量 + 15*耐力 + 15*敏捷 + 5*智力 + 100
攻击 = 1*体力 + 13.5*力量 + 1.5*耐力 + 1.5*敏捷 + 1*智力 + 100
防御 = 1*体力 + 1.5*力量 + 15*耐力 + 1.5*敏捷 + 1*智力 + 100
速度 = 0.5*体力 + 1*力量 + 1*耐力 + 10*敏捷 + 0.5*智力 + 100
魔力 = 1*体力 + 2*力量 + 2*耐力 + 2*敏捷 + 10*智力 + 20
恢复力 = 0.8*体力 - 0.1*力量 - 0.1*耐力 + 0.2*敏捷 - 0.3*智力 + 100
精神 = -0.3*体力 - 0.1*力量 + 0.2*耐力 - 0.1*敏捷 + 0.8*智力 + 100
```

协议返回给客户端的五维字段应为 `int(基数 / 5)`，用于面板显示；服务端派生属性计算不能使用该取整值。后续涉及宠物初始值、成长展示、偏向判断或图鉴资料时，应先查该 XML 和客户端 `PetXMLConfig`/`PetInfoUtils`，不要从现有数据库五维反推静态配置。

## 宠物协议

当前服务端已补过的宠物协议：

- `1551 CMD_PET_CHANGE_FLAG`：修改宠物状态。客户端会读两个 `uint`，返回当前宠物 ID 和被切成待命的旧主战宠物 ID。
- `1552 CMD_PET_CHANGE_NICK`：修改昵称，读取 `petID:uint + 16字节昵称`。
- `1553 CMD_PET_GETINFO`：单只宠物详情，返回完整 `PetInfo`。
- `1554 CMD_PET_GETLIST`：宠物列表，先 `count:uint`，后接多条完整 `PetInfo`。
- `1558 CMD_PET_FOLLOW`：设置精灵是否跟随。请求体 `petID:uint`，`0` 表示隐藏；响应体 `userID:uint + petID:uint + petTypeID:uint + petRace:ubyte + petNick:UTFBytes(16) + petLevel:uint`。跟随状态以 `role_profiles.follow_pet_id` 为准，并广播给同地图玩家。
- `1559 CMD_STORAGE_PET_LIST`：仓库宠物列表。返回体为 `petTotalCount:uint + startIndex:uint + petCount:uint`，后接 `petCount` 条 `PetStorehouseInfo`。
- `1564 CMD_GET_HOUSE_PET_COUNT`：仓库宠物数量。
- `1565 CMD_PET_RESET_ATTR_POINT`：宠物配点重置，返回完整 `PetInfo`。
- `1586 CMD_PERSON_PET_RESET_ATTRIBUTE`：角色/宠物配点重置对话入口，`target_id = 0` 表示角色，非 0 表示宠物。
- `1587 CMD_SET_PET_ATTRIBUTE_FLAG`：设置宠物配点相关 flag。
- `1611 CMD_PET_LIST_CHANGE_FLAG`：宠物列表里的位置/状态同步，响应体同 `1551`。优先按 5 个 `petID:uint` 槽位解析：槽 0 主战 `STATUS_BATTLE = 3`，槽 1/2 待命 `STATUS_WAIT = 2`，槽 3/4 辅助 `STATUS_ASSIST = 4`，`0` 表示空位；也兼容 `petID:uint + status:uint`、`count:uint + petID/status...` 等批量状态对。只有请求体单独一个 `petID` 时，才按当前状态推断：主战改待命，非主战改主战。

`1554` 不能放入通用零数量返回集合，否则宠物背包能打开但没有宠物。

### `1559 CMD_STORAGE_PET_LIST`

用途：宠物仓库/精灵小屋列表。

请求体：

```text
startIndex:uint
count:uint
```

响应体：

```text
petTotalCount:uint
startIndex:uint
petCount:uint
PetStorehouseInfo * petCount
```

`PetStorehouseInfo` 字段顺序：

```text
petID:uint
petType:uint
petRace:ubyte
petName:UTFBytes(16)
petLevel:uint
petLocation:uint
```

`petLocation` 是客户端仓库位置编码，不是宠物状态：

- `10000`：未摆放到格子，显示在默认列表区。
- `10001..10016`：第 1 页/分类的 16 个格子。
- `10017..10032`：第 2 页/分类的 16 个格子。
- `10033..10048`：第 3 页/分类的 16 个格子。
- `10049..10064`：第 4 页/分类的 16 个格子。
- `10065..10080`：第 5 页/分类的 16 个格子。

服务端当前仍以 `pets.status == PET_STATUS_DEPOT` 作为宠物是否在仓库的事实来源；`1559` 只把仓库宠物打包为简表。若尚未持久化格子位置，应返回 `PET_STOREHOUSE_LIST_LOCATION = 10000`。不要把 `PET_STATUS_DEPOT = 0` 填进 `petLocation`，否则日志会出现 `storage pet list ... total=1 count=1`，但客户端不会把宠物归入任何显示数组，仓库界面看起来为空。

仓库模块拖动摆放会发送 `1560 STORAGE_PET_LOCATION`：

```text
petID:uint
petLocation:uint
0:uint
0:uint
```

如后续要支持格子位置持久化，应新增单一事实来源保存该 `petLocation`，并让 `1559` 返回保存值；不要复用 `status` 字段表达位置。

## 宠物努力值与配点

宠物努力值规则不同于人物属性点：

- 1 级初始可分配点为 `0`。
- 每升 1 级增加 `1` 点。
- `PET_MAX_LEVEL = 99` 时总计 `98` 点。
- 单一计算入口应使用 `total_pet_attr_points_for_level(level)`。
- 升级时只按新旧等级总额差值增加 `attr_point_remain`，不要直接修改五维属性。

宠物努力值池字段：

- `attr_point_remain`：剩余可分配点。
- `attr_point_applied`：已分配总点数。
- `attr_point_physique`
- `attr_point_strength`
- `attr_point_endurance`
- `attr_point_quick`
- `attr_point_intelligence`

五个 `attr_point_*` 分布字段的总和应等于 `attr_point_applied`。每分配 `1` 点努力值，应给对应五项基数增加 `5`。重置配点时必须按这些分布字段逐项扣回 `分布点数 * 5`，保留宠物自身波动后的基础基数，不能再按当前力量/智力或主属性猜测扣点。

旧数据库没有分布记录时，加载宠物时可用归一化逻辑从当前五维中保守推断一次，并写回数据库；之后所有手动加点、推荐加点、重置都应维护这份分布记录。

## 宠物配点协议

### `1603 CMD_AUTO_PET_ALLOCATE_ATTRPOINTS`

用途：宠物“推荐加点”。

请求体：

```text
petID:uint
```

响应体：

```text
完整 PetInfo
```

客户端会用返回的 `PetInfo` 替换本地宠物数据。

推荐规则：

- 读取客户端同源宠物配置 `PetXMLConfig` 的 `Style` 字段。
- `Style == 2` 表示魔法型，推荐点全部加 `intelligence`。
- `Style == 0/1` 表示物理型，推荐点全部加 `strength`。
- 若配置缺失，服务端可保守回退为 `intelligence > strength` 时视为魔法型，否则物理型。

配置来源：

```text
server/decompiled/ClientCoreDLL_binary/169_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls_com.mole2.core.config.xml.PetXMLConfig_baeatXmlCls.bin
```

客户端显示映射：

```text
PetInfoUtils.PET_STYLENAME_ARRAY = ["物理型", "物理型", "魔法型"]
PetXMLConfig.getPetStyleID(typeID) -> Type.@Style
```

### `1606 CMD_PET_ALLOCATE_ATTRPOINTS`

用途：宠物手动加点。

请求体：

```text
petID:uint
physique:ushort
strength:ushort
endurance:ushort
quick:ushort
intelligence:ushort
```

响应体：

```text
完整 PetInfo
```

服务端只允许消耗 `attr_point_remain` 内的点数；加点后必须更新：

- 对应五维属性。
- `attr_point_remain`。
- `attr_point_applied`。
- 五项加点分布字段。
- 派生属性，如 `hp/mp/attack/defense/speed/spirit` 等。

## 宠物配点重置

已接入的相关入口：

- `1115 CMD_BAG_RESET_ATTR_POINT`：当 `host_id != 0` 时重置宠物配点。
- `1565 CMD_PET_RESET_ATTR_POINT`
- `1586 CMD_PERSON_PET_RESET_ATTRIBUTE`
- `1587 CMD_SET_PET_ATTRIBUTE_FLAG`

重置宠物配点时：

1. 先归一化努力值池和分布字段。
2. 按五项分布字段从 `physique/strength/endurance/quick/intelligence` 中扣回 `分布点数 * 5`。
3. 清空五项分布字段。
4. 设置 `attr_point_applied = 0`。
5. 设置 `attr_point_remain = total_pet_attr_points_for_level(pet.level)`。
6. 刷新派生属性。
7. 保存 SQLite。

不要用“固定扣力量/智力”或“当前最大属性”作为常规重置逻辑；这些只能作为旧数据缺少分布记录时的一次性推断。

## 宠物配点 flag 兼容

客户端存在两种读法：

- `Utils.getBinnaryBit(flag, 8)`：按 bit index 读取，对应掩码 `1 << 8 = 256`。
- `PetFlagFilter(8)`：直接用 `8` 做按位过滤。

为了兼容两种客户端模块，服务端使用：

```text
PET_RESET_ATTRIBUTE_FLAG_DIRECT = 8
PET_RESET_ATTRIBUTE_FLAG_MASK = 256
PET_RESET_ATTRIBUTE_FLAG = 8 | 256 = 264
```

当宠物有可分配点或可重置配点时，应写入兼容 flag `264`。

`1587 SET_PET_ATTRIBUTE_FLAG` 收到 `flag_name == 8` 时，也要同时维护 `8` 和 `256` 两个标记位，避免后续列表过滤或详情面板状态不一致。

## 宠物技能协议

当前服务端已补过：

- `1601 CMD_SKILL_PET_ADD`
- `1602 CMD_SKILL_GETLIST`
- `1605 CMD_SKILL_PET_DEL`
- `1607 CMD_SKILL_UNLOCK_PET`

技能数据统一写入 `pet_skills`，通过 `pack_pet_info()` 随 `PetInfo` 返回给客户端显示。不要在多个 handler 中维护独立技能列表。

客户端使用 `SkillsManager.checkGiftSkill()` 区分天赋技能和后天技能：`SkillInfo.currentExp != 0` 会被视为天赋技能，`currentExp == 0` 会被视为后天技能。因此初始化宠物天赋技能、转生重置技能等级、修复旧数据时，写入 `pet_skills.experience` 必须为非零值；否则即使命中 `TalentSkill` ID，也会显示到后天技能区域。服务端数据库约定为：命中该宠物 `TalentSkill` 列表的天赋技能固定存 `pet_skills.level = 99`、`experience = 1`，只作为存储标记；普通技能按真实等级存 `level`，并存 `experience = 0`。返回给客户端和战斗使用的天赋技能实际等级由服务端按宠物当前等级实时计算，不把数据库里的 `99` 当作实际技能等级。当前手动初始化宠物按 `TalentSkill` 候选列表前两个作为初始天赋技能。

## 宠物转生协议

已确认 `4003` 是精灵转生。

服务端实现约定：

- 命令：`CMD_DO_PET_REINCARNATION = 4003`
- 请求体：`petID:uint`
- 响应体：完整 `PetInfo`
- `PetInfo.isReincarnationEnable` 是协议展示字段，由服务端按人物是否拥有 `100009 精灵转生`、宠物等级是否大于等于 `50 + reincarnation_degree * 5`、转生次数是否小于 `10` 实时计算；不要在 SQLite 中持久化 `reincarnation_enabled`。
- 经验树 `1036` 只更新等级、经验、剩余点数和血蓝，不会刷新完整 `PetInfo.isReincarnationEnable`；PetBag 转生按钮判断应按当前等级和人物技能本地重算，避免刚到 `50/55/...` 级时拿到旧的 false 标记。
- 转生后：
  - `level = 1`
  - `experience = 0`
  - `attr_point_remain = 0`
  - `attr_point_applied = 0`
  - 五项配点分布字段全部清零
  - `reincarnation_degree += 1`
  - `grow_value = int(转生前成长 * 1.03)`，服务端用整数比例 `103 / 100` 计算，避免浮点误差
  - `additional_growth += 本次转生后的成长 - 转生前成长`
  - 重算派生属性

服务端需要与客户端转生规则保持一致：

- 最大转生次数：`reincarnation_degree < 10`，服务端由 `PET_REINCARNATION_MAX_DEGREE = 10` 和 `handle_do_pet_reincarnation()` 检查。
- 第 N 次转生等级门槛：`50 + reincarnation_degree * 5`，服务端由 `required_pet_reincarnation_level()` 计算，达到该等级即允许转生，不要求再多升 1 级。
- 转生后宠物升级经验阈值：`int(getExpByLv(lv) * Math.pow(1.2, reincarnationTime))`，服务端由 `total_pet_level_exp()` 计算。

错误码在 `server/server.py` 常量与 handler 中维护。修改时注意不要清掉数据库里已有技能。

## 经验树协议

客户端命令名：

- `1036 EXP_TREE_STATUS`
- `2000 HOUSE_GET_INFO`
- `2001 HOUSE_EXP_CHANGE`

客户端关键解析类：

- `ExpTreeStatusProtocol.as`
- `HouseGetInfoProtocol.pcode`
- `HouseExpChangeProtocol.as`

`ExpTreeStatusProtocol` 返回字段顺序：

```text
petID:uint
level:uint
exp:uint
remainAdd:uint
hp:uint
hpMax:uint
mp:uint
mpMax:uint
```

经验树模块发送体：

```text
SocketConnection.send(CommandID.EXP_TREE_STATUS, petID, expInt)
```

即：

```text
petID:uint + exp:uint
```

`petID=0` 表示给角色分经验；非 0 表示给宠物分经验。

`HouseGetInfoProtocol` 返回字段顺序：

```text
userID:uint
flag:uint
type:uint
level:uint
exp:uint
name:UTFBytes(16)
photo:uint
blackBoard:uint
bookShelf:uint
honorBox:uint
petFun:uint
expBox:uint
effigy:uint
postBox:uint
itemBox:uint
petBox:uint
compose1:uint
compose2:uint
compose3:uint
compose4:uint
wall:uint
floor:uint
bed:uint
desk:uint
ladder:uint
petBox_cnt:uint
treeExp:uint
experience:uint
```

经验树余额来自 `house_states.tree_exp`。分配经验时，如果请求经验大于余额，应返回错误，不要悄悄按剩余值扣减，否则客户端本地扣减值会和服务端不一致。

宠物升级阈值应使用客户端 `LevelExp.getPetExpBy(lv, reincarnationTime)` 等价逻辑：

```text
getPetExpBy(lv, reincarnationTime) =
  int(getExpByLv(lv) * Math.pow(1.2, reincarnationTime))
```

宠物经验变化导致等级提升后，服务端应调用统一的运行时刷新逻辑，把五项基础总点数校准到 `成长 / 5 + (level - 1) * 0.045 * 成长` 对应的当前等级值，再重算右侧属性；`grow_value` 仍保持 1 级成长值。

## 修改流程

1. 先查 `CommandID.pcode` 确认命令名。
2. 再查协议解析类，确认客户端读取顺序。
3. 查发送位置，确认请求体字段。
4. 服务端优先复用：
   - `ServerDatabase`
   - `get_pets()`
   - `save_pet()`
   - `pack_pet_info()`
   - `refresh_pet_derived_stats()`
5. 数据库存储必须单一事实来源，不要新增并行缓存或临时字段。
6. 修改后至少运行：

```powershell
python -m py_compile server/server.py
```

## 验证建议

修改 `server/server.py` 后至少验证：

- `python -m py_compile server/server.py`
- 用临时 SQLite 冒烟，不要污染真实 `server/data.sqlite3`。
- 对宠物配点，至少检查：
  - `total_pet_attr_points_for_level(1) == 0`
  - `total_pet_attr_points_for_level(99) == 98`
  - `1603` 物理型宠物全加力量。
  - `1603` 魔法型宠物全加智力。
  - `1606` 手动混合加点后，五项分布字段正确。
  - 使用配点重置丸后，宠物五维恢复到加点前，剩余点恢复为当前等级总点数。
  - 客户端宠物列表/详情中可重置配点的宠物 flag 为 `264`。
- 对经验树，至少检查：
  - `2000` 返回 `treeExp`
  - `1036` 能扣减 `house_states.tree_exp`
  - 宠物经验、等级、血蓝和剩余点数返回符合 `ExpTreeStatusProtocol`
  - `2001` 返回最新 `userID + treeExp`

修改真实数据库前先确认目标用户 ID。不要删除用户手动写入的宠物、技能或经验树数据。
