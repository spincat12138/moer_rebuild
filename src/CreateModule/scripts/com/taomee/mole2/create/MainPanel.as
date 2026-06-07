package com.taomee.mole2.create
{
   import com.taomee.mole2.create.comp.NpcGuideBox;
   import com.taomee.mole2.create.ui.*;
   import flash.display.DisplayObject;
   import flash.display.MovieClip;
   import flash.display.Sprite;
   import flash.events.Event;
   import org.taomee.resouceManager.ResourceManager;
   import org.taomee.utils.DisplayUtil;
   
   public class MainPanel extends Sprite
   {
      
      public static const dialogArray:Array = ["    请原谅我冒失的邀请，将你带到离家这么遥远的地方……$$    这里是距离摩尔庄园时代一千三百七十五年零二十一天前的地方——普通生命无法跨越的距离……$$    但是可以操控时间力量的神就不同了，我是^_^时之女神^_^——贝尔丹蒂。$$请问我该怎么称呼你呢？","2#为了维护时代的安定，大陆上成立了各种职业协会。$$\r2#未来勇士啊！你想成为哪种职业的勇士呢？","\r对这样崭新的自己还满意吗？","有了女神的祝福、自然的力量和自己的意志，我就放心了。\r那么【name】，再见了……"];
      
      private var dialogIndex:uint = 0;
      
      private var stepClsArray:Array = [];
      
      private var _currentStep:BaseCreateStep;
      
      private var _npcGuideBox:NpcGuideBox;
      
      private var _lightMC:MovieClip;
      
      private var _curStepIdx:uint;
      
      private var _curIsRest:Boolean;
      
      public function MainPanel()
      {
         super();
         this._lightMC = new $light_mc();
         this._lightMC.mouseChildren = this._lightMC.mouseEnabled = false;
         ResourceManager.getResource("res/create/createGuideNpc.swf",this.onLoadHandler,"$npc_box");
      }
      
      private function onLoadHandler(dis:DisplayObject) : void
      {
         addChild(this._npcGuideBox = new NpcGuideBox(dis as MovieClip,this._lightMC));
         this.stepClsArray.push(Step1,Step3,Step3,Step3,Step5,Step6);
         var dialogStr:String = dialogArray[this.dialogIndex];
         CreateDataManager.addEventListener(CreateDataManager.NEXT_STEP,this.onNextStep);
         CreateDataManager.addEventListener(CreateDataManager.EVENT_STEPCREATE_COMPETE,this.onCreateCompleteHandler);
         this.gotoStep(0);
         this._curStepIdx = 0;
      }
      
      private function onNextStep(event:CreateEvent) : void
      {
         var stepIdx:uint = event.step == -1 ? uint(this._curStepIdx + 1) : uint(event.step);
         if(this._curIsRest)
         {
            stepIdx = this.stepClsArray.length - 2;
            this.gotoStep(stepIdx,event.isReset);
            this._curIsRest = false;
         }
         else
         {
            this.gotoStep(stepIdx,event.isReset);
         }
      }
      
      private function onCreateCompleteHandler(event:Event) : void
      {
         dispatchEvent(new Event(Event.CLOSE));
      }
      
      private function gotoStep(stepIdx:uint, isRest:Boolean = false) : void
      {
         if(stepIdx >= this.stepClsArray.length)
         {
            return;
         }
         if(Boolean(this._currentStep))
         {
            this._currentStep.destory();
            DisplayUtil.removeForParent(this._currentStep);
         }
         this._npcGuideBox.reset();
         var dailContent:String = this.getDialogContent(stepIdx);
         this._currentStep = this.createStepInst(this.stepClsArray[stepIdx],stepIdx);
         this._currentStep.isReset = isRest;
         this._curStepIdx = stepIdx;
         this._currentStep.show(this,dailContent);
         this._curIsRest = isRest;
      }
      
      private function createStepInst(stepCls:Class, stepIdx:uint) : BaseCreateStep
      {
         if(stepCls == Step3)
         {
            if(stepIdx == 1)
            {
               Step3.createMode = Step3.MODE_COLOR;
            }
            else if(stepIdx == 3)
            {
               Step3.createMode = Step3.MODE_STONE;
            }
            else
            {
               Step3.createMode = Step3.MODE_CAREER;
            }
         }
         var baseStep:BaseCreateStep = new stepCls(this._npcGuideBox);
         baseStep.lightMC = this._lightMC;
         return baseStep;
      }
      
      private function getDialogContent(stepIdx:uint) : String
      {
         if(stepIdx == 1 || stepIdx == 3)
         {
            return "";
         }
         if(stepIdx == 2)
         {
            return dialogArray[1];
         }
         if(stepIdx == 4)
         {
            return dialogArray[2];
         }
         if(stepIdx == 5)
         {
            return dialogArray[3];
         }
         return dialogArray[0];
      }
      
      public function destroy() : void
      {
         if(Boolean(this._currentStep))
         {
            this._currentStep.destory();
            DisplayUtil.removeForParent(this._currentStep);
         }
         CreateDataManager.removeEventListener(CreateDataManager.EVENT_STEPCREATE_COMPETE,this.onCreateCompleteHandler);
         CreateDataManager.removeEventListener(CreateDataManager.NEXT_STEP,this.onNextStep);
         this._npcGuideBox.destroy();
         this._npcGuideBox = null;
         DisplayUtil.removeForParent(this._lightMC,true);
      }
   }
}

