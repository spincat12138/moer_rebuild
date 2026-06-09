# 人物技能系统修改规则

## 适用范围

处理以下任务时先读取本文档：

- 人物技能学习、删除、列表、技能经验分配。
- 技能经验树余额、`role_skill_states.skill_tree_exp`。
- `1600/1602/1604/1609` 协议。
- `npcSkills.xml` 可教授人物技能初始化。
- `SkillXMLConfig.getSkillPhaseLvList(skillID, careerID)`、职业/阶段限制技能可分配等级。

## 关键入口

- 服务端协议处理：`server/server.py`
- 数据库访问：`ServerDatabase`
- 可教授人物技能来源：`server/res/config/npcSkills.xml`
- 技能静态配置资料：`decompiled/ClientCoreDLL_binary/157_com.mole2.core.config.SkillXMLConfig_skillXmlCls2_com.mole2.core.config.SkillXMLConfig_skillXmlCls2.bin`
- 服务端技能静态配置副本：`server/decompiled/ClientCoreDLL_binary/157_com.mole2.core.config.SkillXMLConfig_skillXmlCls2_com.mole2.core.config.SkillXMLConfig_skillXmlCls2.bin`
- 技能配置反编译依据：`decompiled/ClientCoreDLL_pcode/scripts/com/mole2/core/config/SkillXMLConfig.pcode`
- 职业位掩码依据：`decompiled/ClientCoreDLL_pcode/scripts/com/mole2/core/type/ProfessionType.pcode`
- 位判断依据：`decompiled/ClientCoreDLL_pcode/scripts/com/mole2/core/utils/Utils.pcode`
- 技能经验树模块导出目录：`decompiled/BattleSkillExpModule_as3`

## 数据库事实来源

人物技能和技能经验树余额都必须来自 SQLite，不要在服务端启动流程、handler 或测试函数里生成测试数据。

当前相关表：

- `role_skills`
  - `user_id`
  - `skill_id`
  - `level`
  - `experience`
  - 主键：`(user_id, skill_id)`
- `role_skill_states`
  - `user_id`
  - `skill_tree_exp`：技能经验树可分配余额。
  - `updated_at`

首次补齐可教授人物技能时，直接从 `npcSkills.xml` 解析 39 个 `RoleStudyList` 技能并写入数据库；不要新增服务端测试函数来初始化。

## 协议

### `1600 CMD_SKILL_ADD`

用途：人物技能学习。

请求体：

```text
npcID:uint
skillID:uint
```

响应体使用 `SkillInfo + xiaomee:uint + cost:uint`。当前学习费用按 `0` 返回。

### `1602 CMD_SKILL_GETLIST`

用途：人物技能列表。

请求体首个字段为 `hostID:uint`。

响应体：

```text
totalExp:uint
skillCount:uint
SkillInfo * skillCount
```

这里的 `totalExp` 是技能经验树可分配余额，即 `role_skill_states.skill_tree_exp`，不是已分配到技能上的经验总和。

`SkillInfo` 字段顺序：

```text
skillID:uint
skillLevel:ubyte
skillExp:uint
```

### `1604 CMD_SKILL_DEL`

用途：人物技能删除。

请求体：

```text
skillID:uint
```

### `1609 CMD_SKILL_EXP_SHARE`

用途：技能经验树给人物技能分配经验。

请求体：

```text
skillID:uint
exp:uint
```

响应体由 `SkillExpShareProtocol` 读取：

```text
skillID:uint
skillLevel:uint
skillExp:uint
```

错误码：

- `200014`：技能经验树余额不足。
- `200254`：技能无效或不能分配经验。

分配经验时必须先校验技能存在、请求经验大于 0、余额足够；成功后扣减 `role_skill_states.skill_tree_exp`，并更新 `role_skills.experience` 和 `role_skills.level`。

## 技能经验与等级

客户端经验倍率来自 `BattleSkillsData.as` / `SkillsManager.as`：

```text
0, 1, 4, 11, 25, 46, 74, 102, 137, 179
```

单级阈值计算：

```text
requiredExp(skillID, level) = SkillXMLConfig.BaseExp * ratio[level - 1]
```

`BaseExp` 从 `SkillXMLConfig` 的技能 XML 节点 `BaseExp` 属性读取；缺失时服务端可保守使用 `DEFAULT_SKILL_BASE_EXP = 1800`。

## 职业与阶段等级上限

人物技能等级上限由客户端 `SkillXMLConfig.getSkillPhaseLvList(skillID, careerID)` 决定，不要只用固定 10 级。

反编译确认：

- `getSkillPhaseLvList` 先从 `_skillXMLMap` 找技能 XML。
- 再调用私有 `getMatchJob(x, careerID)`。
- `getMatchJob` 遍历技能下的 `Job` 节点，读取 `Job.@ID`。
- 职业匹配调用 `ProfessionType.checkCareerIDisMatch(Job.ID, careerID)`。
- 非负 `Job.ID` 会调用 `Utils.getBinnaryBit(number, careerID)`，即 `Job.ID` 是职业位掩码，不是直接等于职业 ID。
- 找到匹配 `Job` 后读取 `PhaseLevel`，按空格 split 并转成 int 数组；找不到时返回空数组。

服务端计算当前最高等级时使用：

```text
phaseLevels = SkillXMLConfig.getSkillPhaseLvList(skillID, profile.profession)
maxLevel = phaseLevels[profile.profession_pharse]
```

如果阶段数组缺失或阶段下标越界，当前服务端保持保守兼容为 `MAX_ROLE_SKILL_LEVEL = 10`。

