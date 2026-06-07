package com.taomee.mole2.create.ui
{
   import com.mole2.core.manager.MainManager;
   import com.mole2.core.net.CommandID;
   import com.mole2.core.net.SocketConnection;
   import com.mole2.core.skeleton.MoleStandShowSkeleton;
   import com.mole2.core.ui.MouseSoundEffectManager;
   import com.mole2.core.utils.ProtocolAnalyzer;
   import com.mole2.core.utils.Utils;
   import com.taomee.mole2.create.CreateDataManager;
   import com.taomee.mole2.create.CreateEvent;
   import com.taomee.mole2.create.comp.NpcGuideBox;
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.InteractiveObject;
   import flash.display.MovieClip;
   import flash.display.SimpleButton;
   import flash.events.MouseEvent;
   import flash.geom.Rectangle;
   import flash.utils.ByteArray;
   import org.taomee.net.events.SocketEvent;
   import org.taomee.resouceManager.ResourceManager;
   import org.taomee.utils.ArrayUtil;
   import org.taomee.utils.DisplayUtil;
   
   public class Step5 extends BaseCreateStep
   {
      
      private var mc:MovieClip;
      
      private var reNameBtn:SimpleButton;
      
      private var reValuBtn:SimpleButton;
      
      private var reColorBtn:SimpleButton;
      
      private var reBallBtn:SimpleButton;
      
      private var _okBtn:InteractiveObject;
      
      private var _moleShower:MoleStandShowSkeleton;
      
      private var _currentEquipList:Array;
      
      private var _careerMC:MovieClip;
      
      public function Step5(npcBox:NpcGuideBox)
      {
         super(npcBox);
         ResourceManager.getResource("res/create/step5.swf",this.onLoadHandler,"$step_5");
      }
      
      private function onLoadHandler(dis:DisplayObject) : void
      {
         addChild(this.mc = dis as MovieClip);
         this.mc.x = 195 + 153;
         this.mc.y = 145 + 2;
         this._okBtn = this.mc["okBtn"];
         this._okBtn.addEventListener(MouseEvent.CLICK,this.okHandler);
         this._moleShower = new MoleStandShowSkeleton();
         var rect:Rectangle = this._moleShower.skeletonMC.getBounds(this._moleShower.skeletonMC);
         this._moleShower.skeletonMC.x = -rect.x * 0.7 + this.mc["moleMC"].x;
         this._moleShower.skeletonMC.y = -rect.y * 0.7 + this.mc["moleMC"].y;
         this._moleShower.skeletonMC.scaleX = this._moleShower.skeletonMC.scaleY = 0.7;
         this.mc.addChild(this._moleShower.skeletonMC);
         DisplayUtil.removeForParent(this.mc["moleMC"]);
         this.setup();
         MouseSoundEffectManager.addMouseSoundEffect(this._okBtn,9);
      }
      
      override public function show(container:DisplayObjectContainer, dailContent:String) : void
      {
         _npcBox.visible = true;
         _npcBox.showDialog(dailContent);
         _npcBox.x = 50;
         _npcBox.y = -80;
         _npcBox.scaleX = 0.8;
         _npcBox.scaleY = 0.8;
         container.addChild(this);
      }
      
      private function okHandler(event:MouseEvent) : void
      {
         this._okBtn.mouseEnabled = false;
         SocketConnection.addCmdListener(CommandID.INIT_USER_INFO,this.onInitUserInfo);
         var args:Array = [CreateDataManager.color,CreateDataManager.stoneID];
         args.push(Utils.writeFixLenBytes(CreateDataManager.name,16));
         args.push(CreateDataManager.carrerID);
         trace("[Args:] " + args);
         SocketConnection.mainSocket.send(CommandID.INIT_USER_INFO,args);
      }
      
      private function writeShortUintList(intArr:Array) : ByteArray
      {
         var by:ByteArray = new ByteArray();
         var i:uint = 0;
         while(i < intArr.length)
         {
            by.writeShort(intArr[i]);
            i++;
         }
         return by;
      }
      
      private function setup() : void
      {
         this.mc["nameTxt"].text = CreateDataManager.name;
         var newEquipList:Array = CreateDataManager.getEquipIDList();
         if(!this._currentEquipList || !ArrayUtil.arraysAreEqual(this._currentEquipList,newEquipList))
         {
            this._moleShower.changeCloth(newEquipList);
            this._currentEquipList = newEquipList;
         }
         this._moleShower.changeColor(CreateDataManager.color);
         this.reColorBtn = this.mc["reColorBtn"];
         this.reColorBtn.addEventListener(MouseEvent.CLICK,this.reColor);
         MouseSoundEffectManager.addMouseSoundEffect(this.reColorBtn,9);
      }
      
      private function onLoadStone(d:DisplayObject) : void
      {
         d.scaleX = d.scaleY = 1.4;
      }
      
      private function onInitUserInfo(event:SocketEvent) : void
      {
         DisplayUtil.removeForParent(this);
         var data:ByteArray = event.data as ByteArray;
         ProtocolAnalyzer.setForInitInfo(data,MainManager.roleInfo);
         CreateDataManager.nextStep();
      }
      
      private function reName(event:MouseEvent) : void
      {
         CreateDataManager.dispatchEvent(new CreateEvent(CreateDataManager.NEXT_STEP,0,true));
      }
      
      private function reValue(event:MouseEvent) : void
      {
         CreateDataManager.dispatchEvent(new CreateEvent(CreateDataManager.NEXT_STEP,2,true));
      }
      
      private function reColor(event:MouseEvent) : void
      {
         CreateDataManager.dispatchEvent(new CreateEvent(CreateDataManager.NEXT_STEP,1,true));
      }
      
      private function reBall(event:MouseEvent) : void
      {
         CreateDataManager.dispatchEvent(new CreateEvent(CreateDataManager.NEXT_STEP,3,true));
      }
      
      override public function destory() : void
      {
         MouseSoundEffectManager.removeMouseSoundEffect(this._okBtn);
         MouseSoundEffectManager.removeMouseSoundEffect(this.reColorBtn);
         ResourceManager.cancel("res/create/step5.swf",this.onLoadHandler);
         SocketConnection.removeCmdListener(CommandID.INIT_USER_INFO,this.onInitUserInfo);
         this._okBtn.removeEventListener(MouseEvent.CLICK,this.okHandler);
         this.reColorBtn.removeEventListener(MouseEvent.CLICK,this.reColor);
         this.reNameBtn = null;
         this.reValuBtn = null;
         this.reColorBtn = null;
         this.reBallBtn = null;
         this._okBtn = null;
         this.mc = null;
         super.destory();
      }
   }
}

