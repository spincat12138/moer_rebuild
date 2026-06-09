# AGENTS.md

## 文档定位

这是本项目的 agent 主入口。它只记录修改项目时必须遵守的规则、定位线索和验证要求，不替代 README、协议文档或完整功能设计。

先阅读本文件；只有任务涉及对应功能时，再读取专项文档：

- 商城、`MallModule`、商城入口图标、`3202/3203` 协议或商城 SWF：`docs/agent/mall.md`
- 宠物系统、宠物技能、宠物转生、精灵经验树或 `1036/1551/1553/1554/1601/2000/4003` 协议：`docs/agent/pet-system.md`
- 人物技能系统、技能经验树、`1600/1602/1604/1609` 协议、`npcSkills.xml` 或 `SkillXMLConfig.getSkillPhaseLvList`：`docs/agent/role-skill-system.md`
- 战斗系统、地图怪物、战斗站位、目标选择、自动战斗、逃跑、防御、追击、多怪或 `1304/1305/1308/1310/1311/1318/1319/1350/1351` 协议：`docs/agent/battle-system.md`

新增复杂功能规则时，优先放在 `docs/agent/` 或模块目录下的专项 `AGENTS.md`，根文件只保留入口和跨任务约束。

## 项目概况

这是一个本地 Flash 游戏客户端配套的 Python TCP 服务端项目。

- 核心服务端：`server/server.py`
- 主要职责：模拟登录服、游戏服、地图、任务、背包、装备、商城等协议。
- 客户端运行资源：`client/` 下的 SWF、XML 和配置文本；反编译结果仍在根目录 `decompiled/`。
- 数据持久化：SQLite，默认数据库文件为 `server/data.sqlite3`。

## 核心入口

- 服务端协议处理：`server/server.py`
- 数据库访问：`ServerDatabase`
- 协议命令号：`decompiled\ClientCoreDLL_pcode\scripts\com\mole2\core\net\CommandID.pcode`
- 客户端核心反编译结果：`decompiled\ClientCoreDLL*`
- 客户端应用反编译结果：`decompiled\ClientAppDLL*`

## 资源分离规则

- 服务端 `server/` 和客户端 `client/` 文件必须保持分离。
- 服务端运行时如果需要客户端资源，必须将该资源复制一份到 `server/res/` 下，再由服务端引用。
- 如果后续修改了这类共享资源，必须同步修改客户端原资源和 `server/res/` 中的服务端副本，避免两边配置漂移。
- 服务端如果需要使用 SWF 反编译产物中的 BinaryData/`.bin` 文件，先确认内容格式；若内容是 XML，必须转成 `.xml` 后保存在 `server/res/` 下，再由服务端调用。
- 服务端运行时代码不得直接读取 `client/` 或 `decompiled/` 下的资源文件。

## 常用命令

### 服务端

- 启动服务端：
  `python server/server.py --host 0.0.0.0 --port 8989 --game-ip 127.0.0.1 --game-port 8989`
- 使用指定数据库：
  `python server/server.py --db server/data.sqlite3`
- 调试日志：
  `python server/server.py --log-level DEBUG`

### 检查与搜索

- 语法检查：
  `python -m py_compile server/server.py`
- 搜索协议号：
  `rg -n "1001|1106|1161" server/server.py decompiled`
- 查协议号与命令名：
  `decompiled\ClientCoreDLL_pcode\scripts\com\mole2\core\net\CommandID.pcode`

### SWF 反编译

- 反编译 SWF：
  `tools\ffdec\ffdec-cli.exe -onerror ignore -export script decompiled\ClientAppDLL_as3 client\dll\ClientAppDLL.swf`
- 生成 AS3 dump：
  `tools\ffdec\ffdec-cli.exe -dumpAS3 client\dll\ClientAppDLL.swf > decompiled\ClientAppDLL_dumpAS3.txt`

## 修改流程

1. 修改协议前，先定位客户端读取顺序、发送位置、监听回调和协议解析类。
2. 优先查反编译代码、配置文件和已有成功日志，避免凭感觉补字段。
3. 优先修改 `server/server.py` 中已有协议处理函数，不新增重复的打包或解析工具。
4. 修改后按影响范围运行验证命令。
5. 若测试失败，先确认字段偏移和客户端解析类，不要大范围重构服务端。

## 协议规则

- 协议包统一使用大端序：`struct.pack(">...")`。
- 包头长度保持：`HEADER_LEN = 18`。
- 背包、装备、任务等返回包字段必须参考客户端反编译代码或已有成功日志。
- 若客户端出现未处理命令，先记录 `cmd/user/len/body hex`，再查 `CommandID` 和协议类。
- 不要为同一协议建立多个事实来源；共享的字段含义、解析和打包逻辑应集中表达。

## Python 规则

- 类型标注保持兼容旧 Python：
  - 使用 `Optional[T]`、`Tuple[...]`
  - 不使用 `T | None`、`tuple[int, int]`
- 数据库访问集中放在 `ServerDatabase`。
- 内存缓存和 SQLite 状态必须保持一致。
- 不要删除用户手动写入 SQLite 的数据。
- 新建、初始化或补齐游戏数据时，直接在 SQLite 数据库中操作；不要在服务端启动流程、handler 或测试函数中生成测试数据。
- 不要用静默 fallback、宽泛 `try/except` 或假成功掩盖协议、数据库或资源错误。

## 资料查找优先级

1. `decompiled\ClientCoreDLL_pcode\scripts\com\mole2\core\net\CommandID.pcode`
2. `decompiled\ClientCoreDLL*`
3. `decompiled\ClientAppDLL*`
4. 配置文件、XML、资源索引
5. 已有成功日志

示例：`CommandID.pcode:42` 记录 `GET_MORE_USERINFO = 1006`。找到命令号后，再根据命令名搜索发送位置、监听回调和协议解析类。

## 备份与提交

- 修改过程中需要备份文件时，在该文件所在目录创建 `backup/` 子目录。
- 备份文件统一放入 `backup/`，不要把 `.bak`、时间戳备份或临时旧版文件散落在原目录。
- `backup/` 只作为本地备份目录，必须通过 `.gitignore` 排除，不要提交到 Git。
- 每次修改 SWF 后，必须将本次实际改动过的 AS 文件或嵌入 XML/BinaryData 文件保存到 `src/` 下，按来源 SWF 和原始导出相对路径组织，只保留改动文件，方便追溯。
- 当用户要求提交并推送 Git 时，先生成一份基于本对话全部内容的 commit 总结，提供给用户审查和修改；只有在用户确认或给出修改后的 commit 内容后，才使用该内容提交并推送。

## 验证要求

- 修改 `server/server.py` 后至少运行：
  `python -m py_compile server/server.py`
- 修改客户端 SWF 或 AS3 源码后，按对应专项文档执行编译、解压、备份和冒烟验证。