职业常量：

```text
0 无
1 剑士
2 弓箭手
3 魔法师
4 传教士
5 忍者
6 狂战士
7 黑魔导师
8 圣言使
9 巫术士
```

示例：技能 `102 追击` 的 XML 包含：

```text
Job ID=2 PhaseLevel=4 6 7 8 9 10
Job ID=4 PhaseLevel=2 2 2 2 2 2
```

由于职业匹配按位掩码：

- `careerID=1` 命中 `Job ID=2`，上限为 `4/6/7/8/9/10`。
- `careerID=2` 命中 `Job ID=4`，上限为 `2/2/2/2/2/2`。

## 当前可教授技能的职业上限摘要

以下只覆盖 `npcSkills.xml` 当前可教授的 39 个人物技能。`阶段上限` 的 6 个数字对应 `profession_pharse = 0..5`。

| 职业 | 阶段上限 | 技能 |
|---|---|---|
| 剑士 | `4/6/7/8/9/10` | `101 先制`, `102 追击`, `103 崩牙`, `104 穿刺`, `105 集中攻击`, `106 狂击`, `108 毁伤`, `112 魅影`, `501 破魂`, `703 幻盾`, `704 回击`, `1001 冥思`, `100005 装备制造` |
| 剑士 | `1/2/2/3/3/3` | `1008 救赎`, `2001 陨石术`, `2002 霜冻术`, `2003 流火术`, `2004 旋风术`, `2005 巨石咒`, `2006 寒冰咒`, `2007 烈火咒`, `2008 狂风咒` |
| 剑士 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育` |
| 弓箭手 | `4/6/7/8/9/10` | `109 多重箭`, `110 双星箭`, `111 凝神箭`, `112 魅影`, `1001 冥思`, `100005 装备制造` |
| 弓箭手 | `2/3/4/5/6/6` | `106 狂击`, `108 毁伤` |
| 弓箭手 | `2/2/2/2/2/2` | `102 追击` |
| 弓箭手 | `1/2/2/3/3/3` | `1008 救赎`, `2001 陨石术`, `2002 霜冻术`, `2003 流火术`, `2004 旋风术`, `2005 巨石咒`, `2006 寒冰咒`, `2007 烈火咒`, `2008 狂风咒` |
| 弓箭手 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育` |
| 魔法师 | `4/6/7/8/9/10` | `1801 生命汲取`, `2001 陨石术`, `2002 霜冻术`, `2003 流火术`, `2004 旋风术`, `2005 巨石咒`, `2006 寒冰咒`, `2007 烈火咒`, `2008 狂风咒`, `100005 装备制造` |
| 魔法师 | `1/2/6/6/6/6` | `1008 救赎` |
| 魔法师 | `2/2/2/2/2/2` | `102 追击` |
| 魔法师 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育` |
| 传教士 | `4/6/7/8/9/10` | `1002 治愈之阵`, `1003 治愈领域`, `1004 治愈结界`, `1008 救赎`, `100005 装备制造` |
| 传教士 | `2/3/4/5/6/6` | `1005 冰清之阵`, `1006 冰清领域`, `3001 再生之阵`, `3002 再生领域` |
| 传教士 | `3/4/5/5/6/6` | `2001 陨石术`, `2002 霜冻术`, `2003 流火术`, `2004 旋风术`, `2005 巨石咒`, `2006 寒冰咒`, `2007 烈火咒`, `2008 狂风咒` |
| 传教士 | `2/2/2/2/2/2` | `102 追击` |
| 传教士 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育` |
| 忍者 | `4/6/7/8/9/10` | `112 魅影`, `113 三叶矢`, `114 飞叶剑`, `115 木叶遁`, `116 瞬杀`, `501 破魂`, `1001 冥思`, `100005 装备制造` |
| 忍者 | `2/3/4/5/6/6` | `103 崩牙`, `106 狂击`, `108 毁伤` |
| 忍者 | `1/2/2/3/3/3` | `1008 救赎`, `2001 陨石术`, `2002 霜冻术`, `2003 流火术`, `2004 旋风术`, `2005 巨石咒`, `2006 寒冰咒`, `2007 烈火咒`, `2008 狂风咒` |
| 忍者 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育` |
| 狂战士 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育`, `100005 装备制造` |
| 狂战士 | `1/2/2/3/3/3` | `1008 救赎` |
| 黑魔导师 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育`, `100005 装备制造` |
| 黑魔导师 | `1/2/2/3/3/3` | `1008 救赎` |
| 圣言使 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育`, `100005 装备制造` |
| 圣言使 | `1/2/2/3/3/3` | `1008 救赎` |
| 巫术士 | `4/6/8/9/10/10` | `100001 精灵契约`, `100002 精灵培育`, `100005 装备制造` |
| 巫术士 | `1/2/2/3/3/3` | `1008 救赎` |

## 验证建议

修改 `server/server.py` 后至少运行：

```powershell
python -m py_compile server/server.py
```

涉及技能等级上限时，至少用只读脚本检查：

```powershell
python -c "import runpy; ns = runpy.run_path('server/server.py'); print(ns['skill_phase_levels'](102, 1)); print(ns['skill_phase_levels'](102, 2)); print(ns['role_skill_base_exp'](102))"
```

期望结果：

```text
(4, 6, 7, 8, 9, 10)
(2, 2, 2, 2, 2, 2)
1800
```

涉及真实数据库补数据前，先确认目标用户 ID，并确保没有活动服务端锁住 `server/data.sqlite3`。不要删除用户手动写入的人物技能、宠物技能或经验树数据。
