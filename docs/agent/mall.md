# 商城与 MallModule 专项文档

## 适用范围

处理以下任务时读取本文档：

- 商城协议、商品信息、购买逻辑
- `MallModule.as` 或 `MallModule.swf`
- 商城资源、皮肤、图标加载
- 商城入口图标位置
- `GET_MALL_ITEMINFO = 3202`
- `BUY_MALL_ITEM = 3203`

## MallModule 正向重写

### 基本原则

- 当前 `MallModule.swf` 不再优先逆向修补，主要从以下源码正向编译：
  `src/as3-mall-skin/com/mole2/module/app/MallModule.as`
- 编译使用 Flex SDK：
  `tools/flex_sdk_4.6/bin/mxmlc.exe`
- 编译必须引用真实 SWC：
  - `build/swc-from-swf/TaomeeLibraryDLL.swc`
  - `build/swc-from-swf/ClientCoreDLL.swc`
- 编译后必须用 FFDEC `-decompress` 转成 `FWS` 再覆盖客户端模块，否则 Flash 客户端兼容性可能出问题。
- 覆盖 `module/com/mole2/module/app/MallModule.swf` 前，必须在同目录 `backup/` 子目录中保留时间戳备份。

### 资源和皮肤

- 原版商城皮肤来源：
  `build/skin/MallModule.original-skin.swf`
- 当前嵌入或复用的关键符号：
  - `mallPanel`
  - `mallIconPanel`
  - `mallTabPanel`
  - `$mallRoleShowPanel`
- `$mallRoleShowPanel` 编译后是 `SpriteAsset`，不能强转为 `MovieClip`，应按 `Sprite` 或动态对象使用。
- 页码优先使用原版：
  `com.mole2.core.utils.Utils.showDigitalMc(...)`

### 验证要求

修改 `MallModule.as` 后至少完成：

1. mxmlc 编译
2. FFDEC `-decompress`
3. 确认输出 SWF 文件头是 `FWS`
4. 覆盖前把旧版 SWF 备份到同目录 `backup/`

## 商品图标加载

商城商品的 `MerchandiseID` 有两种情况：

- 正式商品 ID，例如 `410109`
- 直接是装备或物品 ID，例如 `140103`

图标加载不能只拼 `res/items/cloth/icon/{id}.swf`，应优先尝试：

1. `ResourceUrl.getItemUrl(itemId)`
2. `ResourceUrl.getCommodityShowUrl(commodityId)`
3. `res/items/commodity/{ResourceId}.swf`
4. `res/items/cloth/icon/{id}.swf`
5. `res/items/collection/icon/{id}.swf`

示例：`苍纹手甲 140103` 的真实图标资源来自装备配置 `ResID=130110`，路径是 `res/items/cloth/icon/130110.swf`。

## 购买确认框

- 普通商品和装备可使用原版：
  `SecretConfirmPanel.show(MallItemInfo, callback, parent, true)`
- 不建议使用：
  `SecretConfirmPanel.showByCommodityId(...)`
- 原因：它会额外发 `3202 GET_MALL_ITEMINFO`，且原版回调不校验商品 ID，容易被页面上的其它 `3202` 回包抢走。
- “其它”栏中的礼包、套装是组商品，单纯走原版组商品逻辑可能无反应。
- 当前做法：使用原版 `RES_mallConfirmPanel` 皮肤自建单商品风格确认框，再手动发送 `3203 BUY_MALL_ITEM`。

`3203` 原版购买包格式：

1. 32 字节支付密码或 MD5 占位
2. `uint commodityId`
3. `ushort count`

## 服务端 Mall 协议

### 命令号

- `GET_MALL_ITEMINFO = 3202`
- `BUY_MALL_ITEM = 3203`

### `handle_buy_mall_item`

`server.py` 中的 `handle_buy_mall_item` 必须兼容两种请求格式：

- 原版格式：32 字节占位 + `uint` 商品 ID + `ushort` 数量
- 旧测试格式：`uint` 商品 ID + `uint` 数量

礼包、套装购买时，服务端应保持以下语义：

- 背包实际添加：`单份物品数量 * 购买数量`
- 回包 `itemsArr.item.count`：只返回单份物品数量
- 回包 `count`：返回购买数量

原版客户端显示获得数量时会做 `buyMallItemProtocol.count * item.count`，所以服务端不能提前把 `item.count` 乘上购买数量，否则会二次放大。

## 商城相关 SWF 注意事项

### MallModule.swf 关闭问题

- 商城关闭、购买确认、取消确认等问题主要涉及：
  `module/com/mole2/module/app/MallModule.swf`

### 商城入口图标位置

- 商城入口图标不在 `MallModule.swf`，而在 `dll/ClientAppDLL.swf` 的主工具栏逻辑中。
- 相关反编译位置：
  `decompiled/ClientAppDLL*/scripts/com/mole2/app/toolBar/MainToolBar.as`
- 商城入口点击逻辑应调用：
  `UIApplyManager.showPanel("MallModule")`
- 已修复过商城入口位置，将商城按钮移动到右下角时间按钮上方，避免落在左下角不可点击区域。
- 修改商城入口位置时，只改 `ClientAppDLL.swf` 中工具栏按钮坐标和点击入口，不要改 `MallModule.swf`。
- 修改后需要验证：
  - 商城图标显示在右下角时间按钮上方。
  - 图标可点击。
  - 点击后至少会触发商城打开流程并发送 `3200 GET_MALL_MONEY`。
