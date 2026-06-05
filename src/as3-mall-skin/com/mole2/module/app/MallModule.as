package com.mole2.module.app
{
   import com.mole2.core.info.MallItemInfo;
   import com.mole2.core.ui.IBusyable;
   import com.mole2.core.ui.ResourceUrl;
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.Loader;
   import flash.display.LoaderInfo;
   import flash.display.MovieClip;
   import flash.display.Shape;
   import flash.display.SimpleButton;
   import flash.display.Sprite;
   import flash.events.Event;
   import flash.events.IOErrorEvent;
   import flash.events.MouseEvent;
   import flash.events.SecurityErrorEvent;
   import flash.geom.Rectangle;
   import flash.net.URLLoader;
   import flash.net.URLRequest;
   import flash.system.ApplicationDomain;
   import flash.system.LoaderContext;
   import flash.text.TextField;
   import flash.text.TextFieldAutoSize;
   import flash.text.TextFormat;
   import flash.utils.ByteArray;
   import flash.utils.Dictionary;
   import flash.utils.getDefinitionByName;
   import flash.utils.getQualifiedClassName;
   import org.taomee.module.IDisplayModule;

   public class MallModule extends Sprite implements IDisplayModule, IBusyable
   {
      private static const CMD_GET_MALL_MONEY:uint = 3200;
      private static const CMD_GET_MALL_ITEMINFO:uint = 3202;
      private static const CMD_BUY_MALL_ITEM:uint = 3203;
      private static const PAGE_SIZE:int = 6;

      [Embed(source="../../../../../../build/skin/MallModule.original-skin.swf", symbol="mallPanel")]
      private var MallPanelSkin:Class;

      [Embed(source="../../../../../../build/skin/MallModule.original-skin.swf", symbol="mallIconPanel")]
      private var MallIconPanelSkin:Class;

      [Embed(source="../../../../../../build/skin/MallModule.original-skin.swf", symbol="mallTabPanel")]
      private var MallTabPanelSkin:Class;

      [Embed(source="../../../../../../build/skin/MallModule.original-skin.swf", symbol="$mallRoleShowPanel")]
      private var MallRoleShowPanelSkin:Class;

      [Embed(source="../../../../../../res/items/collection/icon/270057.swf", mimeType="application/octet-stream")]
      private var Icon410148:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/89007.swf", mimeType="application/octet-stream")]
      private var Icon410150:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/89006.swf", mimeType="application/octet-stream")]
      private var Icon410136:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/89005.swf", mimeType="application/octet-stream")]
      private var Icon410087:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/89003.swf", mimeType="application/octet-stream")]
      private var Icon410107:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/89002.swf", mimeType="application/octet-stream")]
      private var Icon410106:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/147017.swf", mimeType="application/octet-stream")]
      private var Icon410101:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/147018.swf", mimeType="application/octet-stream")]
      private var Icon410102:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/147019.swf", mimeType="application/octet-stream")]
      private var Icon410103:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/147020.swf", mimeType="application/octet-stream")]
      private var Icon410104:Class;

      [Embed(source="../../../../../../res/items/cloth/icon/147021.swf", mimeType="application/octet-stream")]
      private var Icon410105:Class;

      [Embed(source="../../../../../../res/items/commodity/360039.swf", mimeType="application/octet-stream")]
      private var Icon410109:Class;

      [Embed(source="../../../../../../res/config/commodity.xml", mimeType="application/octet-stream")]
      private var CommodityXmlBytes:Class;

      private var _isBusing:Boolean = false;
      private var _types:Array = [];
      private var _currentKind:uint = 0;
      private var _currentSubType:uint = 0;
      private var _page:int = 0;
      private var _panel:Sprite;
      private var _skin:Sprite;
      private var _iconSkin:Sprite;
      private var _tabSkin:Sprite;
      private var _roleSkin:Sprite;
      private var _showSkeleton:Object;
      private var _itemsLayer:Sprite;
      private var _status:TextField;
      private var _infoByCommodity:Dictionary = new Dictionary();
      private var _pendingByCommodity:Dictionary = new Dictionary();
      private var _kindByButton:Dictionary = new Dictionary();
      private var _subTypeByButton:Dictionary = new Dictionary();
      private var _subTabGroupByButton:Dictionary = new Dictionary();
      private var _subTabFullHitArea:Sprite;
      private var _commodityByCard:Dictionary = new Dictionary();
      private var _commodityByBuyButton:Dictionary = new Dictionary();
      private var _commodityByTryOnTarget:Dictionary = new Dictionary();
      private var _iconByCommodity:Dictionary = new Dictionary();
      private var _iconContainerByCommodity:Dictionary = new Dictionary();
      private var _commodityByIconContainer:Dictionary = new Dictionary();
      private var _iconLoadingByCommodity:Dictionary = new Dictionary();
      private var _commodityByIconLoaderInfo:Dictionary = new Dictionary();
      private var _iconUrlCandidatesByCommodity:Dictionary = new Dictionary();
      private var _commodityItemIdById:Dictionary = new Dictionary();
      private var _commodityResourceIdById:Dictionary = new Dictionary();
      private var _slotContents:Array = [];
      private var _tryOnClothIds:Array = [];
      private var _tryOnCommodityIds:Array = [];
      private var _tryOnInfos:Array = [];
      private var _tryOnItemBySlot:Dictionary = new Dictionary();
      private var _tryOnCommodityBySlot:Dictionary = new Dictionary();
      private var _tryOnIconByLoaderInfo:Dictionary = new Dictionary();
      private var _tryOnSlotByLoaderInfo:Dictionary = new Dictionary();
      private var _tryOnCandidatesByLoaderInfo:Dictionary = new Dictionary();
      private var _mallMoney:Number = 0;
      private var _tryOnPriceTotal:Number = 0;
      private var _confirmIconCommodityId:uint = 0;
      private var _confirmIconFrameCount:int = 0;
      private var _confirmIconIsBulk:Boolean = false;
      private var _customConfirmPanel:Sprite;
      private var _customConfirmCommodityId:uint = 0;
      private var _customConfirmCount:uint = 1;
      private var _confirmIconCommodityByLoaderInfo:Dictionary = new Dictionary();
      private var _confirmIconContainerByLoaderInfo:Dictionary = new Dictionary();
      private var _confirmIconCandidatesByLoaderInfo:Dictionary = new Dictionary();

      public function MallModule()
      {
         super();
      }

      public function setup() : void
      {
         setupCommodityIconMap();
         if(_types.length == 0)
         {
            parseMallXml(defaultMallXml());
            loadExternalMallXml();
         }
      }

      public function init(data:Object = null) : void
      {
         setup();
      }

      public function show() : void
      {
         _isBusing = true;
         setup();
         _page = 0;
         buildView();
         addToClientUiLayer();
         registerSocketListeners();
         requestMoney();
         drawPage();
      }

      public function hide() : void
      {
         visible = false;
      }

      public function destroy() : void
      {
         unregisterSocketListeners();
         cancelIconLoads();
         cancelConfirmIconPatch();
         cancelConfirmIconLoads();
         removeCustomCommodityConfirm();
         destroyRoleShowPanel();
         cancelTryOnIconLoads();
         _isBusing = false;
         if(parent)
         {
            parent.removeChild(this);
         }
         removeChildrenSafe(this);
         _panel = null;
         _skin = null;
         _iconSkin = null;
         _tabSkin = null;
         _roleSkin = null;
         _showSkeleton = null;
         _itemsLayer = null;
         closeOriginalBuyPanel();
      }

      public function get sprite() : Sprite
      {
         return this;
      }

      public function get parentContainer() : DisplayObjectContainer
      {
         return null;
      }

      public function get isBusing() : Boolean
      {
         return _isBusing;
      }

      private function buildView() : void
      {
         removeChildrenSafe(this);

         _panel = new Sprite();
         _panel.x = 0;
         _panel.y = 0;
         addChild(_panel);

         _skin = new MallPanelSkin() as Sprite;
         if(_skin)
         {
            _panel.addChild(_skin);
            stopMovieTree(_skin);
            showOriginalPageNumber(1);
            bindSkinButton("close_btn",onClose);
            bindSkinButton("btn_up",onPrevPage);
            bindSkinButton("btn_down",onNextPage);
            createRoleShowPanel();
         }

         _iconSkin = new MallIconPanelSkin() as Sprite;
         if(_iconSkin)
         {
            _iconSkin.x = 357;
            _iconSkin.y = 176;
            _panel.addChild(_iconSkin);
            stopMovieTree(_iconSkin);
            hideIconSkinChild("mc_closeTips");
         }

         _tabSkin = new MallTabPanelSkin() as Sprite;
         if(_tabSkin)
         {
            _tabSkin.x = 331;
            _tabSkin.y = 138;
            _panel.addChild(_tabSkin);
            stopMovieTree(_tabSkin);
            createSubTabFullHitArea();
         }

         _itemsLayer = new Sprite();
         _itemsLayer.x = 357;
         _itemsLayer.y = 176;
         _panel.addChild(_itemsLayer);

         _status = label("",13,0x6E4B2A,false);
         _status.x = -1000;
         _status.y = -1000;
         _panel.addChild(_status);

         bindKindButtons();
         bindSubTabButtons();
      }

      private function rebuildIconSkin() : void
      {
         if(_iconSkin && _iconSkin.parent)
         {
            _iconSkin.parent.removeChild(_iconSkin);
         }

         _iconSkin = new MallIconPanelSkin() as Sprite;
         if(!_iconSkin)
         {
            return;
         }

         _iconSkin.x = 357;
         _iconSkin.y = 176;
         stopMovieTree(_iconSkin);
         hideIconSkinChild("mc_closeTips");

         if(_itemsLayer && _itemsLayer.parent == _panel)
         {
            _panel.addChildAt(_iconSkin,_panel.getChildIndex(_itemsLayer));
         }
         else
         {
            _panel.addChild(_iconSkin);
         }
      }

      private function bindSkinButton(name:String, handler:Function) : void
      {
         if(!_skin || !_skin[name])
         {
            return;
         }
         var simple:SimpleButton = _skin[name] as SimpleButton;
         if(simple)
         {
            simple.addEventListener(MouseEvent.CLICK,handler);
            return;
         }
         var mc:MovieClip = _skin[name] as MovieClip;
         if(mc)
         {
            mc.buttonMode = true;
            mc.addEventListener(MouseEvent.CLICK,handler);
         }
      }

      private function hideSkinChild(name:String) : void
      {
         try
         {
            if(_skin && _skin[name])
            {
               _skin[name].visible = false;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function hideIconSkinChild(name:String) : void
      {
         try
         {
            if(_iconSkin && _iconSkin[name])
            {
               _iconSkin[name].visible = false;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function bindKindButtons() : void
      {
         _kindByButton = new Dictionary();
         if(!_skin)
         {
            return;
         }

         for(var i:int = 0; i < 5; i++)
         {
            var btn:MovieClip = _skin["btn_" + i] as MovieClip;
            if(!btn)
            {
               continue;
            }
            btn.buttonMode = i < _types.length;
            btn.alpha = i < _types.length ? 1 : 0.45;
            btn.removeEventListener(MouseEvent.CLICK,onKindClick);
            if(i < _types.length)
            {
               _kindByButton[btn] = uint(_types[i].kind);
               btn.addEventListener(MouseEvent.CLICK,onKindClick);
            }
         }
         updateKindButtonFrames();
      }

      private function bindSubTabButtons() : void
      {
         _subTypeByButton = new Dictionary();
         _subTabGroupByButton = new Dictionary();
         if(!_tabSkin)
         {
            return;
         }

         bindSubTabGroup("tab_2",[0,1,2,3,4,5,6]);
         bindSubTabGroup("tab_3",[0,11,12,13]);
         updateSubTabPanel();
      }

      private function createSubTabFullHitArea() : void
      {
         if(!_tabSkin)
         {
            return;
         }
         _subTabFullHitArea = new Sprite();
         _subTabFullHitArea.graphics.beginFill(0xFFFFFF,0.01);
         _subTabFullHitArea.graphics.drawRect(0,-20,560,90);
         _subTabFullHitArea.graphics.endFill();
         _subTabFullHitArea.buttonMode = true;
         _subTabFullHitArea.mouseChildren = false;
         _subTabFullHitArea.addEventListener(MouseEvent.CLICK,onSubTabFullHitClick);
         _tabSkin.addChild(_subTabFullHitArea);
      }

      private function onSubTabFullHitClick(event:MouseEvent) : void
      {
         if(!(_currentKind == 2 || _currentKind == 3))
         {
            return;
         }

         var count:int = _currentKind == 2 ? 7 : 4;
         var subTypes:Array = _currentKind == 2 ? [0,1,2,3,4,5,6] : [0,11,12,13];
         var index:int = getSubTabIndexByMouseX(_currentKind == 2 ? "tab_2" : "tab_3",count);
         _currentSubType = uint(subTypes[index]);
         _page = 0;
         drawPage();
      }

      private function getSubTabIndexByMouseX(tabName:String, count:int) : int
      {
         var tab:MovieClip = null;
         try
         {
            tab = _tabSkin[tabName] as MovieClip;
         }
         catch(error:Error)
         {
         }
         if(!tab)
         {
            return int(Math.max(0,Math.min(count - 1,_subTabFullHitArea.mouseX / (560 / count))));
         }

         var mouseXInTabSkin:Number = _tabSkin.mouseX;
         var bestIndex:int = 0;
         var bestDistance:Number = Number.MAX_VALUE;
         for(var i:int = 0; i < count; i++)
         {
            var btn:MovieClip = null;
            try
            {
               btn = tab["type_" + i] as MovieClip;
            }
            catch(error2:Error)
            {
            }
            if(!btn)
            {
               continue;
            }

            var bounds:Rectangle = btn.getBounds(_tabSkin);
            if(mouseXInTabSkin >= bounds.x && mouseXInTabSkin <= bounds.right)
            {
               return i;
            }
            var center:Number = bounds.x + bounds.width / 2;
            var distance:Number = Math.abs(mouseXInTabSkin - center);
            if(distance < bestDistance)
            {
               bestDistance = distance;
               bestIndex = i;
            }
         }
         return bestIndex;
      }

      private function bindSubTabGroup(tabName:String, subTypes:Array) : void
      {
         var tab:MovieClip = null;
         try
         {
            tab = _tabSkin[tabName] as MovieClip;
         }
         catch(error:Error)
         {
         }
         if(!tab)
         {
            return;
         }

         for(var i:int = 0; i < subTypes.length; i++)
         {
            var btn:MovieClip = null;
            try
            {
               btn = tab["type_" + i] as MovieClip;
            }
            catch(error2:Error)
            {
            }
            if(btn)
            {
               btn.buttonMode = true;
               _subTypeByButton[btn] = uint(subTypes[i]);
               _subTabGroupByButton[btn] = tabName;
               btn.removeEventListener(MouseEvent.CLICK,onSubTabClick);
               btn.addEventListener(MouseEvent.CLICK,onSubTabClick);
               addSubTabHitArea(tabName,i,uint(subTypes[i]));
            }
         }
      }

      private function addSubTabHitArea(tabName:String, index:int, subType:uint) : void
      {
         var mask:DisplayObject = null;
         try
         {
            mask = _tabSkin["mask_" + index] as DisplayObject;
         }
         catch(error:Error)
         {
         }
         if(!mask)
         {
            return;
         }

         var bounds:Rectangle = mask.getBounds(_tabSkin);
         var hit:Sprite = new Sprite();
         hit.graphics.beginFill(0xFFFFFF,0.01);
         hit.graphics.drawRect(0,0,bounds.width,bounds.height);
         hit.graphics.endFill();
         hit.x = bounds.x;
         hit.y = bounds.y;
         hit.buttonMode = true;
         hit.mouseChildren = false;
         _subTypeByButton[hit] = subType;
         _subTabGroupByButton[hit] = tabName;
         hit.addEventListener(MouseEvent.CLICK,onSubTabClick);
         _tabSkin.addChild(hit);
      }

      private function onSubTabClick(event:MouseEvent) : void
      {
         var btn:MovieClip = event.currentTarget as MovieClip;
         if(!btn)
         {
            return;
         }
         _currentSubType = uint(_subTypeByButton[btn]);
         _page = 0;
         drawPage();
      }

      private function updateSubTabPanel() : void
      {
         if(!_tabSkin)
         {
            return;
         }

         var shouldShow:Boolean = _currentKind == 2 || _currentKind == 3;
         _tabSkin.visible = shouldShow;
         if(_subTabFullHitArea)
         {
            _subTabFullHitArea.visible = shouldShow;
         }
         if(!shouldShow)
         {
            return;
         }

         updateSubTabGroup("tab_2",_currentKind == 2);
         updateSubTabGroup("tab_3",_currentKind == 3);
         updateSubTabHitAreas();
         if(_subTabFullHitArea && _subTabFullHitArea.parent)
         {
            _subTabFullHitArea.parent.setChildIndex(_subTabFullHitArea,_subTabFullHitArea.parent.numChildren - 1);
         }
      }

      private function updateSubTabHitAreas() : void
      {
         var activeGroup:String = _currentKind == 2 ? "tab_2" : "tab_3";
         for(var key:Object in _subTabGroupByButton)
         {
            var display:DisplayObject = key as DisplayObject;
            if(display && display.parent == _tabSkin)
            {
               display.visible = String(_subTabGroupByButton[key]) == activeGroup;
            }
         }
      }

      private function updateSubTabGroup(tabName:String, isVisible:Boolean) : void
      {
         var tab:MovieClip = null;
         try
         {
            tab = _tabSkin[tabName] as MovieClip;
         }
         catch(error:Error)
         {
         }
         if(!tab)
         {
            return;
         }

         tab.visible = isVisible;
         if(!isVisible)
         {
            return;
         }

         for(var i:int = 0; i < tab.numChildren; i++)
         {
            var btn:MovieClip = tab.getChildAt(i) as MovieClip;
            if(btn && _subTypeByButton[btn] != undefined)
            {
               try
               {
                  btn.gotoAndStop(uint(_subTypeByButton[btn]) == _currentSubType ? 3 : 1);
               }
               catch(error2:Error)
               {
               }
            }
         }
      }

      private function updateKindButtonFrames() : void
      {
         if(!_skin)
         {
            return;
         }
         for(var i:int = 0; i < 5; i++)
         {
            var btn:MovieClip = _skin["btn_" + i] as MovieClip;
            if(btn)
            {
               try
               {
                  btn.gotoAndStop(i < _types.length && uint(_kindByButton[btn]) == _currentKind ? 3 : 1);
               }
               catch(error:Error)
               {
               }
            }
         }
      }

      private function drawPage() : void
      {
         removeChildrenSafe(_itemsLayer);
         clearSlotContents();
         rebuildIconSkin();
         prepareOriginalSlots();
         _commodityByCard = new Dictionary();
         _commodityByBuyButton = new Dictionary();
         _commodityByTryOnTarget = new Dictionary();
         updateKindButtonFrames();
         updateSubTabPanel();

         var list:Array = currentItems();
         var pages:int = Math.max(1,Math.ceil(list.length / PAGE_SIZE));
         setTurnButtonVisible(pages > 1);
         if(_page >= pages)
         {
            _page = pages - 1;
         }
         if(_page < 0)
         {
            _page = 0;
         }

         var start:int = _page * PAGE_SIZE;
         var end:int = Math.min(start + PAGE_SIZE,list.length);
         for(var i:int = start; i < end; i++)
         {
            drawItemCard(list[i],i - start);
            requestItemInfo(uint(list[i].commodityId));
         }

         showOriginalPageNumber(_page + 1);
         _status.text = list.length == 0 ? "No items" : "Items: " + list.length;
      }

      private function showOriginalPageNumber(page:int) : void
      {
         if(!_skin)
         {
            return;
         }
         try
         {
            var utils:Class = getDefinitionByName("com.mole2.core.utils.Utils") as Class;
            utils["showDigitalMc"](_skin,page,2,2,true,true);
            stopDigitalMcs();
         }
         catch(error:Error)
         {
            showOriginalPageNumberFallback(page);
         }
      }

      private function showOriginalPageNumberFallback(page:int) : void
      {
         try
         {
            var ones:int = page % 10;
            var tens:int = int(page / 10) % 10;
            var mc0:MovieClip = _skin["mc_0"] as MovieClip;
            var mc1:MovieClip = _skin["mc_1"] as MovieClip;
            if(mc0)
            {
               mc0.visible = true;
               mc0.gotoAndStop(tens + 1);
            }
            if(mc1)
            {
               mc1.visible = true;
               mc1.gotoAndStop(ones + 1);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function stopDigitalMcs() : void
      {
         try
         {
            for(var i:int = 0; i < 2; i++)
            {
               var mc:MovieClip = _skin["mc_" + i] as MovieClip;
               if(mc)
               {
                  mc.stop();
               }
            }
         }
         catch(error:Error)
         {
         }
      }

      private function drawItemCard(item:Object, slot:int) : void
      {
         var slotClip:MovieClip = getItemSlot(slot);
         if(slotClip)
         {
            populateOriginalSlot(slotClip,item,slot);
            return;
         }

         var col:int = slot % 3;
         var row:int = int(slot / 3);
         var card:Sprite = new Sprite();
         card.x = col * 154;
         card.y = row * 134;
         _commodityByCard[card] = uint(item.commodityId);
         _itemsLayer.addChild(card);

         var box:Shape = new Shape();
         box.graphics.beginFill(0xFFF4C7,0.92);
         box.graphics.lineStyle(1,0x9B6D2F,0.9);
         box.graphics.drawRoundRect(0,0,140,116,7,7);
         box.graphics.endFill();
         card.addChild(box);

         var iconBox:Shape = new Shape();
         iconBox.graphics.beginFill(0xE2D2A5,1);
         iconBox.graphics.lineStyle(1,0xB48743,1);
         iconBox.graphics.drawRoundRect(14,17,44,44,6,6);
         iconBox.graphics.endFill();
         card.addChild(iconBox);

         var iconHit:Sprite = new Sprite();
         iconHit.graphics.beginFill(0,0);
         iconHit.graphics.drawRect(12,15,48,48);
         iconHit.graphics.endFill();
         iconHit.buttonMode = true;
         _commodityByTryOnTarget[iconHit] = uint(item.commodityId);
         iconHit.addEventListener(MouseEvent.CLICK,onTryOnItem);
         card.addChild(iconHit);

         var nameText:TextField = label(String(item.name),13,0x4A2B12,true);
         nameText.x = 58;
         nameText.y = 8;
         nameText.width = 86;
         nameText.height = 36;
         nameText.autoSize = TextFieldAutoSize.NONE;
         nameText.multiline = true;
         card.addChild(nameText);

         var idText:TextField = label("ID " + item.commodityId,11,0x6B5539,false);
         idText.x = 12;
         idText.y = 56;
         card.addChild(idText);

         var priceText:TextField = label("Price: ...",11,0x7A3F19,false);
         priceText.name = "priceText";
         priceText.x = 12;
         priceText.y = 74;
         priceText.width = 124;
         priceText.autoSize = TextFieldAutoSize.NONE;
         card.addChild(priceText);

         var buyBtn:Sprite = button("\u8d2d\u4e70",52,24,0x8F5A24);
         buyBtn.x = 86;
         buyBtn.y = 88;
         _commodityByBuyButton[buyBtn] = uint(item.commodityId);
         buyBtn.addEventListener(MouseEvent.CLICK,onBuy);
         card.addChild(buyBtn);

         applyInfoToCard(card,uint(item.commodityId));
      }

      private function populateOriginalSlot(slotClip:MovieClip, item:Object, slot:int) : void
      {
         var commodityId:uint = uint(item.commodityId);
         slotClip.visible = true;
         stopMovieTree(slotClip);
         _commodityByCard[slotClip] = commodityId;

         setSlotText(slotClip,"nick",String(item.name));
         setSlotText(slotClip,"price","...");
         setSlotText(slotClip,"vip_price","...");

         try
         {
            if(slotClip["tip"])
            {
               slotClip["tip"].visible = false;
            }
         }
         catch(error:Error)
         {
         }

         var iconContainer:MovieClip = null;
         try
         {
            iconContainer = slotClip["icon"] as MovieClip;
         }
         catch(error2:Error)
         {
         }
         if(iconContainer)
         {
            iconContainer.buttonMode = true;
            _commodityByTryOnTarget[iconContainer] = commodityId;
            iconContainer.removeEventListener(MouseEvent.CLICK,onTryOnItem);
            iconContainer.addEventListener(MouseEvent.CLICK,onTryOnItem);
            loadCommodityIcon(commodityId,iconContainer);
         }

         try
         {
            var buyBtn:SimpleButton = slotClip["btn_buy"] as SimpleButton;
            if(buyBtn)
            {
               _commodityByBuyButton[buyBtn] = commodityId;
               buyBtn.removeEventListener(MouseEvent.CLICK,onBuy);
               buyBtn.addEventListener(MouseEvent.CLICK,onBuy);
            }
         }
         catch(error3:Error)
         {
         }
         applyInfoToCard(slotClip,commodityId);
      }

      private function loadCommodityIcon(commodityId:uint, iconContainer:MovieClip) : void
      {
         _iconContainerByCommodity[commodityId] = iconContainer;
         _commodityByIconContainer[iconContainer] = commodityId;

         var embeddedBytes:ByteArray = createEmbeddedCommodityIconBytes(commodityId);
         if(embeddedBytes)
         {
            loadEmbeddedCommodityIcon(commodityId,embeddedBytes);
            return;
         }

         var cachedIcon:DisplayObject = _iconByCommodity[commodityId] as DisplayObject;
         if(cachedIcon)
         {
            addCommodityIconToVisibleSlot(commodityId,cachedIcon);
            return;
         }
         if(_iconLoadingByCommodity[commodityId])
         {
            return;
         }

         try
         {
            _iconUrlCandidatesByCommodity[commodityId] = getCommodityIconUrlCandidates(commodityId);
            loadNextCommodityIconUrl(commodityId);
         }
         catch(error:Error)
         {
            delete _iconLoadingByCommodity[commodityId];
         }
      }

      private function loadEmbeddedCommodityIcon(commodityId:uint, bytes:ByteArray) : void
      {
         if(_iconLoadingByCommodity[commodityId])
         {
            return;
         }
         try
         {
            var loader:Loader = new Loader();
            var info:LoaderInfo = loader.contentLoaderInfo;
            info.addEventListener(Event.COMPLETE,onIconLoadComplete);
            info.addEventListener(IOErrorEvent.IO_ERROR,onIconLoadFailed);
            info.addEventListener(SecurityErrorEvent.SECURITY_ERROR,onIconLoadFailed);
            _iconLoadingByCommodity[commodityId] = true;
            _commodityByIconLoaderInfo[info] = commodityId;
            bytes.position = 0;
            loader.loadBytes(bytes,createIconLoaderContext());
         }
         catch(error:Error)
         {
            delete _iconLoadingByCommodity[commodityId];
         }
      }

      private function createEmbeddedCommodityIconBytes(commodityId:uint) : ByteArray
      {
         var iconClass:Class = null;
         switch(commodityId)
         {
            case 410148:
               iconClass = Icon410148;
               break;
            case 410150:
               iconClass = Icon410150;
               break;
            case 410136:
               iconClass = Icon410136;
               break;
            case 410087:
               iconClass = Icon410087;
               break;
            case 410107:
               iconClass = Icon410107;
               break;
            case 410106:
               iconClass = Icon410106;
               break;
            case 410101:
               iconClass = Icon410101;
               break;
            case 410102:
               iconClass = Icon410102;
               break;
            case 410103:
               iconClass = Icon410103;
               break;
            case 410104:
               iconClass = Icon410104;
               break;
            case 410105:
               iconClass = Icon410105;
               break;
            case 410109:
               iconClass = Icon410109;
               break;
         }
         if(!iconClass)
         {
            return null;
         }
         try
         {
            return new iconClass() as ByteArray;
         }
         catch(error:Error)
         {
         }
         return null;
      }

      private function onIconLoadComplete(event:Event) : void
      {
         var info:LoaderInfo = event.currentTarget as LoaderInfo;
         if(!info || !_commodityByIconLoaderInfo[info])
         {
            return;
         }

         var commodityId:uint = uint(_commodityByIconLoaderInfo[info]);
         cleanupIconLoaderInfo(info);
         delete _iconUrlCandidatesByCommodity[commodityId];
         delete _iconLoadingByCommodity[commodityId];

         var loader:Loader = info.loader;
         if(loader)
         {
            var icon:DisplayObject = loader;
            _iconByCommodity[commodityId] = icon;
            addCommodityIconToVisibleSlot(commodityId,icon);
         }
      }

      private function onIconLoadFailed(event:Event) : void
      {
         var info:LoaderInfo = event.currentTarget as LoaderInfo;
         if(!info || !_commodityByIconLoaderInfo[info])
         {
            return;
         }
         var commodityId:uint = uint(_commodityByIconLoaderInfo[info]);
         cleanupIconLoaderInfo(info);
         loadNextCommodityIconUrl(commodityId);
      }

      private function loadNextCommodityIconUrl(commodityId:uint) : void
      {
         var candidates:Array = _iconUrlCandidatesByCommodity[commodityId] as Array;
         if(!candidates || candidates.length == 0)
         {
            delete _iconUrlCandidatesByCommodity[commodityId];
            delete _iconLoadingByCommodity[commodityId];
            return;
         }

         var path:String = String(candidates.shift());
         try
         {
            var loader:Loader = new Loader();
            var info:LoaderInfo = loader.contentLoaderInfo;
            info.addEventListener(Event.COMPLETE,onIconLoadComplete);
            info.addEventListener(IOErrorEvent.IO_ERROR,onIconLoadFailed);
            info.addEventListener(SecurityErrorEvent.SECURITY_ERROR,onIconLoadFailed);
            _iconLoadingByCommodity[commodityId] = true;
            _commodityByIconLoaderInfo[info] = commodityId;
            loader.load(new URLRequest(normalizeResourceUrl(path)),createIconLoaderContext());
         }
         catch(error:Error)
         {
            loadNextCommodityIconUrl(commodityId);
         }
      }

      private function cleanupIconLoaderInfo(info:LoaderInfo) : void
      {
         var commodityId:uint = uint(_commodityByIconLoaderInfo[info]);
         info.removeEventListener(Event.COMPLETE,onIconLoadComplete);
         info.removeEventListener(IOErrorEvent.IO_ERROR,onIconLoadFailed);
         info.removeEventListener(SecurityErrorEvent.SECURITY_ERROR,onIconLoadFailed);
         delete _commodityByIconLoaderInfo[info];
         if(!(_iconUrlCandidatesByCommodity[commodityId] as Array))
         {
            delete _iconLoadingByCommodity[commodityId];
         }
      }

      private function createIconLoaderContext() : LoaderContext
      {
         var context:LoaderContext = new LoaderContext(false,ApplicationDomain.currentDomain);
         try
         {
            context["allowCodeImport"] = true;
         }
         catch(error:Error)
         {
         }
         return context;
      }

      private function cancelIconLoads() : void
      {
         for(var key:Object in _commodityByIconLoaderInfo)
         {
            cleanupIconLoaderInfo(key as LoaderInfo);
         }
      }

      private function getCommodityIconUrlCandidates(commodityId:uint) : Array
      {
         var paths:Array = [];
         var localPath:String = getLocalCommodityIconPath(commodityId);
         if(localPath)
         {
            paths.push(localPath);
         }

         var resourceId:uint = uint(_commodityResourceIdById[commodityId]);
         if(resourceId > 0)
         {
            paths.push("res/items/commodity/" + resourceId + ".swf");
         }

         var itemId:uint = uint(_commodityItemIdById[commodityId]);
         if(itemId > 0)
         {
            addItemIconCandidates(paths,itemId);
         }

         addItemIconCandidates(paths,commodityId);

         try
         {
            var resourcePath:String = ResourceUrl.getCommodityShowUrl(commodityId);
            if(resourcePath)
            {
               paths.push(resourcePath);
            }
         }
         catch(error:Error)
         {
         }

         return uniqueStrings(paths);
      }

      private function addItemIconCandidates(paths:Array, itemId:uint) : void
      {
         if(itemId == 0)
         {
            return;
         }
         try
         {
            var itemPath:String = ResourceUrl.getItemUrl(itemId);
            if(itemPath)
            {
               paths.push(itemPath);
            }
         }
         catch(error:Error)
         {
         }
         paths.push("res/items/cloth/icon/" + itemId + ".swf");
         paths.push("res/items/collection/icon/" + itemId + ".swf");
         paths.push("res/items/commodity/" + itemId + ".swf");
      }

      private function uniqueStrings(values:Array) : Array
      {
         var seen:Dictionary = new Dictionary();
         var result:Array = [];
         for each(var value:String in values)
         {
            if(value && !seen[value])
            {
               seen[value] = true;
               result.push(value);
            }
         }
         return result;
      }

      private function setupCommodityIconMap() : void
      {
         if(_commodityItemIdById[410148])
         {
            return;
         }

         try
         {
            var bytes:ByteArray = new CommodityXmlBytes() as ByteArray;
            bytes.position = 0;
            var xml:XML = new XML(bytes.readUTFBytes(bytes.length));
            for each(var mall:XML in xml.elements("Mall"))
            {
               var commodityId:uint = uint(mall.@MerchandiseID);
               if(commodityId == 0)
               {
                  continue;
               }

               var itemText:String = String(mall.@ItemID);
               var itemId:uint = uint(itemText.split(" ")[0]);
               if(itemId > 0)
               {
                  _commodityItemIdById[commodityId] = itemId;
               }
               if(mall.@ResourceId != undefined)
               {
                  _commodityResourceIdById[commodityId] = uint(mall.@ResourceId);
               }
            }
         }
         catch(error:Error)
         {
         }
      }

      private function getLocalCommodityIconPath(commodityId:uint) : String
      {
         switch(commodityId)
         {
            case 410148:
               return "res/items/collection/icon/270057.swf";
            case 410150:
               return "res/items/cloth/icon/89007.swf";
            case 410136:
               return "res/items/cloth/icon/89006.swf";
            case 410087:
               return "res/items/cloth/icon/89005.swf";
            case 410107:
               return "res/items/cloth/icon/89003.swf";
            case 410106:
               return "res/items/cloth/icon/89002.swf";
            case 410101:
               return "res/items/cloth/icon/147017.swf";
            case 410102:
               return "res/items/cloth/icon/147018.swf";
            case 410103:
               return "res/items/cloth/icon/147019.swf";
            case 410104:
               return "res/items/cloth/icon/147020.swf";
            case 410105:
               return "res/items/cloth/icon/147021.swf";
            case 410109:
               return "res/items/commodity/360039.swf";
         }
         return null;
      }

      private function normalizeResourceUrl(path:String) : String
      {
         if(path.indexOf("http://") == 0 || path.indexOf("https://") == 0 || path.indexOf("file://") == 0)
         {
            return path;
         }
         while(path.indexOf("./") == 0)
         {
            path = path.substr(2);
         }

         var moduleUrl:String = loaderInfo ? loaderInfo.url : "";
         var marker:String = "/module/";
         var markerIndex:int = moduleUrl.indexOf(marker);
         if(markerIndex >= 0)
         {
            return moduleUrl.substr(0,markerIndex + 1) + path;
         }
         return path;
      }

      private function addCommodityIconToVisibleSlot(commodityId:uint, icon:DisplayObject) : void
      {
         var iconContainer:MovieClip = _iconContainerByCommodity[commodityId] as MovieClip;
         if(!iconContainer || uint(_commodityByIconContainer[iconContainer]) != commodityId)
         {
            return;
         }
         if(icon.parent && icon.parent != iconContainer)
         {
            icon.parent.removeChild(icon);
         }
         iconContainer.addChild(icon);
         fitIconLoaderInBox(icon,4,8,48,48);
         _slotContents.push(icon);
      }

      private function fitIconLoaderInBox(icon:DisplayObject, boxX:Number, boxY:Number, boxWidth:Number, boxHeight:Number) : void
      {
         icon.x = boxX;
         icon.y = boxY;
         icon.scaleX = boxWidth / 55;
         icon.scaleY = boxHeight / 55;
      }

      private function fitIconInBox(icon:DisplayObject, container:DisplayObjectContainer, boxX:Number, boxY:Number, boxWidth:Number, boxHeight:Number) : void
      {
         icon.scaleX = 1;
         icon.scaleY = 1;

         var localBounds:Rectangle = icon.getBounds(icon);
         var scale:Number = Math.min(boxWidth / Math.max(1,localBounds.width),boxHeight / Math.max(1,localBounds.height),1);
         icon.scaleX = scale;
         icon.scaleY = scale;

         var bounds:Rectangle = icon.getBounds(container);
         icon.x += boxX + (boxWidth - bounds.width) / 2 - bounds.x;
         icon.y += boxY + (boxHeight - bounds.height) / 2 - bounds.y;
      }

      private function setSlotText(slotClip:MovieClip, name:String, text:String) : void
      {
         try
         {
            var field:TextField = slotClip[name] as TextField;
            if(field)
            {
               field.text = text;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function applyInfoToCard(card:Sprite, commodityId:uint) : void
      {
         var slotClip:MovieClip = card as MovieClip;
         if(slotClip)
         {
            var slotInfo:Object = _infoByCommodity[commodityId];
            if(slotInfo)
            {
               setSlotText(slotClip,"price",String(uint(slotInfo.price) / 100));
               setSlotText(slotClip,"vip_price",String(uint(slotInfo.vip_Price) / 100));
            }
            return;
         }

         var priceText:TextField = card.getChildByName("priceText") as TextField;
         if(!priceText)
         {
            return;
         }
         var info:Object = _infoByCommodity[commodityId];
         if(info)
         {
            priceText.text = String(uint(info.price) / 100) + " / VIP " + String(uint(info.vip_Price) / 100);
         }
      }

      private function refreshVisibleItemInfo(commodityId:uint) : void
      {
         for(var k:int = 0; k < PAGE_SIZE; k++)
         {
            var originalSlot:MovieClip = getItemSlot(k);
            if(originalSlot && uint(_commodityByCard[originalSlot]) == commodityId)
            {
               applyInfoToCard(originalSlot,commodityId);
            }
         }

         for(var i:int = 0; i < _slotContents.length; i++)
         {
            var slotCard:Sprite = _slotContents[i] as Sprite;
            if(slotCard && uint(_commodityByCard[slotCard]) == commodityId)
            {
               applyInfoToCard(slotCard,commodityId);
            }
         }
         if(_itemsLayer)
         {
            for(var j:int = 0; j < _itemsLayer.numChildren; j++)
            {
               var card:Sprite = _itemsLayer.getChildAt(j) as Sprite;
               if(card && uint(_commodityByCard[card]) == commodityId)
               {
                  applyInfoToCard(card,commodityId);
               }
            }
         }
      }

      private function getItemSlot(slot:int) : MovieClip
      {
         try
         {
            if(_iconSkin && _iconSkin["item_" + slot])
            {
               return _iconSkin["item_" + slot] as MovieClip;
            }
         }
         catch(error:Error)
         {
         }
         return null;
      }

      private function prepareOriginalSlots() : void
      {
         for(var i:int = 0; i < PAGE_SIZE; i++)
         {
            var slotClip:MovieClip = getItemSlot(i);
            if(slotClip)
            {
               slotClip.visible = false;
               stopMovieTree(slotClip);
               setSlotText(slotClip,"nick","");
               setSlotText(slotClip,"price","");
               setSlotText(slotClip,"vip_price","");
               try
               {
                  if(slotClip["tip"])
                  {
                     slotClip["tip"].visible = false;
                  }
               }
               catch(error:Error)
               {
               }
            }
         }
      }

      private function setTurnButtonVisible(isVisible:Boolean) : void
      {
         setSkinChildVisible("btn_up",isVisible);
         setSkinChildVisible("btn_down",isVisible);
      }

      private function setSkinChildVisible(name:String, isVisible:Boolean) : void
      {
         try
         {
            if(_skin && _skin[name])
            {
               (_skin[name] as DisplayObject).visible = isVisible;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function clearSlotContents() : void
      {
         for(var i:int = 0; i < _slotContents.length; i++)
         {
            var content:DisplayObject = _slotContents[i] as DisplayObject;
            if(content && content.parent)
            {
               content.parent.removeChild(content);
            }
         }
         _slotContents = [];
      }

      private function stopMovieTree(display:DisplayObject) : void
      {
         var mc:MovieClip = display as MovieClip;
         if(mc)
         {
            try
            {
               mc.gotoAndStop(1);
            }
            catch(error:Error)
            {
               mc.stop();
            }
         }

         var container:DisplayObjectContainer = display as DisplayObjectContainer;
         if(!container)
         {
            return;
         }
         for(var i:int = 0; i < container.numChildren; i++)
         {
            stopMovieTree(container.getChildAt(i));
         }
      }

      private function onKindClick(event:MouseEvent) : void
      {
         _currentKind = uint(_kindByButton[event.currentTarget]);
         _currentSubType = 0;
         _page = 0;
         drawPage();
      }

      private function onPrevPage(event:MouseEvent) : void
      {
         var pages:int = Math.max(1,Math.ceil(currentItems().length / PAGE_SIZE));
         _page = (_page - 1 + pages) % pages;
         drawPage();
      }

      private function onNextPage(event:MouseEvent) : void
      {
         var pages:int = Math.max(1,Math.ceil(currentItems().length / PAGE_SIZE));
         _page = (_page + 1) % pages;
         drawPage();
      }

      private function onClose(event:MouseEvent) : void
      {
         destroy();
      }

      private function onBuy(event:MouseEvent) : void
      {
         var commodityId:uint = uint(_commodityByBuyButton[event.currentTarget]);
         try
         {
            var confirmPanel:Class = getDefinitionByName("com.mole2.app.ui.panel.SecretConfirmPanel") as Class;
            if(shouldUseBulkConfirm(commodityId))
            {
               showCustomCommodityConfirm(commodityId);
            }
            else
            {
               confirmPanel["show"](createMallItemInfo(commodityId),onOriginalBuyComplete,getClientUiLayer(),true);
               scheduleConfirmIconPatch(commodityId);
            }
            _status.text = "Buy confirm: " + commodityId;
         }
         catch(error:Error)
         {
            _status.text = "Buy panel failed: " + error.message;
         }
      }

      private function shouldUseBulkConfirm(commodityId:uint) : Boolean
      {
         if(_currentKind == 4)
         {
            return true;
         }
         try
         {
            var commodityConfig:Class = getDefinitionByName("com.mole2.core.config.xml.CommodityXMLConfig") as Class;
            return Boolean(commodityConfig["isGroupCommodity"](commodityId));
         }
         catch(error:Error)
         {
         }
         return false;
      }

      private function showCustomCommodityConfirm(commodityId:uint) : void
      {
         removeCustomCommodityConfirm();
         try
         {
            var uiResManager:Object = getDefinitionByName("com.mole2.core.manager.UIResManager");
            _customConfirmPanel = uiResManager["extendUIRes"].getSprite("RES_mallConfirmPanel") as Sprite;
            if(!_customConfirmPanel)
            {
               return;
            }
            _customConfirmCommodityId = commodityId;
            _customConfirmCount = 1;
            initCustomConfirmPanel(commodityId);
            getClientUiLayer().addChild(_customConfirmPanel);
         }
         catch(error:Error)
         {
            _status.text = "Buy panel failed: " + error.message;
            removeCustomCommodityConfirm();
         }
      }

      private function initCustomConfirmPanel(commodityId:uint) : void
      {
         var itemPanel:MovieClip = _customConfirmPanel["mc_item"] as MovieClip;
         var itemsPanel:MovieClip = _customConfirmPanel["mc_item2"] as MovieClip;
         if(itemsPanel)
         {
            itemsPanel.visible = false;
         }
         if(itemPanel)
         {
            itemPanel.visible = true;
            setCustomConfirmText(itemPanel,"nick",getCommodityName(commodityId));
            setCustomConfirmText(itemPanel,"txt_count",String(_customConfirmCount));
            bindCustomConfirmButton(itemPanel,"btn_decrease",onCustomConfirmCountChange);
            bindCustomConfirmButton(itemPanel,"btn_add",onCustomConfirmCountChange);
            var iconContainer:MovieClip = itemPanel["icon"] as MovieClip;
            if(iconContainer)
            {
               loadConfirmIcon(commodityId,iconContainer);
            }
         }

         initCustomConfirmMoney();
         bindCustomConfirmRootButton("confirm_btn",onCustomConfirmBuy);
         bindCustomConfirmRootButton("cancel_btn",onCustomConfirmCancel);
      }

      private function setCustomConfirmText(container:Object, name:String, value:String) : void
      {
         try
         {
            var field:TextField = container[name] as TextField;
            if(field)
            {
               field.text = value;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function bindCustomConfirmButton(container:Object, name:String, handler:Function) : void
      {
         try
         {
            var button:DisplayObject = container[name] as DisplayObject;
            if(button)
            {
               button.addEventListener(MouseEvent.CLICK,handler);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function bindCustomConfirmRootButton(name:String, handler:Function) : void
      {
         bindCustomConfirmButton(_customConfirmPanel,name,handler);
      }

      private function initCustomConfirmMoney() : void
      {
         var info:MallItemInfo = createMallItemInfo(_customConfirmCommodityId);
         setCustomConfirmMoneyMc(_customConfirmPanel["mc_pay"] as MovieClip,Number(info.price) * _customConfirmCount / 100);
         setCustomConfirmMoneyMc(_customConfirmPanel["mc_vipPay"] as MovieClip,Number(info.vip_Price) * _customConfirmCount / 100);
      }

      private function setCustomConfirmMoneyMc(moneyMc:MovieClip, money:Number) : void
      {
         if(!moneyMc)
         {
            return;
         }
         try
         {
            var text:String = money.toString();
            for(var i:int = 0; i < 5; i++)
            {
               if(moneyMc["mc_" + i])
               {
                  moneyMc["mc_" + i].visible = true;
               }
            }
            for(var j:int = 0; j < text.length && j < 5; j++)
            {
               var digit:MovieClip = moneyMc["mc_" + j] as MovieClip;
               if(digit)
               {
                  digit.gotoAndStop(text.charAt(j) == "." ? 11 : uint(text.charAt(j)) + 1);
               }
            }
            for(var k:int = text.length; k < 5; k++)
            {
               if(moneyMc["mc_" + k])
               {
                  moneyMc["mc_" + k].visible = false;
               }
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onCustomConfirmCountChange(event:MouseEvent) : void
      {
         var name:String = event.currentTarget ? String(event.currentTarget.name) : "";
         if(name == "btn_decrease")
         {
            _customConfirmCount = Math.max(1,_customConfirmCount - 1);
         }
         else
         {
            _customConfirmCount = Math.min(99,_customConfirmCount + 1);
         }
         try
         {
            setCustomConfirmText(_customConfirmPanel["mc_item"],"txt_count",String(_customConfirmCount));
         }
         catch(error:Error)
         {
         }
         initCustomConfirmMoney();
      }

      private function onCustomConfirmBuy(event:MouseEvent) : void
      {
         try
         {
            socketClass().addCmdListener(CMD_BUY_MALL_ITEM,onCustomConfirmBuyComplete);
            var bytes:ByteArray = new ByteArray();
            var bytesMD5:ByteArray = new ByteArray();
            bytesMD5.length = 32;
            bytes.writeBytes(bytesMD5,0,32);
            bytes.writeUnsignedInt(_customConfirmCommodityId);
            bytes.writeShort(_customConfirmCount);
            socketClass().send(CMD_BUY_MALL_ITEM,bytes);
         }
         catch(error:Error)
         {
            _status.text = "Buy failed: " + error.message;
         }
      }

      private function onCustomConfirmBuyComplete(event:Object) : void
      {
         try
         {
            socketClass().removeCmdListener(CMD_BUY_MALL_ITEM,onCustomConfirmBuyComplete);
         }
         catch(error:Error)
         {
         }
         var protocol:Object = event ? event.data : null;
         showGainItemsFromProtocol(protocol);
         updateRoleMoneyFromProtocol(protocol);
         requestMoney();
         removeCustomCommodityConfirm();
      }

      private function onCustomConfirmCancel(event:MouseEvent) : void
      {
         removeCustomCommodityConfirm();
      }

      private function removeCustomCommodityConfirm() : void
      {
         try
         {
            socketClass().removeCmdListener(CMD_BUY_MALL_ITEM,onCustomConfirmBuyComplete);
         }
         catch(error:Error)
         {
         }
         if(_customConfirmPanel)
         {
            try
            {
               var itemPanel:MovieClip = _customConfirmPanel["mc_item"] as MovieClip;
               if(itemPanel)
               {
                  removeCustomConfirmButton(itemPanel,"btn_decrease",onCustomConfirmCountChange);
                  removeCustomConfirmButton(itemPanel,"btn_add",onCustomConfirmCountChange);
               }
               removeCustomConfirmButton(_customConfirmPanel,"confirm_btn",onCustomConfirmBuy);
               removeCustomConfirmButton(_customConfirmPanel,"cancel_btn",onCustomConfirmCancel);
            }
            catch(error2:Error)
            {
            }
            if(_customConfirmPanel.parent)
            {
               _customConfirmPanel.parent.removeChild(_customConfirmPanel);
            }
         }
         _customConfirmPanel = null;
         _customConfirmCommodityId = 0;
         _customConfirmCount = 1;
      }

      private function removeCustomConfirmButton(container:Object, name:String, handler:Function) : void
      {
         try
         {
            var button:DisplayObject = container[name] as DisplayObject;
            if(button)
            {
               button.removeEventListener(MouseEvent.CLICK,handler);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onOriginalBuyComplete(protocol:Object = null) : void
      {
         _status.text = "Buy complete";
         cancelConfirmIconPatch();
         updateRoleMoneyFromProtocol(protocol);
         requestMoney();
      }

      private function createRoleShowPanel() : void
      {
         if(!_skin)
         {
            return;
         }
         try
         {
            _roleSkin = new MallRoleShowPanelSkin() as Sprite;
            _roleSkin.x = 28;
            _roleSkin.y = 151;
            _skin.addChild(_roleSkin);
            initRoleSkinButtons();
            initRoleSkeleton();
            initRoleIdentity();
            updateTryOnPrice();
         }
         catch(error:Error)
         {
            _roleSkin = null;
         }
      }

      private function initRoleSkinButtons() : void
      {
         bindRoleButton("btn_reset",onRoleReset);
         bindRoleButton("btn_buy",onRoleBuy);
         bindRoleButton("btn_refill",onRoleRefill);
         bindRoleButton("btn_vip",onRoleVip);
         bindRoleTab("btn_show",true);
         bindRoleTab("btn_news",false);
         try
         {
            if(_roleSkin["mc_news"])
            {
               _roleSkin["mc_news"].visible = false;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function bindRoleButton(name:String, handler:Function) : void
      {
         try
         {
            var button:DisplayObject = _roleSkin[name] as DisplayObject;
            if(button)
            {
               button.addEventListener(MouseEvent.CLICK,handler);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function bindRoleTab(name:String, selected:Boolean) : void
      {
         try
         {
            var tab:MovieClip = _roleSkin[name] as MovieClip;
            if(tab)
            {
               tab.buttonMode = true;
               tab.gotoAndStop(selected ? 2 : 1);
               tab.addEventListener(MouseEvent.CLICK,name == "btn_show" ? onRoleShowTab : onRoleNewsTab);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function initRoleSkeleton() : void
      {
         try
         {
            var mainManager:Object = getDefinitionByName("com.mole2.core.manager.MainManager");
            _showSkeleton = mainManager["selfRole"]["skeleton"].getShowSkeleton();
            _showSkeleton.changeCloth(_tryOnClothIds);
            _roleSkin.addChild(_showSkeleton.skeletonMC);
            _showSkeleton.skeletonMC.visible = true;
            _showSkeleton.skeletonMC.x = 135;
            _showSkeleton.skeletonMC.y = 235;
         }
         catch(error:Error)
         {
         }
      }

      private function initRoleIdentity() : void
      {
         try
         {
            var mainManager:Object = getDefinitionByName("com.mole2.core.manager.MainManager");
            var roleInfo:Object = mainManager["selfRole"]["personInfo"];
            if(_roleSkin["txt_nickName"])
            {
               var nick:TextField = _roleSkin["txt_nickName"] as TextField;
               nick.autoSize = TextFieldAutoSize.CENTER;
               nick.text = String(roleInfo["nick"]);
            }
            if(_roleSkin["vip_icon"])
            {
               var vipIcon:MovieClip = _roleSkin["vip_icon"] as MovieClip;
               vipIcon.gotoAndStop(uint(roleInfo["vipLevel"]));
               vipIcon.visible = Boolean(roleInfo["vip"]);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function destroyRoleShowPanel() : void
      {
         cancelTryOnIconLoads();
         if(_roleSkin)
         {
            removeRoleButton("btn_reset",onRoleReset);
            removeRoleButton("btn_buy",onRoleBuy);
            removeRoleButton("btn_refill",onRoleRefill);
            removeRoleButton("btn_vip",onRoleVip);
            removeRoleButton("btn_show",onRoleShowTab);
            removeRoleButton("btn_news",onRoleNewsTab);
            if(_roleSkin.parent)
            {
               _roleSkin.parent.removeChild(_roleSkin);
            }
         }
         _roleSkin = null;
         _showSkeleton = null;
         _tryOnClothIds = [];
         _tryOnCommodityIds = [];
         _tryOnInfos = [];
         _tryOnItemBySlot = new Dictionary();
         _tryOnCommodityBySlot = new Dictionary();
      }

      private function removeRoleButton(name:String, handler:Function) : void
      {
         try
         {
            var button:DisplayObject = _roleSkin[name] as DisplayObject;
            if(button)
            {
               button.removeEventListener(MouseEvent.CLICK,handler);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onRoleShowTab(event:MouseEvent) : void
      {
         setRoleShowMode(true);
      }

      private function onRoleNewsTab(event:MouseEvent) : void
      {
         setRoleShowMode(false);
      }

      private function setRoleShowMode(showSkeleton:Boolean) : void
      {
         try
         {
            (_roleSkin["btn_show"] as MovieClip).gotoAndStop(showSkeleton ? 2 : 1);
            (_roleSkin["btn_news"] as MovieClip).gotoAndStop(showSkeleton ? 1 : 2);
            if(_roleSkin["mc_news"])
            {
               _roleSkin["mc_news"].visible = !showSkeleton;
            }
            if(_showSkeleton)
            {
               _showSkeleton.skeletonMC.visible = showSkeleton;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onTryOnItem(event:MouseEvent) : void
      {
         event.stopPropagation();
         var commodityId:uint = uint(_commodityByTryOnTarget[event.currentTarget]);
         var itemId:uint = resolveCommodityItemId(commodityId);
         if(!isTryOnItem(itemId))
         {
            return;
         }
         setRoleShowMode(true);
         updateTryOnCloth(commodityId,itemId);
      }

      private function isTryOnItem(itemId:uint) : Boolean
      {
         var clothType:String = getClothType(itemId);
         return clothType != "" && clothType != "crystal";
      }

      private function updateTryOnCloth(commodityId:uint, itemId:uint) : void
      {
         var slotType:uint = getTryOnSlotType(itemId,commodityId);
         if(slotType == 0)
         {
            return;
         }
         removeTryOnSlot(slotType);
         _tryOnItemBySlot[slotType] = itemId;
         _tryOnCommodityBySlot[slotType] = commodityId;
         _tryOnClothIds.push(itemId);
         _tryOnCommodityIds.push(commodityId);
         _tryOnInfos.push(createMallItemInfo(commodityId));
         loadTryOnSlotIcon(slotType,itemId);
         changeTryOnCloth();
      }

      private function removeTryOnSlot(slotType:uint) : void
      {
         var oldItemId:uint = uint(_tryOnItemBySlot[slotType]);
         var oldCommodityId:uint = uint(_tryOnCommodityBySlot[slotType]);
         removeValueFromArray(_tryOnClothIds,oldItemId);
         removeValueFromArray(_tryOnCommodityIds,oldCommodityId);
         for(var i:int = _tryOnInfos.length - 1; i >= 0; i--)
         {
            if(_tryOnInfos[i] && uint(_tryOnInfos[i].commodityId) == oldCommodityId)
            {
               _tryOnInfos.splice(i,1);
            }
         }
         clearTryOnSlotIcon(slotType);
      }

      private function removeValueFromArray(values:Array, value:uint) : void
      {
         for(var i:int = values.length - 1; i >= 0; i--)
         {
            if(uint(values[i]) == value)
            {
               values.splice(i,1);
            }
         }
      }

      private function changeTryOnCloth() : void
      {
         try
         {
            if(_showSkeleton)
            {
               _showSkeleton.changeCloth(_tryOnClothIds);
            }
         }
         catch(error:Error)
         {
         }
         updateTryOnPrice();
      }

      private function updateTryOnPrice() : void
      {
         _tryOnPriceTotal = 0;
         for each(var info:MallItemInfo in _tryOnInfos)
         {
            _tryOnPriceTotal += uint(info.vip_Price || info.price);
         }
         setRoleText("txt_price",String(_tryOnPriceTotal / 100));
      }

      private function setRoleText(name:String, value:String) : void
      {
         try
         {
            var field:TextField = _roleSkin[name] as TextField;
            if(field)
            {
               field.text = value;
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onRoleReset(event:MouseEvent) : void
      {
         clearTryOnSlots();
         _tryOnClothIds = [];
         _tryOnCommodityIds = [];
         _tryOnInfos = [];
         _tryOnItemBySlot = new Dictionary();
         _tryOnCommodityBySlot = new Dictionary();
         changeTryOnCloth();
      }

      private function clearTryOnSlots() : void
      {
         for(var slotType:uint = 1; slotType <= 8; slotType++)
         {
            clearTryOnSlotIcon(slotType);
         }
      }

      private function onRoleBuy(event:MouseEvent) : void
      {
         if(_tryOnInfos.length == 0)
         {
            return;
         }
         try
         {
            var infos:Vector.<MallItemInfo> = new Vector.<MallItemInfo>();
            for each(var info:MallItemInfo in _tryOnInfos)
            {
               infos.push(info);
            }
            var confirmPanel:Class = getDefinitionByName("com.mole2.app.ui.panel.SecretConfirmPanel") as Class;
            confirmPanel["showByItems"](infos,onTryOnBuyComplete,getClientUiLayer(),false);
         }
         catch(error:Error)
         {
            _status.text = "Try-on buy failed: " + error.message;
         }
      }

      private function onTryOnBuyComplete(protocol:Object = null) : void
      {
         updateRoleMoneyFromProtocol(protocol);
         showGainItemsFromProtocol(protocol);
         requestMoney();
      }

      private function showGainItemsFromProtocol(protocol:Object) : void
      {
         try
         {
            if(!protocol || !protocol.itemsArr)
            {
               return;
            }
            var gainAlert:Class = getDefinitionByName("com.mole2.core.ui.dialogs.GainItemAlert") as Class;
            for(var i:int = 0; i < protocol.itemsArr.length; i++)
            {
               var item:Object = protocol.itemsArr[i];
               gainAlert["showItem"](uint(item.goodID),uint(protocol.count) * uint(item.count));
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onRoleRefill(event:MouseEvent) : void
      {
         try
         {
            var manager:Class = getDefinitionByName("com.mole2.core.manager.LinkRefillPageManager") as Class;
            manager["getUrlSessionAction"]();
         }
         catch(error:Error)
         {
         }
      }

      private function onRoleVip(event:MouseEvent) : void
      {
         try
         {
            var manager:Class = getDefinitionByName("com.mole2.core.manager.LinkPayPageManager") as Class;
            manager["getUrlSessionAction"]();
         }
         catch(error:Error)
         {
         }
      }

      private function createMallItemInfo(commodityId:uint) : MallItemInfo
      {
         var source:Object = _infoByCommodity[commodityId];
         var info:MallItemInfo = new MallItemInfo();
         info.commodityId = commodityId;
         info.price = source && source.price != undefined ? uint(source.price) : 100;
         info.vip_Price = source && source.vip_Price != undefined ? uint(source.vip_Price) : 80;
         info.novip_Price = source && source.novip_Price != undefined ? uint(source.novip_Price) : info.price;
         info.Type = source && source.Type != undefined ? uint(source.Type) : getItemTypeForCommodity(commodityId);
         info.category = source && source.category != undefined ? uint(source.category) : _currentKind;
         info.gift_money_num = source && source.gift_money_num != undefined ? uint(source.gift_money_num) : 0;
         info.must_vip = source && source.must_vip != undefined ? uint(source.must_vip) : 0;
         info.max_limit = source && source.max_limit != undefined ? uint(source.max_limit) : 99;
         info.Total_count = source && source.Total_count != undefined ? uint(source.Total_count) : 0;
         info.current_count = source && source.current_count != undefined ? uint(source.current_count) : 0;
         info.is_valid = source && source.is_valid != undefined ? uint(source.is_valid) : 1;
         info.flag = source && source.flag != undefined ? uint(source.flag) : 0;
         return info;
      }

      private function updateRoleMoneyFromProtocol(protocol:Object) : void
      {
         try
         {
            if(protocol && protocol.surplusMoney != undefined)
            {
               _mallMoney = Number(protocol.surplusMoney) / 100;
               showRoleMoney(_mallMoney);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function loadTryOnSlotIcon(slotType:uint, itemId:uint) : void
      {
         var slot:MovieClip = getTryOnSlot(slotType);
         if(!slot)
         {
            return;
         }
         clearTryOnSlotIcon(slotType);
         loadNextTryOnIconUrl(slotType,getCommodityIconUrlCandidates(itemId));
      }

      private function loadNextTryOnIconUrl(slotType:uint, candidates:Array) : void
      {
         if(!candidates || candidates.length == 0)
         {
            return;
         }
         var path:String = String(candidates.shift());
         try
         {
            var loader:Loader = new Loader();
            var info:LoaderInfo = loader.contentLoaderInfo;
            info.addEventListener(Event.COMPLETE,onTryOnIconLoadComplete);
            info.addEventListener(IOErrorEvent.IO_ERROR,onTryOnIconLoadFailed);
            info.addEventListener(SecurityErrorEvent.SECURITY_ERROR,onTryOnIconLoadFailed);
            _tryOnIconByLoaderInfo[info] = loader;
            _tryOnSlotByLoaderInfo[info] = slotType;
            _tryOnCandidatesByLoaderInfo[info] = candidates;
            loader.load(new URLRequest(normalizeResourceUrl(path)),createIconLoaderContext());
         }
         catch(error:Error)
         {
            loadNextTryOnIconUrl(slotType,candidates);
         }
      }

      private function onTryOnIconLoadComplete(event:Event) : void
      {
         var info:LoaderInfo = event.currentTarget as LoaderInfo;
         if(!info)
         {
            return;
         }
         var slotType:uint = uint(_tryOnSlotByLoaderInfo[info]);
         var loader:Loader = _tryOnIconByLoaderInfo[info] as Loader;
         cleanupTryOnIconLoaderInfo(info);
         var slot:MovieClip = getTryOnSlot(slotType);
         if(slot && loader)
         {
            removePatchedTryOnSlotIcons(slot);
            loader.name = "$mallModuleTryOnIcon";
            loader.mouseEnabled = false;
            loader.mouseChildren = false;
            slot.addChild(loader);
            fitIconLoaderInBox(loader,5,5,46,46);
         }
      }

      private function onTryOnIconLoadFailed(event:Event) : void
      {
         var info:LoaderInfo = event.currentTarget as LoaderInfo;
         if(!info)
         {
            return;
         }
         var slotType:uint = uint(_tryOnSlotByLoaderInfo[info]);
         var candidates:Array = _tryOnCandidatesByLoaderInfo[info] as Array;
         cleanupTryOnIconLoaderInfo(info);
         loadNextTryOnIconUrl(slotType,candidates);
      }

      private function cleanupTryOnIconLoaderInfo(info:LoaderInfo) : void
      {
         info.removeEventListener(Event.COMPLETE,onTryOnIconLoadComplete);
         info.removeEventListener(IOErrorEvent.IO_ERROR,onTryOnIconLoadFailed);
         info.removeEventListener(SecurityErrorEvent.SECURITY_ERROR,onTryOnIconLoadFailed);
         delete _tryOnIconByLoaderInfo[info];
         delete _tryOnSlotByLoaderInfo[info];
         delete _tryOnCandidatesByLoaderInfo[info];
      }

      private function cancelTryOnIconLoads() : void
      {
         for(var key:Object in _tryOnIconByLoaderInfo)
         {
            cleanupTryOnIconLoaderInfo(key as LoaderInfo);
         }
      }

      private function getTryOnSlot(slotType:uint) : MovieClip
      {
         if(!_roleSkin || slotType == 0)
         {
            return null;
         }
         try
         {
            return _roleSkin["mc_suit" + String(slotType - 1)] as MovieClip;
         }
         catch(error:Error)
         {
         }
         return null;
      }

      private function clearTryOnSlotIcon(slotType:uint) : void
      {
         var slot:MovieClip = getTryOnSlot(slotType);
         if(slot)
         {
            removePatchedTryOnSlotIcons(slot);
         }
      }

      private function removePatchedTryOnSlotIcons(slot:MovieClip) : void
      {
         for(var i:int = slot.numChildren - 1; i >= 0; i--)
         {
            if(slot.getChildAt(i).name == "$mallModuleTryOnIcon")
            {
               slot.removeChildAt(i);
            }
         }
      }

      private function getTryOnSlotType(itemId:uint, commodityId:uint) : uint
      {
         var clothType:String = getClothType(itemId);
         switch(clothType)
         {
            case "head":
               return 1;
            case "body":
               return 2;
            case "hand":
               return 3;
            case "foot":
               return 4;
            case "weapon":
               return 5;
            case "shield":
               return 6;
            case "necklace":
               return 7;
         }
         return getItemTypeForCommodity(commodityId);
      }

      private function getClothType(itemId:uint) : String
      {
         try
         {
            var clothInfo:Class = getDefinitionByName("com.mole2.core.config.xml.ClothXMLInfo") as Class;
            return String(clothInfo["getClothType"](itemId));
         }
         catch(error:Error)
         {
         }
         return "";
      }

      private function getItemTypeForCommodity(commodityId:uint) : uint
      {
         for each(var type:Object in _types)
         {
            for each(var item:Object in type.items)
            {
               if(uint(item.commodityId) == commodityId)
               {
                  return uint(item.itemType);
               }
            }
         }
         return 0;
      }

      private function scheduleConfirmIconPatch(commodityId:uint) : void
      {
         _confirmIconCommodityId = commodityId;
         _confirmIconFrameCount = 0;
         _confirmIconIsBulk = false;
         removeEventListener(Event.ENTER_FRAME,onConfirmIconPatchFrame);
         addEventListener(Event.ENTER_FRAME,onConfirmIconPatchFrame);
      }

      private function scheduleBulkConfirmIconPatch(commodityId:uint) : void
      {
         _confirmIconCommodityId = commodityId;
         _confirmIconFrameCount = 0;
         _confirmIconIsBulk = true;
         removeEventListener(Event.ENTER_FRAME,onConfirmIconPatchFrame);
         addEventListener(Event.ENTER_FRAME,onConfirmIconPatchFrame);
      }

      private function cancelConfirmIconPatch() : void
      {
         removeEventListener(Event.ENTER_FRAME,onConfirmIconPatchFrame);
         _confirmIconCommodityId = 0;
         _confirmIconFrameCount = 0;
         _confirmIconIsBulk = false;
      }

      private function onConfirmIconPatchFrame(event:Event) : void
      {
         ++_confirmIconFrameCount;
         var commodityId:uint = _confirmIconCommodityId;
         if(_confirmIconIsBulk)
         {
            var panel:DisplayObjectContainer = findOriginalConfirmPanel();
            if(panel)
            {
               cancelConfirmIconPatch();
               patchBulkConfirmPanel(panel,commodityId);
               return;
            }
         }
         else
         {
            var iconContainer:MovieClip = findOriginalConfirmIconContainer();
            if(iconContainer)
            {
               cancelConfirmIconPatch();
               loadConfirmIcon(commodityId,iconContainer);
               return;
            }
         }
         if(_confirmIconFrameCount > 90)
         {
            cancelConfirmIconPatch();
         }
      }

      private function findOriginalConfirmPanel() : DisplayObjectContainer
      {
         var uiLayer:DisplayObjectContainer = getClientUiLayer();
         if(!uiLayer)
         {
            return null;
         }

         for(var i:int = uiLayer.numChildren - 1; i >= 0; i--)
         {
            var child:DisplayObject = uiLayer.getChildAt(i);
            if(getQualifiedClassName(child) == "com.mole2.app.ui.panel::SecretConfirmPanel")
            {
               return child as DisplayObjectContainer;
            }
         }
         return null;
      }

      private function findOriginalConfirmIconContainer() : MovieClip
      {
         return findConfirmIconInPanel(findOriginalConfirmPanel());
      }

      private function patchBulkConfirmPanel(panel:DisplayObjectContainer, commodityId:uint) : void
      {
         removePatchedBulkConfirm(panel);
         try
         {
            var tips:DisplayObject = findNamedDisplay(panel,"mc_item2");
            if(tips)
            {
               tips.visible = false;
            }
         }
         catch(error:Error)
         {
         }

         var overlay:MovieClip = new MovieClip();
         overlay.name = "$mallModuleBulkConfirm";
         overlay.mouseEnabled = false;
         overlay.mouseChildren = false;
         overlay.x = 58;
         overlay.y = 46;
         panel.addChild(overlay);

         var title:TextField = label(getCommodityName(commodityId),18,0x6B3D1B,true);
         title.x = 58;
         title.y = 10;
         title.width = 170;
         title.height = 28;
         title.autoSize = TextFieldAutoSize.NONE;
         overlay.addChild(title);

         var iconBox:Shape = new Shape();
         iconBox.graphics.beginFill(0xFFF7D4,1);
         iconBox.graphics.lineStyle(2,0xB86E1E,1);
         iconBox.graphics.drawRoundRect(0,0,50,50,6,6);
         iconBox.graphics.endFill();
         overlay.addChild(iconBox);

         loadConfirmIcon(commodityId,overlay);
      }

      private function removePatchedBulkConfirm(panel:DisplayObjectContainer) : void
      {
         for(var i:int = panel.numChildren - 1; i >= 0; i--)
         {
            if(panel.getChildAt(i).name == "$mallModuleBulkConfirm")
            {
               panel.removeChildAt(i);
            }
         }
      }

      private function getCommodityName(commodityId:uint) : String
      {
         for each(var type:Object in _types)
         {
            for each(var item:Object in type.items)
            {
               if(uint(item.commodityId) == commodityId)
               {
                  return String(item.name);
               }
            }
         }
         try
         {
            var commodityConfig:Class = getDefinitionByName("com.mole2.core.config.xml.CommodityXMLConfig") as Class;
            var name:String = String(commodityConfig["getName"](commodityId));
            if(name)
            {
               return name;
            }
         }
         catch(error:Error)
         {
         }
         return String(commodityId);
      }

      private function findConfirmIconInPanel(panel:DisplayObjectContainer) : MovieClip
      {
         if(!panel)
         {
            return null;
         }
         var itemDisplay:DisplayObject = findNamedDisplay(panel,"mc_item");
         var itemContainer:DisplayObjectContainer = itemDisplay as DisplayObjectContainer;
         if(!itemContainer)
         {
            return null;
         }
         return findNamedDisplay(itemContainer,"icon") as MovieClip;
      }

      private function findNamedDisplay(container:DisplayObjectContainer, targetName:String) : DisplayObject
      {
         if(!container)
         {
            return null;
         }
         for(var i:int = 0; i < container.numChildren; i++)
         {
            var child:DisplayObject = container.getChildAt(i);
            if(child.name == targetName)
            {
               return child;
            }
            var childContainer:DisplayObjectContainer = child as DisplayObjectContainer;
            if(childContainer)
            {
               var found:DisplayObject = findNamedDisplay(childContainer,targetName);
               if(found)
               {
                  return found;
               }
            }
         }
         return null;
      }

      private function loadConfirmIcon(commodityId:uint, iconContainer:MovieClip) : void
      {
         var embeddedBytes:ByteArray = createEmbeddedCommodityIconBytes(commodityId);
         if(embeddedBytes)
         {
            loadConfirmIconBytes(commodityId,iconContainer,embeddedBytes);
            return;
         }
         loadNextConfirmIconUrl(commodityId,iconContainer,getCommodityIconUrlCandidates(commodityId));
      }

      private function loadConfirmIconBytes(commodityId:uint, iconContainer:MovieClip, bytes:ByteArray) : void
      {
         try
         {
            var loader:Loader = new Loader();
            var info:LoaderInfo = loader.contentLoaderInfo;
            info.addEventListener(Event.COMPLETE,onConfirmIconLoadComplete);
            info.addEventListener(IOErrorEvent.IO_ERROR,onConfirmIconLoadFailed);
            info.addEventListener(SecurityErrorEvent.SECURITY_ERROR,onConfirmIconLoadFailed);
            _confirmIconCommodityByLoaderInfo[info] = commodityId;
            _confirmIconContainerByLoaderInfo[info] = iconContainer;
            bytes.position = 0;
            loader.loadBytes(bytes,createIconLoaderContext());
         }
         catch(error:Error)
         {
         }
      }

      private function loadNextConfirmIconUrl(commodityId:uint, iconContainer:MovieClip, candidates:Array) : void
      {
         if(!candidates || candidates.length == 0 || !iconContainer)
         {
            return;
         }
         var path:String = String(candidates.shift());
         try
         {
            var loader:Loader = new Loader();
            var info:LoaderInfo = loader.contentLoaderInfo;
            info.addEventListener(Event.COMPLETE,onConfirmIconLoadComplete);
            info.addEventListener(IOErrorEvent.IO_ERROR,onConfirmIconLoadFailed);
            info.addEventListener(SecurityErrorEvent.SECURITY_ERROR,onConfirmIconLoadFailed);
            _confirmIconCommodityByLoaderInfo[info] = commodityId;
            _confirmIconContainerByLoaderInfo[info] = iconContainer;
            _confirmIconCandidatesByLoaderInfo[info] = candidates;
            loader.load(new URLRequest(normalizeResourceUrl(path)),createIconLoaderContext());
         }
         catch(error:Error)
         {
            loadNextConfirmIconUrl(commodityId,iconContainer,candidates);
         }
      }

      private function onConfirmIconLoadComplete(event:Event) : void
      {
         var info:LoaderInfo = event.currentTarget as LoaderInfo;
         if(!info)
         {
            return;
         }
         var iconContainer:MovieClip = _confirmIconContainerByLoaderInfo[info] as MovieClip;
         var loader:Loader = info.loader;
         var commodityId:uint = uint(_confirmIconCommodityByLoaderInfo[info]);
         cleanupConfirmIconLoaderInfo(info);
         if(iconContainer && loader)
         {
            removePatchedConfirmIcons(iconContainer);
            loader.name = "$mallModuleConfirmIcon";
            loader.mouseEnabled = false;
            loader.mouseChildren = false;
            iconContainer.addChild(loader);
            fitIconLoaderInBox(loader,0,4,55,55);
            applyConfirmIconTips(iconContainer,commodityId);
         }
      }

      private function removePatchedConfirmIcons(iconContainer:MovieClip) : void
      {
         for(var i:int = iconContainer.numChildren - 1; i >= 0; i--)
         {
            if(iconContainer.getChildAt(i).name == "$mallModuleConfirmIcon")
            {
               iconContainer.removeChildAt(i);
            }
         }
      }

      private function applyConfirmIconTips(iconContainer:MovieClip, commodityId:uint) : void
      {
         var itemId:uint = resolveCommodityItemId(commodityId);
         if(itemId == 0)
         {
            return;
         }
         try
         {
            var itemTips:Class = getDefinitionByName("com.mole2.core.ui.tips.ItemTipsController") as Class;
            itemTips["removeItemTips"](iconContainer);
            itemTips["setItemTips"](iconContainer,itemId);
         }
         catch(error:Error)
         {
         }
      }

      private function resolveCommodityItemId(commodityId:uint) : uint
      {
         var itemId:uint = uint(_commodityItemIdById[commodityId]);
         if(itemId > 0)
         {
            return itemId;
         }
         try
         {
            var commodityConfig:Class = getDefinitionByName("com.mole2.core.config.xml.CommodityXMLConfig") as Class;
            itemId = uint(commodityConfig["getItemId"](commodityId));
            if(itemId > 0)
            {
               return itemId;
            }
         }
         catch(error:Error)
         {
         }
         return commodityId;
      }

      private function onConfirmIconLoadFailed(event:Event) : void
      {
         var info:LoaderInfo = event.currentTarget as LoaderInfo;
         if(!info)
         {
            return;
         }
         var commodityId:uint = uint(_confirmIconCommodityByLoaderInfo[info]);
         var iconContainer:MovieClip = _confirmIconContainerByLoaderInfo[info] as MovieClip;
         var candidates:Array = _confirmIconCandidatesByLoaderInfo[info] as Array;
         cleanupConfirmIconLoaderInfo(info);
         loadNextConfirmIconUrl(commodityId,iconContainer,candidates);
      }

      private function cleanupConfirmIconLoaderInfo(info:LoaderInfo) : void
      {
         info.removeEventListener(Event.COMPLETE,onConfirmIconLoadComplete);
         info.removeEventListener(IOErrorEvent.IO_ERROR,onConfirmIconLoadFailed);
         info.removeEventListener(SecurityErrorEvent.SECURITY_ERROR,onConfirmIconLoadFailed);
         delete _confirmIconCommodityByLoaderInfo[info];
         delete _confirmIconContainerByLoaderInfo[info];
         delete _confirmIconCandidatesByLoaderInfo[info];
      }

      private function cancelConfirmIconLoads() : void
      {
         for(var key:Object in _confirmIconCommodityByLoaderInfo)
         {
            cleanupConfirmIconLoaderInfo(key as LoaderInfo);
         }
      }

      private function requestMoney() : void
      {
         try
         {
            socketClass().send(CMD_GET_MALL_MONEY);
         }
         catch(error:Error)
         {
         }
      }

      private function onMallMoney(event:Object) : void
      {
         try
         {
            _mallMoney = Number(event.data.money) / 100;
            showRoleMoney(_mallMoney);
         }
         catch(error:Error)
         {
         }
      }

      private function showRoleMoney(money:Number) : void
      {
         if(!_roleSkin)
         {
            return;
         }
         try
         {
            var moneyMc:MovieClip = _roleSkin["mc_money"] as MovieClip;
            if(!moneyMc)
            {
               return;
            }
            for(var i:int = 0; i < 6; i++)
            {
               if(moneyMc["mc_" + i])
               {
                  moneyMc["mc_" + i].visible = true;
               }
            }
            var text:String = money.toString();
            for(var j:int = 0; j < text.length && j < 6; j++)
            {
               var digit:MovieClip = moneyMc["mc_" + j] as MovieClip;
               if(digit)
               {
                  digit.gotoAndStop(text.charAt(j) == "." ? 11 : uint(text.charAt(j)) + 1);
               }
            }
            for(var k:int = text.length; k < 6; k++)
            {
               if(moneyMc["mc_" + k])
               {
                  moneyMc["mc_" + k].visible = false;
               }
            }
         }
         catch(error:Error)
         {
         }
      }

      private function requestItemInfo(commodityId:uint) : void
      {
         if(_infoByCommodity[commodityId])
         {
            refreshVisibleItemInfo(commodityId);
            return;
         }
         if(_pendingByCommodity[commodityId])
         {
            return;
         }
         _pendingByCommodity[commodityId] = true;
         try
         {
            socketClass().send(CMD_GET_MALL_ITEMINFO,commodityId);
         }
         catch(error:Error)
         {
            delete _pendingByCommodity[commodityId];
            _status.text = "Item info failed: " + error.message;
         }
      }

      private function onMallItemInfo(event:Object) : void
      {
         var info:Object = null;
         try
         {
            info = event.data.mallItemInfo;
         }
         catch(error:Error)
         {
            return;
         }
         if(!info)
         {
            return;
         }
         var commodityId:uint = uint(info.commodityId);
         _infoByCommodity[commodityId] = info;
         delete _pendingByCommodity[commodityId];
         refreshVisibleItemInfo(commodityId);
      }

      private function registerSocketListeners() : void
      {
         try
         {
            socketClass().addCmdListener(CMD_GET_MALL_ITEMINFO,onMallItemInfo);
            socketClass().addCmdListener(CMD_GET_MALL_MONEY,onMallMoney);
         }
         catch(error:Error)
         {
            if(_status)
            {
               _status.text = "SocketConnection unavailable";
            }
         }
      }

      private function unregisterSocketListeners() : void
      {
         try
         {
            socketClass().removeCmdListener(CMD_GET_MALL_ITEMINFO,onMallItemInfo);
            socketClass().removeCmdListener(CMD_GET_MALL_MONEY,onMallMoney);
         }
         catch(error:Error)
         {
         }
      }

      private function socketClass() : Object
      {
         return getDefinitionByName("com.mole2.core.net.SocketConnection");
      }

      private function addToClientUiLayer() : void
      {
         try
         {
            var uiLayer:DisplayObjectContainer = getClientUiLayer();
            if(uiLayer && parent != uiLayer)
            {
               uiLayer.addChild(this);
            }
         }
         catch(error:Error)
         {
         }
      }

      private function getClientUiLayer() : DisplayObjectContainer
      {
         try
         {
            var levelManager:Object = getDefinitionByName("com.mole2.core.manager.LevelManager");
            return levelManager["uiLevel"] as DisplayObjectContainer;
         }
         catch(error:Error)
         {
         }
         return null;
      }

      private function closeOriginalBuyPanel() : void
      {
         try
         {
            var confirmPanel:Class = getDefinitionByName("com.mole2.app.ui.panel.SecretConfirmPanel") as Class;
            confirmPanel["destroy"]();
         }
         catch(error:Error)
         {
         }
      }

      private function loadExternalMallXml() : void
      {
         var url:String = "res/config/mallmodule.xml";
         try
         {
            var clientConfig:Object = getDefinitionByName("com.mole2.core.config.ClientConfig");
            if(clientConfig && clientConfig["appConfig"] != null)
            {
               url = String(clientConfig["appConfig"]) + "mallmodule.xml";
            }
         }
         catch(error:Error)
         {
         }

         try
         {
            var loader:URLLoader = new URLLoader();
            loader.addEventListener(Event.COMPLETE,onMallXmlLoaded);
            loader.addEventListener(IOErrorEvent.IO_ERROR,onMallXmlFailed);
            loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR,onMallXmlFailed);
            loader.load(new URLRequest(url));
         }
         catch(error2:Error)
         {
         }
      }

      private function onMallXmlLoaded(event:Event) : void
      {
         try
         {
            parseMallXml(new XML(URLLoader(event.currentTarget).data));
            _page = 0;
            _currentKind = _types.length > 0 ? uint(_types[0].kind) : 0;
            if(_panel)
            {
               bindKindButtons();
               drawPage();
            }
         }
         catch(error:Error)
         {
         }
      }

      private function onMallXmlFailed(event:Event) : void
      {
      }

      private function parseMallXml(xml:XML) : void
      {
         var parsed:Array = [];
         for each(var typeXml:XML in xml.descendants("type"))
         {
            var type:Object = {
               kind:uint(typeXml.@kind),
               name:String(typeXml.@name) || ("Kind " + String(typeXml.@kind)),
               items:[]
            };
            for each(var itemXml:XML in typeXml.child("Mall"))
            {
               if(itemXml.@MerchandiseID != undefined && uint(itemXml.@NoSale) != 1)
               {
                  type.items.push({
                     commodityId:uint(itemXml.@MerchandiseID),
                     itemType:uint(itemXml.@type),
                     name:String(itemXml.@Name1) || ("Commodity " + String(itemXml.@MerchandiseID))
                  });
               }
            }
            parsed.push(type);
         }
         if(parsed.length > 0)
         {
            _types = parsed;
            _currentKind = uint(_types[0].kind);
            _currentSubType = 0;
         }
      }

      private function currentItems() : Array
      {
         for each(var type:Object in _types)
         {
            if(uint(type.kind) == _currentKind)
            {
               var list:Array = type.items as Array;
               if(_currentSubType == 0 || !(_currentKind == 2 || _currentKind == 3))
               {
                  return list;
               }

               var filtered:Array = [];
               for each(var item:Object in list)
               {
                  if(uint(item.itemType) == _currentSubType)
                  {
                     filtered.push(item);
                  }
               }
               return filtered;
            }
         }
         return [];
      }

      private function defaultMallXml() : XML
      {
         return <Malls>
            <type name="Recommended" kind="0">
               <Mall ID="1" type="13" MerchandiseID="410148" Name1="Commodity 410148"/>
               <Mall ID="2" type="13" MerchandiseID="410150" Name1="Commodity 410150"/>
               <Mall ID="3" type="13" MerchandiseID="410136" Name1="Commodity 410136"/>
               <Mall ID="4" type="13" MerchandiseID="410087" Name1="Commodity 410087"/>
               <Mall ID="5" type="13" MerchandiseID="410107" Name1="Commodity 410107"/>
               <Mall ID="6" type="13" MerchandiseID="410106" Name1="Commodity 410106"/>
               <Mall ID="7" type="1" MerchandiseID="410101" Name1="Commodity 410101"/>
               <Mall ID="8" type="2" MerchandiseID="410102" Name1="Commodity 410102"/>
               <Mall ID="9" type="3" MerchandiseID="410103" Name1="Commodity 410103"/>
               <Mall ID="10" type="4" MerchandiseID="410104" Name1="Commodity 410104"/>
               <Mall ID="11" type="6" MerchandiseID="410105" Name1="Commodity 410105"/>
               <Mall ID="12" type="13" MerchandiseID="410109" Name1="Commodity 410109"/>
            </type>
            <type name="Hot" kind="1">
               <Mall ID="101" type="1" MerchandiseID="410101" Name1="Commodity 410101"/>
               <Mall ID="102" type="2" MerchandiseID="410102" Name1="Commodity 410102"/>
               <Mall ID="103" type="3" MerchandiseID="410103" Name1="Commodity 410103"/>
               <Mall ID="104" type="4" MerchandiseID="410104" Name1="Commodity 410104"/>
               <Mall ID="105" type="6" MerchandiseID="410105" Name1="Commodity 410105"/>
               <Mall ID="106" type="13" MerchandiseID="410109" Name1="Commodity 410109"/>
               <Mall ID="107" type="13" MerchandiseID="410148" Name1="Commodity 410148"/>
               <Mall ID="108" type="13" MerchandiseID="410150" Name1="Commodity 410150"/>
               <Mall ID="109" type="13" MerchandiseID="410136" Name1="Commodity 410136"/>
               <Mall ID="110" type="13" MerchandiseID="410087" Name1="Commodity 410087"/>
               <Mall ID="111" type="13" MerchandiseID="410107" Name1="Commodity 410107"/>
               <Mall ID="112" type="13" MerchandiseID="410106" Name1="Commodity 410106"/>
            </type>
         </Malls>;
      }

      private function label(text:String, size:int, color:uint, bold:Boolean) : TextField
      {
         var field:TextField = new TextField();
         field.defaultTextFormat = new TextFormat("_sans",size,color,bold);
         field.text = text;
         field.selectable = false;
         field.autoSize = TextFieldAutoSize.LEFT;
         return field;
      }

      private function button(text:String, width:int, height:int, color:uint) : Sprite
      {
         var s:Sprite = new Sprite();
         s.buttonMode = true;
         s.mouseChildren = false;
         s.graphics.beginFill(color,1);
         s.graphics.drawRoundRect(0,0,width,height,6,6);
         s.graphics.endFill();
         var t:TextField = label(text,13,0xFFFFFF,true);
         t.width = width;
         t.height = height;
         t.autoSize = TextFieldAutoSize.NONE;
         t.y = 5;
         t.defaultTextFormat = new TextFormat("_sans",13,0xFFFFFF,true,null,null,null,null,"center");
         t.text = text;
         s.addChild(t);
         return s;
      }

      private function removeChildrenSafe(container:Sprite) : void
      {
         if(!container)
         {
            return;
         }
         while(container.numChildren > 0)
         {
            container.removeChildAt(container.numChildren - 1);
         }
      }
   }
}
