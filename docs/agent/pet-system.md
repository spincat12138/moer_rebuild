# 宠物系统与经验树修改规则

## 适用范围

处理以下任务时读取本文档：

- 宠物背包、宠物详情、宠物状态、宠物仓库
- 宠物技能新增、删除、解锁、显示异常
- 宠物转生、成长值、等级重置
- 精灵经验树、房屋经验树信息、给角色或宠物分经验
- `1551/1552/1553/1554/1558/1559/1564`
- `1601/1602/1605/1607/1611`
- `1036/2000/2001/4003`

本文档记录本轮宠物系统补全后的事实来源、协议入口、数据库约束和验证方式。修改前仍应以客户端反编译读取顺序为准，不要凭字段名猜包体。

## 关键入口

- 服务端协议处理：`server.py`
- 数据库访问：`ServerDatabase`
- 协议命令号：`decompiled\ClientCoreDLL_pcode\scripts\com\mole2\core\net\CommandID.pcode`
- 宠物信息结构：`decompiled\ClientCoreDLL\scripts\com\mole2\core\info\PetInfo.as`
- 宠物管理器：`decompiled\ClientCoreDLL\scripts\com\mole2\core\manager\PetsManager.as`
- 房屋管理器：`decompiled\verify_core_mallconfig_current\scripts\com\mole2\core\manager\HouseManager.as`
- 经验树模块源码导出目录：
  - `decompiled\ExpTreeModule_as3`
  - `decompiled\MatureExperienceModule_as3`
  - `decompiled\MatureExperiencePanelModule_as3`
- 等级经验 XML：`decompiled\ClientCoreDLL_binary\172_com.mole2.core.config.xml.LevelExp_expXmlCls_com.mole2.core.config.xml.LevelExp_expXmlCls.bin`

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

- 每个精灵应有两个天赋技能。

后续改技能时优先查资源、配置和反编译模块，不要只按面板显示补硬编码。

## 宠物协议

当前服务端已补过的宠物协议：

- `1551 CMD_PET_CHANGE_FLAG`：修改宠物状态。客户端会读两个 `uint`，返回当前宠物 ID 和被切成待命的旧主战宠物 ID。
- `1552 CMD_PET_CHANGE_NICK`：修改昵称，读取 `petID:uint + 16字节昵称`。
- `1553 CMD_PET_GETINFO`：单只宠物详情，返回完整 `PetInfo`。
- `1554 CMD_PET_GETLIST`：宠物列表，先 `count:uint`，后接多条完整 `PetInfo`。
- `1558 CMD_PET_FOLLOW`：设置精灵是否跟随。请求体 `petID:uint`，`0` 表示隐藏；响应体 `userID:uint + petID:uint + petTypeID:uint + petRace:ubyte + petNick:UTFBytes(16) + petLevel:uint`。跟随状态以 `role_profiles.follow_pet_id` 为准，并广播给同地图玩家。
- `1559 CMD_STORAGE_PET_LIST`：仓库宠物列表。
- `1564 CMD_GET_HOUSE_PET_COUNT`：仓库宠物数量。
- `1611 CMD_PET_LIST_CHANGE_FLAG`：宠物列表里的位置/状态同步，响应体同 `1551`。优先按 5 个 `petID:uint` 槽位解析：槽 0 主战 `STATUS_BATTLE = 3`，槽 1/2 待命 `STATUS_WAIT = 2`，槽 3/4 辅助 `STATUS_ASSIST = 4`，`0` 表示空位；也兼容 `petID:uint + status:uint`、`count:uint + petID/status...` 等批量状态对。只有请求体单独一个 `petID` 时，才按当前状态推断：主战改待命，非主战改主战。

`1554` 不能放入通用零数量返回集合，否则宠物背包能打开但没有宠物。

## 宠物技能协议

当前服务端已补过：

- `1601 CMD_SKILL_PET_ADD`
- `1602 CMD_SKILL_GETLIST`
- `1605 CMD_SKILL_PET_DEL`
- `1607 CMD_SKILL_UNLOCK_PET`

技能数据统一写入 `pet_skills`，通过 `pack_pet_info()` 随 `PetInfo` 返回给客户端显示。不要在多个 handler 中维护独立技能列表。

## 宠物转生协议

已确认 `4003` 是精灵转生。

服务端实现约定：

- 命令：`CMD_DO_PET_REINCARNATION = 4003`
- 请求体：`petID:uint`
- 响应体：完整 `PetInfo`
- 转生后：
  - `level = 1`
  - `experience = 0`
  - `reincarnation_degree += 1`
  - `additional_growth += 25`
  - `grow_value += 25`
  - 重算派生属性

等级限制、最大转生次数和错误码在 `server.py` 常量与 handler 中维护。修改时注意不要清掉数据库里已有技能。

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
python -m py_compile server.py
```

## 验证建议

修改 `server.py` 后至少验证：

- `python -m py_compile server.py`
- 用临时 SQLite 冒烟，不要污染真实 `data.sqlite3`。
- 对经验树，至少检查：
  - `2000` 返回 `treeExp`
  - `1036` 能扣减 `house_states.tree_exp`
  - 宠物经验、等级、血蓝和剩余点数返回符合 `ExpTreeStatusProtocol`
  - `2001` 返回最新 `userID + treeExp`

修改真实数据库前先确认目标用户 ID。不要删除用户手动写入的宠物、技能或经验树数据。
