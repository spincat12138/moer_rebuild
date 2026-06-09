# 摩尔勇士本地服务端项目

本项目是一个本地 Flash 游戏客户端配套的 Python TCP 服务端，服务端代码位于 `server/`，客户端运行文件位于 `client/`。服务端模拟登录服、游戏服、地图、任务、背包、装备、商城、战斗等协议，并使用 SQLite 保存角色、任务、物品和装备状态。

## 快速启动

```powershell
python server/server.py --host 0.0.0.0 --port 8989 --game-ip 127.0.0.1 --game-port 8989
```

常用参数：

- `--db server/data.sqlite3`：指定 SQLite 数据库文件。
- `--existing-role`：跳过创建角色流程，按已有角色进入游戏。
- `--log-level DEBUG`：输出更详细的协议日志。
- 环境变量 `MOER_DB` 可设置默认数据库路径，`LOG_LEVEL` 可设置默认日志级别。

## 目录说明

- `server/server.py`：服务端主入口和协议处理实现。
- `server/res/`：服务端运行所需的配置、地图和任务 XML 副本。
- `server/decompiled/ClientCoreDLL_binary/`：服务端运行所需的客户端内嵌 XML/BinaryData 副本。
- `server/data.sqlite3`：服务端默认 SQLite 数据库。
- `client/module/`：客户端模块 SWF，战斗模块位于 `client/module/com/mole2/module/battle/battle.swf` 和 `client/module/com/mole2/module/app/battle/battle.swf`。
- `client/res/`：客户端配置和资源。
- `client/dll/`：客户端核心 SWF。
- `decompiled/`：反编译输出，用于协议和客户端逻辑定位，不提交。
- `src/`：手工维护或备份的客户端源码。当前战斗等待逻辑源码备份在 `src/battle_module_as3/scripts/com/mole2/module/battle/manager/BattleManager.as` 和 `src/battle_module_as3/scripts/com/mole2/module/battle/model/AvatarModel.as`。
- `docs/`：项目文档和 agent 专项文档。
- `tools/`：FFDEC、Flex SDK 等本地逆向/编译工具，不提交。
- `backup/` 或模块目录下的 `backup/`：本地备份目录，不提交。

## 关键文档

- `AGENTS.md`：修改项目时必须遵守的规则、协议查找入口和验证要求。
- `docs/agent/battle-system.md`：战斗协议、站位、动作打包、回合等待和客户端 SWF 更新流程。
- `docs/agent/mall.md`：商城和商城入口相关规则。
- `docs/agent/pet-system.md`：宠物系统相关规则。
- `docs/agent/role-skill-system.md`：人物技能系统相关规则。

## 验证命令

修改 `server/server.py` 后至少运行：

```powershell
python -m py_compile server/server.py
```

修改客户端 AS3 或 SWF 后，至少确认：

- FFDEC `-importScript` 能成功导入目标 SWF。
- 重新导出的脚本中包含预期常量或逻辑。
- 覆盖 SWF 前已在同目录 `backup/` 备份原文件。
