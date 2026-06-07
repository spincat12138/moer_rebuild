package com.taomee.mole2.create.ui
{
   import com.greensock.TweenLite;
   import com.mole2.core.skeleton.MoleStandShowSkeleton;
   import com.mole2.core.ui.MouseSoundEffectManager;
   import com.mole2.core.utils.DisplayObjTools;
   import com.taomee.mole2.create.CreateDataManager;
   import com.taomee.mole2.create.comp.NpcGuideBox;
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.InteractiveObject;
   import flash.display.MovieClip;
   import flash.display.SimpleButton;
   import flash.display.Sprite;
   import flash.events.Event;
   import flash.events.MouseEvent;
   import flash.geom.Rectangle;
   import org.taomee.ds.HashMap;
   import org.taomee.resouceManager.ResourceManager;
   import org.taomee.utils.DisplayUtil;
   
   public class Step3 extends BaseCreateStep
   {
      
      public static const PROF_MAX_COUNT:uint = 4;
      
      public static const MODE_COLOR:uint = 1;
      
      public static const MODE_CAREER:uint = 2;
      
      public static const MODE_STONE:uint = 3;
      
      public static var createMode:uint = MODE_CAREER;
      
      private static const COLOR_ARRAY:Array = [10053171,3381708,8931498,16087186,6533199,16737792];
      
      private static const STONE_ID_ARRAY:Array = [120003,120002,120001,120004];
      
      private static const CREATE_AREA_WIDTH:uint = 960;
      
      private static const CREATE_AREA_HEIGHT:uint = 560;
      
      private static const SIMPLE_STEP_OFFSET_X:int = -70;
      
      private static const SIMPLE_STEP_OFFSET_Y:int = -45;
      
      private static const COLOR_MOLE_OFFSET_X:int = -30;
      
      private static const COLOR_MOLE_OFFSET_Y:int = -74;
      
      private var _mainUI:Sprite;
      
      private var _proMCMap:HashMap;
      
      private var _carrerSelectMC:MovieClip;
      
      private var _carrerShowMC:MovieClip;
      
      private var _carrerMC:MovieClip;
      
      private var _okBtn:SimpleButton;
      
      private var _reTryBtn:SimpleButton;
      
      private var _container:DisplayObjectContainer;
      
      private var _dailContent:String;
      
      private var _cur_selected_carrerID:uint;
      
      private var _isShow:Boolean;
      
      private var _mode:uint;
      
      private var _simpleStepMC:MovieClip;
      
      private var _moleShower:MoleStandShowSkeleton;
      
      private var _ballMC:MovieClip;
      
      private var _selectButtons:Array = [];
      
      public function Step3(npcBox:NpcGuideBox)
      {
         super(npcBox);
         this._mode = createMode;
         if(this._mode == MODE_COLOR)
         {
            ResourceManager.getResource("res/create/step2.swf",this.onLoadColorHandler,"$step_2");
         }
         else if(this._mode == MODE_STONE)
         {
            ResourceManager.getResource("res/create/step4.swf",this.onLoadStoneHandler,"$step_4");
         }
         else
         {
            ResourceManager.getResourceList("res/create/step3.swf",this.onLoadHandler,["$selecteCarrerMC","$carrerShowerMC"]);
         }
      }
      
      private function onLoadHandler(disArr:Array) : void
      {
         var id:uint = 0;
         var proMc:InteractiveObject = null;
         this._carrerSelectMC = disArr[0] as MovieClip;
         this._carrerShowMC = disArr[1] as MovieClip;
         this._carrerMC = this._carrerShowMC["MC_prof"];
         this._okBtn = this._carrerShowMC["okBtn"];
         this._reTryBtn = this._carrerShowMC["retryBtn"];
         this._proMCMap = new HashMap(true);
         var profArr:Array = CreateDataManager.CARRERR_ID_ARRAY;
         for each(id in profArr)
         {
            proMc = this._carrerSelectMC["MC_pro_" + id];
            if(Boolean(proMc))
            {
               this._proMCMap.add(proMc,id);
               proMc.addEventListener(MouseEvent.CLICK,this.onClickProMcHandler);
               proMc.addEventListener(MouseEvent.MOUSE_OUT,this.onRollProMcHandler);
               proMc.addEventListener(MouseEvent.MOUSE_OVER,this.onRollProMcHandler);
               MouseSoundEffectManager.addMouseSoundEffect(proMc,9);
               if(proMc is MovieClip)
               {
                  (proMc as MovieClip).gotoAndStop(1);
                  (proMc as MovieClip).buttonMode = true;
               }
            }
         }
         this._okBtn.addEventListener(MouseEvent.CLICK,this.onOkhandler);
         this._reTryBtn.addEventListener(MouseEvent.CLICK,this.onReTryhandler);
         if(this._isShow)
         {
            this.show(this._container,this._dailContent);
         }
         MouseSoundEffectManager.addMouseSoundEffect(this._okBtn,9);
         MouseSoundEffectManager.addMouseSoundEffect(this._reTryBtn,9);
      }
      
      override public function show(container:DisplayObjectContainer, dailContent:String) : void
      {
         if(this._mode == MODE_COLOR || this._mode == MODE_STONE)
         {
            this.showSimpleStep(container,dailContent);
            return;
         }
         _npcBox.visible = true;
         this._container = container;
         this._dailContent = dailContent;
         this._isShow = true;
         if(!this._carrerSelectMC)
         {
            return;
         }
         _npcBox.addEventListener(NpcGuideBox.EVENT_SPEAK_OVER,this.onNpcSpeakOverHandler);
         if(_isRestStep)
         {
            _npcBox.showLastDialog(dailContent);
         }
         else
         {
            _npcBox.showDialog(dailContent);
         }
         this._isShow = false;
      }
      
      private function onNpcSpeakOverHandler(e:Event) : void
      {
         var owner:Step3;
         _npcBox.removeEventListener(NpcGuideBox.EVENT_SPEAK_OVER,this.onNpcSpeakOverHandler);
         owner = this;
         TweenLite.to(_npcBox,1,{
            "x":50,
            "y":-80,
            "scaleX":0.8,
            "scaleY":0.8,
            "onComplete":function():void
            {
               showSelectCarrerPage();
            }
         });
      }
      
      private function onLoadColorHandler(dis:DisplayObject) : void
      {
         var i:uint = 0;
         var btn:InteractiveObject = null;
         var rect:Rectangle = null;
         addChild(this._simpleStepMC = dis as MovieClip);
         this._okBtn = this._simpleStepMC["okBtn"];
         this._reTryBtn = this._simpleStepMC["retryBtn"];
         this._okBtn.addEventListener(MouseEvent.CLICK,this.onSimpleOkHandler);
         this._reTryBtn.addEventListener(MouseEvent.CLICK,this.onColorRetryHandler);
         MouseSoundEffectManager.addMouseSoundEffect(this._okBtn,9);
         MouseSoundEffectManager.addMouseSoundEffect(this._reTryBtn,9);
         i = 0;
         while(i < COLOR_ARRAY.length)
         {
            btn = this._simpleStepMC["btn_" + i] as InteractiveObject;
            if(Boolean(btn))
            {
               this._selectButtons[i] = btn;
               btn.addEventListener(MouseEvent.CLICK,this.onColorHandler);
               MouseSoundEffectManager.addMouseSoundEffect(btn,9);
               if(btn is MovieClip)
               {
                  (btn as MovieClip).buttonMode = true;
               }
            }
            i++;
         }
         this._moleShower = new MoleStandShowSkeleton();
         rect = this._moleShower.skeletonMC.getBounds(this._moleShower.skeletonMC);
         this._moleShower.skeletonMC.x = -rect.x * 0.7 + this._simpleStepMC["moleMC"].x + COLOR_MOLE_OFFSET_X;
         this._moleShower.skeletonMC.y = -rect.y * 0.7 + this._simpleStepMC["moleMC"].y + COLOR_MOLE_OFFSET_Y;
         this._moleShower.skeletonMC.scaleX = this._moleShower.skeletonMC.scaleY = 0.7;
         this._simpleStepMC.addChild(this._moleShower.skeletonMC);
         DisplayUtil.removeForParent(this._simpleStepMC["moleMC"]);
         this.selectColorByIndex(this.getColorIndex(CreateDataManager.color));
         if(this._isShow)
         {
            this.showSimpleStep(this._container,this._dailContent);
         }
      }
      
      private function onLoadStoneHandler(dis:DisplayObject) : void
      {
         var i:uint = 0;
         var btn:InteractiveObject = null;
         addChild(this._simpleStepMC = dis as MovieClip);
         this._okBtn = this._simpleStepMC["okBtn"];
         this._reTryBtn = this._simpleStepMC["retryBtn"];
         this._ballMC = this._simpleStepMC["ballMC"];
         this._okBtn.addEventListener(MouseEvent.CLICK,this.onSimpleOkHandler);
         this._reTryBtn.addEventListener(MouseEvent.CLICK,this.onStoneRetryHandler);
         MouseSoundEffectManager.addMouseSoundEffect(this._okBtn,9);
         MouseSoundEffectManager.addMouseSoundEffect(this._reTryBtn,9);
         i = 0;
         while(i < STONE_ID_ARRAY.length)
         {
            btn = this._simpleStepMC["btn_" + i] as InteractiveObject;
            if(Boolean(btn))
            {
               this._selectButtons[i] = btn;
               btn.addEventListener(MouseEvent.CLICK,this.onStoneHandler);
               MouseSoundEffectManager.addMouseSoundEffect(btn,9);
               if(btn is MovieClip)
               {
                  (btn as MovieClip).buttonMode = true;
               }
            }
            i++;
         }
         this.selectStoneByIndex(this.getStoneIndex(CreateDataManager.stoneID));
         if(this._isShow)
         {
            this.showSimpleStep(this._container,this._dailContent);
         }
      }
      
      private function showSimpleStep(container:DisplayObjectContainer, dailContent:String) : void
      {
         this._container = container;
         this._dailContent = dailContent;
         this._isShow = true;
         if(!this._simpleStepMC)
         {
            return;
         }
         if(dailContent != "")
         {
            _npcBox.addEventListener(NpcGuideBox.EVENT_SPEAK_OVER,this.onSimpleNpcSpeakOverHandler);
            if(_isRestStep)
            {
               _npcBox.showLastDialog(dailContent);
            }
            else
            {
               _npcBox.showDialog(dailContent);
            }
         }
         else
         {
            this.showSimpleStepPage();
         }
         this._isShow = false;
      }
      
      private function onSimpleNpcSpeakOverHandler(e:Event) : void
      {
         _npcBox.removeEventListener(NpcGuideBox.EVENT_SPEAK_OVER,this.onSimpleNpcSpeakOverHandler);
         this.showSimpleStepPage();
      }
      
      private function showSimpleStepPage() : void
      {
         _npcBox.visible = false;
         this.centerSimpleStepPage();
         this._container.addChild(this);
      }
      
      private function centerSimpleStepPage() : void
      {
         var bounds:Rectangle = this.getBounds(this);
         this.x = (CREATE_AREA_WIDTH - bounds.width) / 2 - bounds.x + SIMPLE_STEP_OFFSET_X;
         this.y = (CREATE_AREA_HEIGHT - bounds.height) / 2 - bounds.y + SIMPLE_STEP_OFFSET_Y;
      }
      
      private function onColorHandler(event:MouseEvent) : void
      {
         var idx:int = this._selectButtons.indexOf(event.currentTarget);
         if(idx >= 0)
         {
            this.selectColorByIndex(uint(idx));
         }
      }
      
      private function selectColorByIndex(idx:uint) : void
      {
         var i:uint = 0;
         var btn:MovieClip = null;
         if(idx >= COLOR_ARRAY.length)
         {
            idx = 0;
         }
         CreateDataManager.color = COLOR_ARRAY[idx];
         if(Boolean(this._moleShower))
         {
            this._moleShower.changeColor(CreateDataManager.color);
         }
         i = 0;
         while(i < this._selectButtons.length)
         {
            btn = this._selectButtons[i] as MovieClip;
            if(Boolean(btn))
            {
               btn.gotoAndStop(i == idx ? 2 : 1);
            }
            i++;
         }
      }
      
      private function getColorIndex(color:uint) : uint
      {
         var idx:int = COLOR_ARRAY.indexOf(color);
         return idx >= 0 ? uint(idx) : 0;
      }
      
      private function onColorRetryHandler(event:MouseEvent) : void
      {
         this.selectColorByIndex(uint(Math.random() * COLOR_ARRAY.length));
      }
      
      private function onStoneHandler(event:MouseEvent) : void
      {
         var idx:int = this._selectButtons.indexOf(event.currentTarget);
         if(idx >= 0)
         {
            this.selectStoneByIndex(uint(idx));
         }
      }
      
      private function selectStoneByIndex(idx:uint) : void
      {
         var i:uint = 0;
         var btn:MovieClip = null;
         if(idx >= STONE_ID_ARRAY.length)
         {
            idx = 0;
         }
         CreateDataManager.stoneID = STONE_ID_ARRAY[idx];
         if(Boolean(this._ballMC) && this._ballMC.totalFrames >= idx + 1)
         {
            this._ballMC.gotoAndStop(idx + 1);
         }
         i = 0;
         while(i < this._selectButtons.length)
         {
            btn = this._selectButtons[i] as MovieClip;
            if(Boolean(btn))
            {
               btn.gotoAndStop(i == idx ? 2 : 1);
            }
            i++;
         }
      }
      
      private function getStoneIndex(stoneID:uint) : uint
      {
         var idx:int = STONE_ID_ARRAY.indexOf(stoneID);
         return idx >= 0 ? uint(idx) : 0;
      }
      
      private function onStoneRetryHandler(event:MouseEvent) : void
      {
         this.selectStoneByIndex(uint(Math.random() * STONE_ID_ARRAY.length));
      }
      
      private function onSimpleOkHandler(event:MouseEvent) : void
      {
         CreateDataManager.nextStep();
      }
      
      private function showSelectCarrerPage(shoLastInfo:Boolean = false) : void
      {
         if(shoLastInfo)
         {
            _npcBox.showLastDialog(this._dailContent);
         }
         DisplayUtil.removeForParent(this._carrerShowMC,false);
         DisplayUtil.removeForParent(_lightMC,false);
         DisplayUtil.stopAllMovieClip(_lightMC);
         this._carrerSelectMC.alpha = 0;
         this._container.addChild(this._carrerSelectMC);
         TweenLite.to(this._carrerSelectMC,0.5,{
            "alpha":1,
            "onComplete":function():void
            {
            }
         });
         TweenLite.to(this._carrerSelectMC["MC_BG"],0.5,{"alpha":1});
         DisplayObjTools.moveDisFromContainer(this._carrerSelectMC["MC_BG"],this._container,0);
      }
      
      private function showCarrerDescPage(carrerID:uint) : void
      {
         var frameIdx:uint = 0;
         var idx:int = CreateDataManager.CARRERR_ID_ARRAY.indexOf(carrerID);
         if(idx >= 0)
         {
            DisplayObjTools.moveDisFromContainer(this._carrerSelectMC["MC_BG"],this._carrerSelectMC,0);
            this._cur_selected_carrerID = carrerID;
            DisplayUtil.removeForParent(this._carrerSelectMC,false);
            this._container.addChild(this._carrerShowMC);
            frameIdx = uint(CreateDataManager.CARRER_FRAMEID_ARRAY[idx]);
            this.palySubMovieClip(this._carrerMC,frameIdx,20);
            _lightMC.x = 430;
            _lightMC.y = 491;
            this._carrerShowMC.addChild(_lightMC);
            DisplayUtil.playAllMovieClip(_lightMC);
            this._carrerShowMC.alpha = 0;
            TweenLite.to(this._carrerShowMC,0.5,{"alpha":1});
            _npcBox.showDialog(CreateDataManager.CARRER_SINGTURE_ARRAY[idx]);
         }
      }
      
      private function stopSubMCImmediately(mc:MovieClip) : void
      {
         mc.gotoAndStop(mc.currentFrame);
         var subMc:MovieClip = null;
         var i:uint = 0;
         while(i < mc.numChildren)
         {
            subMc = mc.getChildAt(i) as MovieClip;
            if(Boolean(subMc) && subMc.totalFrames > 2)
            {
               subMc.addFrameScript(subMc.totalFrames - 1,null);
            }
            i++;
         }
      }
      
      private function palySubMovieClip(mc:MovieClip, frameID:uint, count:uint) : void
      {
         var onPayFrameMC:Function = function():void
         {
            var i:uint;
            var subMc:MovieClip = null;
            var cnt:uint = 0;
            mc.addFrameScript(Math.max(0,frameID - 1),null);
            subMc = null;
            i = 0;
            while(i < mc.numChildren)
            {
               subMc = mc.getChildAt(i) as MovieClip;
               if(Boolean(subMc) && subMc.totalFrames > 2)
               {
                  break;
               }
               i++;
            }
            if(!subMc)
            {
               return;
            }
            cnt = 0;
            subMc.addFrameScript(subMc.totalFrames - 1,null);
            subMc.addFrameScript(subMc.totalFrames - 1,function():void
            {
               ++cnt;
               if(cnt >= count)
               {
                  subMc.addFrameScript(subMc.totalFrames - 1,null);
                  DisplayUtil.stopAllMovieClip(subMc);
               }
            });
            DisplayUtil.playAllMovieClip(subMc);
         };
         if(mc.currentFrame == frameID)
         {
            mc.addFrameScript(Math.max(0,frameID - 1),null);
            onPayFrameMC();
         }
         else
         {
            mc.addFrameScript(Math.max(0,frameID - 1),onPayFrameMC);
            mc.gotoAndStop(frameID);
         }
      }
      
      private function onClickProMcHandler(e:MouseEvent) : void
      {
         var targetBtn:MovieClip = e.currentTarget as MovieClip;
         var carrerID:uint = uint(this._proMCMap.getValue(e.currentTarget));
         this.showCarrerDescPage(carrerID);
         if(Boolean(targetBtn))
         {
            targetBtn.gotoAndStop(1);
         }
      }
      
      private function onRollProMcHandler(e:MouseEvent) : void
      {
         var targetBtn:MovieClip = e.currentTarget as MovieClip;
         if(Boolean(targetBtn))
         {
            if(e.type == MouseEvent.MOUSE_OVER)
            {
               targetBtn.gotoAndStop(2);
            }
            else
            {
               targetBtn.gotoAndStop(1);
            }
         }
      }
      
      private function onOkhandler(e:MouseEvent) : void
      {
         CreateDataManager.carrerID = this._cur_selected_carrerID;
         CreateDataManager.nextStep();
      }
      
      private function onReTryhandler(e:MouseEvent) : void
      {
         this.stopSubMCImmediately(this._carrerMC);
         this.showSelectCarrerPage();
      }
      
      override public function destory() : void
      {
         var proMc:InteractiveObject = null;
         if(this._mode == MODE_COLOR || this._mode == MODE_STONE)
         {
            this.destorySimpleStep();
            return;
         }
         MouseSoundEffectManager.removeMouseSoundEffect(this._okBtn);
         MouseSoundEffectManager.removeMouseSoundEffect(this._reTryBtn);
         this._isShow = false;
         ResourceManager.cancel("res/create/step3.swf",this.onLoadHandler);
         this._dailContent = null;
         DisplayUtil.removeForParent(this._carrerSelectMC);
         DisplayUtil.removeForParent(this._carrerShowMC);
         var proMCList:Array = this._proMCMap.getKeys();
         for each(proMc in proMCList)
         {
            proMc.removeEventListener(MouseEvent.CLICK,this.onClickProMcHandler);
            proMc.removeEventListener(MouseEvent.MOUSE_OUT,this.onRollProMcHandler);
            proMc.removeEventListener(MouseEvent.MOUSE_OVER,this.onRollProMcHandler);
            MouseSoundEffectManager.removeMouseSoundEffect(proMc);
         }
         this._okBtn.removeEventListener(MouseEvent.CLICK,this.onOkhandler);
         this._reTryBtn.removeEventListener(MouseEvent.CLICK,this.onReTryhandler);
         super.destory();
         this._okBtn = null;
         this._reTryBtn = null;
         this._okBtn = null;
         this._okBtn = null;
         this._proMCMap.clear();
         this._proMCMap = null;
         this._carrerSelectMC = null;
         this._carrerShowMC = null;
         this._carrerMC = null;
         this._container = null;
         this._cur_selected_carrerID = NaN;
      }
      
      private function destorySimpleStep() : void
      {
         var btn:InteractiveObject = null;
         if(this._mode == MODE_COLOR)
         {
            ResourceManager.cancel("res/create/step2.swf",this.onLoadColorHandler);
         }
         else
         {
            ResourceManager.cancel("res/create/step4.swf",this.onLoadStoneHandler);
         }
         _npcBox.removeEventListener(NpcGuideBox.EVENT_SPEAK_OVER,this.onSimpleNpcSpeakOverHandler);
         MouseSoundEffectManager.removeMouseSoundEffect(this._okBtn);
         MouseSoundEffectManager.removeMouseSoundEffect(this._reTryBtn);
         if(Boolean(this._okBtn))
         {
            this._okBtn.removeEventListener(MouseEvent.CLICK,this.onSimpleOkHandler);
         }
         if(Boolean(this._reTryBtn))
         {
            this._reTryBtn.removeEventListener(MouseEvent.CLICK,this.onColorRetryHandler);
            this._reTryBtn.removeEventListener(MouseEvent.CLICK,this.onStoneRetryHandler);
         }
         for each(btn in this._selectButtons)
         {
            if(Boolean(btn))
            {
               btn.removeEventListener(MouseEvent.CLICK,this.onColorHandler);
               btn.removeEventListener(MouseEvent.CLICK,this.onStoneHandler);
               MouseSoundEffectManager.removeMouseSoundEffect(btn);
            }
         }
         DisplayUtil.removeForParent(this);
         _npcBox.visible = true;
         this._selectButtons = null;
         this._simpleStepMC = null;
         this._moleShower = null;
         this._ballMC = null;
         this._okBtn = null;
         this._reTryBtn = null;
         this._container = null;
         this._dailContent = null;
         this._isShow = false;
         super.destory();
      }
   }
}

