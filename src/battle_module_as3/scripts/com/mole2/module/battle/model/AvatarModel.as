package com.mole2.module.battle.model
{
   import com.greensock.TweenLite;
   import com.greensock.easing.Back;
   import com.greensock.easing.Sine;
   import com.mole2.core.config.ClientConfig;
   import com.mole2.core.data.JointEffectIdData;
   import com.mole2.core.events.BattleResManagerEvent;
   import com.mole2.core.info.BattleAvatarInfo;
   import com.mole2.core.manager.MainManager;
   import com.mole2.core.manager.UIResManager;
   import com.mole2.core.manager.sound.SoundManager;
   import com.mole2.core.map.objectSystem.info.MonsterInfo;
   import com.mole2.core.ui.dialogs.BubbleBox;
   import com.mole2.core.utils.DisplayObjTools;
   import com.mole2.module.battle.body.AvatarBody;
   import com.mole2.module.battle.config.BattleFieldPosConfig;
   import com.mole2.module.battle.event.ActionOverEvent;
   import com.mole2.module.battle.event.PlayModuleEvent;
   import com.mole2.module.battle.event.SkillOverEvent;
   import com.mole2.module.battle.manager.UI.BattleUIManager;
   import com.mole2.module.battle.manager.avatar.BattleAvatarManager;
   import com.mole2.module.battle.manager.resource.BattleEffectResManager;
   import com.mole2.module.battle.model.accessory.ArrowFlyModule;
   import com.mole2.module.battle.model.accessory.BallFlyModule;
   import com.mole2.module.battle.model.accessory.DartsFlyModule;
   import com.mole2.module.battle.model.accessory.HPMPChangeDisplayModule;
   import com.mole2.module.battle.model.accessory.IFlyObjectPlayModule;
   import com.mole2.module.battle.model.accessory.JianQiFlyModule;
   import com.mole2.module.battle.model.accessory.RingFlyModule;
   import com.mole2.module.battle.model.accessory.SyurikenFlyModule;
   import com.mole2.module.battle.model.specialSkill.GhostSkill;
   import com.mole2.module.battle.model.specialSkill.ISpecialSkill;
   import com.mole2.module.battle.model.specialSkill.MuyeEscapeSkill;
   import com.mole2.module.battle.model.specialSkill.WinkSkill;
   import com.mole2.module.battle.type.AvatarActionDataType;
   import com.mole2.module.battle.type.avatar.AvatarPlayRateType;
   import com.mole2.module.battle.type.avatar.AvatarState;
   import com.mole2.module.battle.type.avatar.AvatarType;
   import com.mole2.module.battle.type.battle.PetStateType;
   import com.mole2.module.battle.utils.Utils;
   import flash.display.Bitmap;
   import flash.display.BitmapData;
   import flash.display.DisplayObject;
   import flash.display.MovieClip;
   import flash.display.Sprite;
   import flash.events.Event;
   import flash.events.MouseEvent;
   import flash.events.TimerEvent;
   import flash.filters.GlowFilter;
   import flash.geom.Point;
   import flash.geom.Rectangle;
   import flash.text.TextField;
   import flash.text.TextFieldAutoSize;
   import flash.text.TextFormat;
   import flash.utils.Timer;
   import flash.utils.getTimer;
   import org.taomee.manager.DepthManager;
   import org.taomee.utils.DisplayUtil;
   import org.taomee.utils.MovieClipUtil;
   
   public class AvatarModel extends Sprite
   {
      
      public static const STATE_NORMAL:String = "normal";
      
      public static const STATE_KNOCK_DOWN:String = "knock_down";
      
      public static const STATE_RANGE_OUT:String = "range_out";
      
      public static const STATE_ESCAPED:String = "escaped";
      
      public static const EVENT_OPERATION_SELECT_ME:String = "AvatarModel_operation_select_me";
      
      public static const EVENT_HPMP_UPDATE:String = "AvatarModel_hpmp_update";
      
      protected var _avatarBody:AvatarBody;
      
      protected var _type:String;
      
      protected var _bodySP:Sprite;
      
      protected var _bigStateSP:Sprite;
      
      private var _avatarInfo:BattleAvatarInfo;
      
      private var _curOpponent:AvatarModel;
      
      private var _captionSp:Sprite;
      
      private var _effectUpSp:Sprite;
      
      private var _effectDownSp:Sprite;
      
      private var _HPChangeDisplayer:HPMPChangeDisplayModule;
      
      private var _MPChangeDisplayer:HPMPChangeDisplayModule;
      
      private var _shadowBmp:Bitmap;
      
      private var _hpmpSP:Sprite;
      
      private var _vipIcon:MovieClip;
      
      private var _hpSp:Sprite;
      
      private var _mpSp:Sprite;
      
      private var _nickTxt:TextField;
      
      private var _basePoint:Point;
      
      private var _opponentPoint:Point;
      
      private var _avoidRestorePos:Point;
      
      private var _curHP:int;
      
      private var _curMP:int;
      
      private var _orgHP:int;
      
      private var _orgMP:int;
      
      private var _maxHP:int;
      
      private var _maxMP:int;
      
      private var _hpmpWidth:uint;
      
      private var _state:String;
      
      private var _curEffResID:uint;
      
      private var _isAvoiding:Boolean;
      
      private var _leaveSelfLocation:Boolean;
      
      private var _dialogSp:Sprite;
      
      private var _dialogBox:BubbleBox;
      
      private var _baseIconPoint:Point;
      
      private var _actionHasDone:Boolean;
      
      private var _effectHasDone:Boolean;
      
      private var _playingEffMcList:Array;
      
      private var _playRate:int;
      
      private var _isTargetSelfMember:Boolean;
      
      private var _instanceActive:Boolean;
      
      private var _actionPlayedState:Boolean = false;
      
      private var _actionID:int = 0;
      
      private var _oldActionID:int = 0;
      
      private var _jointEffectID:int;
      
      private var _actionLoop:Boolean;
      
      private var _actionRestart:Boolean;
      
      private var _prompt_mc:MovieClip;
      
      private var _actionSign:uint;
      
      private var _lastActionID:int;
      
      private var _acceptShowStateList:Array;
      
      private var _acceptStateIconSp:Sprite;
      
      private var _stateSP:Sprite;
      
      private var _stateIconSlideTimer:Timer;
      
      private var _specialSkillList:Array = new Array();
      
      private var _currentPlaySkill:uint = 0;

      private var _pendingMotionCount:int = 0;

      private var _pendingFlyObjectCount:int = 0;
      
      public function AvatarModel(avatarBody:AvatarBody, basePoint:Point, avatarInfo:BattleAvatarInfo)
      {
         super();
         this._instanceActive = true;
         this._prompt_mc = UIResManager.battleUIRes.getMovieClip("Cursor5");
         this._playRate = AvatarPlayRateType.VERY_FAST;
         this._avatarBody = avatarBody;
         this._avatarBody.avatar = this;
         this._avatarInfo = avatarInfo;
         this._maxHP = avatarInfo.hp_max;
         this._maxMP = avatarInfo.mp_max;
         this._state = STATE_NORMAL;
         this._type = AvatarType.UNDEFINED;
         this._curEffResID = 0;
         this._isAvoiding = false;
         this._leaveSelfLocation = false;
         this._playingEffMcList = new Array();
         this._avoidRestorePos = new Point();
         this.HP = avatarInfo.hp;
         this.MP = avatarInfo.mp;
         this._shadowBmp = new Bitmap();
         if(this._avatarInfo.userID == MainManager.userID && this._avatarInfo.petID == 0)
         {
            this.addShadow("bmd_shadow_role");
         }
         else
         {
            this.addShadow("bmd_shadow_player");
         }
         this._bodySP = new Sprite();
         this._bodySP.addChild(this._avatarBody.body);
         this._bodySP.addEventListener(Event.ENTER_FRAME,this.onPlayAction);
         this._captionSp = new Sprite();
         this._nickTxt = new TextField();
         this._nickTxt.autoSize = TextFieldAutoSize.CENTER;
         var str:String = "Lv." + this._avatarInfo.level + " ";
         var txtFormat:TextFormat = new TextFormat();
         this._nickTxt.text = str + MonsterInfo.getMonsterNick(this._avatarInfo.nick,-1,this._avatarInfo.vipLevel);
         if(this._avatarInfo.level == 1 && this._avatarInfo.petID == 0 && this._avatarInfo.userID < ClientConfig.FIGHTER_BEGIN_ID)
         {
            txtFormat.color = "0x0000ff";
            this._nickTxt.setTextFormat(txtFormat);
         }
         else
         {
            txtFormat.color = "0x000000";
            this._nickTxt.setTextFormat(txtFormat,0,str.length);
         }
         if(Boolean(this._avatarInfo.vipLevel) && Boolean(this._avatarInfo.userID >= ClientConfig.FIGHTER_BEGIN_ID) && this._avatarInfo.petID == 0)
         {
            txtFormat.color = "0xff0000";
            this._nickTxt.setTextFormat(txtFormat);
            this._nickTxt.filters = [new GlowFilter(16777215,1,3,3,1000)];
            this._vipIcon = UIResManager.mianUIRes.getMovieClip("RES_VIPIcon1");
            this._vipIcon.x = -40;
            this._vipIcon.gotoAndStop(this._avatarInfo.vipLevel);
            this._captionSp.addChild(this._vipIcon);
            this._nickTxt.x = -30;
         }
         else
         {
            this._nickTxt.x = -this._nickTxt.textWidth / 2;
            this._nickTxt.filters = [new GlowFilter(15066597,0.6,1.5,1.5,1000)];
         }
         if(this._avatarInfo.vipLevel == MonsterInfo.BATTLE_ELITE_VIP_LEVEL)
         {
            MonsterInfo.setMonsterNickFormat(this._nickTxt,-1,this._avatarInfo.vipLevel);
         }
         if(this._avatarInfo.vipLevel == MonsterInfo.BATTLE_BOSS_VIP_LEVEL)
         {
            MonsterInfo.setMonsterNickFormat(this._nickTxt,-1,this._avatarInfo.vipLevel);
         }
         this._nickTxt.selectable = false;
         this._nickTxt.y = 8;
         this._captionSp.addChild(this._nickTxt);
         this._captionSp.cacheAsBitmap = true;
         this._effectUpSp = new Sprite();
         this._effectDownSp = new Sprite();
         this._dialogSp = new Sprite();
         this._bigStateSP = new Sprite();
         this._HPChangeDisplayer = new HPMPChangeDisplayModule();
         this._MPChangeDisplayer = new HPMPChangeDisplayModule();
         this._hpmpSP = UIResManager.battleUIRes.getSprite("hpmp");
         this._hpmpSP.y = 5;
         this._hpSp = this._hpmpSP["hp"]["hp"];
         this._mpSp = this._hpmpSP["mp"]["mp"];
         this._hpmpWidth = this._hpSp.width;
         this._acceptShowStateList = new Array();
         this._acceptStateIconSp = new Sprite();
         this._stateIconSlideTimer = new Timer(2000);
         this._stateIconSlideTimer.addEventListener(TimerEvent.TIMER,this.onSlideAcceptStateIconTimer);
         this._avatarBody.addEventListener(AvatarBody.EVENT_ACTION_PLAY_DONE,this.onActionPhaseDone);
         this._avatarBody.addEventListener(AvatarBody.EVENT_ATTACK_ON,this.onFrameAttckOn);
         this._bodySP.addEventListener(MouseEvent.MOUSE_UP,this.onSelectMe);
         this._bodySP.mouseEnabled = true;
         this._bodySP.mouseChildren = false;
         this._effectDownSp.mouseEnabled = false;
         this._effectDownSp.mouseChildren = false;
         this._hpmpSP.mouseEnabled = false;
         this._hpmpSP.mouseChildren = false;
         this._captionSp.mouseEnabled = false;
         this._captionSp.mouseChildren = false;
         this._effectUpSp.mouseEnabled = false;
         this._effectUpSp.mouseChildren = false;
         this._HPChangeDisplayer.mouseEnabled = false;
         this._HPChangeDisplayer.mouseChildren = false;
         this._MPChangeDisplayer.mouseEnabled = false;
         this._MPChangeDisplayer.mouseChildren = false;
         this._dialogSp.mouseEnabled = false;
         this._dialogSp.mouseChildren = false;
         this._bigStateSP.mouseEnabled = false;
         this._bigStateSP.mouseChildren = false;
         this._stateSP = new Sprite();
         this._stateSP.mouseChildren = false;
         this._stateSP.mouseEnabled = false;
         this.mouseEnabled = false;
         this.addChild(this._stateSP);
         this.addChild(this._effectDownSp);
         this.addChild(this._shadowBmp);
         this.addChild(this._bodySP);
         this.addChild(this._bigStateSP);
         this.addChild(this._hpmpSP);
         this.addChild(this._captionSp);
         this.addChild(this._effectUpSp);
         this.addChild(this._acceptStateIconSp);
         this.addChild(this._HPChangeDisplayer);
         this.addChild(this._MPChangeDisplayer);
         this.addChild(this._dialogSp);
         this.updateHPMP();
         this.initBasePos(basePoint);
      }
      
      public function dispose() : void
      {
         var i:int = 0;
         var mc:MovieClip = null;
         this.clearShowAcceptStateIcons();
         this._stateIconSlideTimer.removeEventListener(TimerEvent.TIMER,this.onSlideAcceptStateIconTimer);
         this._stateIconSlideTimer.stop();
         this._stateIconSlideTimer = null;
         this._acceptShowStateList = null;
         this.clearEffects();
         this._playingEffMcList = null;
         this._pendingMotionCount = 0;
         this._pendingFlyObjectCount = 0;
         this._avatarBody.removeEventListener(AvatarBody.EVENT_ACTION_PLAY_DONE,this.onActionPhaseDone);
         this._avatarBody.removeEventListener(AvatarBody.EVENT_ATTACK_ON,this.onFrameAttckOn);
         this._bodySP.removeEventListener(MouseEvent.MOUSE_UP,this.onSelectMe);
         this.removeSelectStyle();
         for(i = this._effectUpSp.numChildren - 1; i >= 0; i--)
         {
            mc = this._effectUpSp.getChildAt(i) as MovieClip;
            if(Boolean(mc))
            {
               mc.stop();
               mc.removeEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
            }
         }
         for(i = this._effectDownSp.numChildren - 1; i >= 0; i--)
         {
            mc = this._effectDownSp.getChildAt(i) as MovieClip;
            if(Boolean(mc))
            {
               mc.stop();
               mc.removeEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
            }
         }
         this.clearSpecial();
         this._captionSp.removeChild(this._nickTxt);
         this._nickTxt = null;
         this._bodySP.removeEventListener(Event.ENTER_FRAME,this.onPlayAction);
         DisplayObjTools.clearDisplayObjectContainer(this._bodySP);
         this._bodySP = null;
         DisplayObjTools.clearDisplayObjectContainer(this._captionSp);
         this._captionSp = null;
         DisplayObjTools.clearDisplayObjectContainer(this._acceptStateIconSp);
         this._acceptStateIconSp = null;
         DisplayObjTools.clearDisplayObjectContainer(this._bigStateSP);
         this._bigStateSP = null;
         DisplayObjTools.clearDisplayObjectContainer(this._effectUpSp);
         this._effectUpSp = null;
         DisplayObjTools.clearDisplayObjectContainer(this._effectDownSp);
         this._effectDownSp = null;
         DisplayObjTools.clearDisplayObjectContainer(this._hpmpSP);
         this._hpmpSP = null;
         DisplayObjTools.clearDisplayObjectContainer(this._hpSp);
         this._hpSp = null;
         DisplayObjTools.clearDisplayObjectContainer(this._mpSp);
         this._mpSp = null;
         this.removeChild(this._shadowBmp);
         this._shadowBmp.bitmapData = null;
         this._shadowBmp = null;
         this._HPChangeDisplayer.destroy();
         this.removeChild(this._HPChangeDisplayer);
         this._HPChangeDisplayer = null;
         this._MPChangeDisplayer.destroy();
         this.removeChild(this._MPChangeDisplayer);
         this._MPChangeDisplayer = null;
         this.closeSpeakDialogs();
         DisplayObjTools.clearDisplayObjectContainer(this._dialogSp);
         this._dialogSp = null;
         DisplayObjTools.clearDisplayObjectContainer(this,true,true,true,false);
         this._avatarBody.dispose();
         this._avatarBody = null;
         this._avatarInfo = null;
         this._curOpponent = null;
         this._basePoint = null;
         this._opponentPoint = null;
         this._baseIconPoint = null;
         this._avoidRestorePos = null;
         this._state = null;
         this._type = null;
         this._isTargetSelfMember = false;
         this._instanceActive = false;
      }
      
      public function initBasePos(basePoint:Point) : void
      {
         this._basePoint = basePoint;
         this.setPos(this._basePoint.x,this._basePoint.y);
         this.setOpponentPos();
      }
      
      private function onSelectMe(e:MouseEvent) : void
      {
         dispatchEvent(new Event(AvatarModel.EVENT_OPERATION_SELECT_ME));
      }
      
      private function onActionPhaseDone(e:ActionOverEvent) : void
      {
         var effectHasDone:Boolean = this._effectHasDone;
         this.wait();
         this._actionHasDone = true;
         if(e == null)
         {
            this._effectHasDone = true;
            this._avatarBody.actionSeq = -1;
         }
         else
         {
            this._effectHasDone = effectHasDone;
         }
         this.clearSpecial(this._actionID);
         dispatchEvent(new ActionOverEvent(ActionOverEvent.EVENT_ACTION_DONE));
         this.checkActionEffectDone();
      }
      
      private function onFrameAttckOn(e:ActionOverEvent) : void
      {
         dispatchEvent(new ActionOverEvent(ActionOverEvent.EVENT_ATTACK_ON));
      }
      
      private function addShadow(shadowClassName:String) : void
      {
         var bmd_shadowBmp:BitmapData = null;
         bmd_shadowBmp = UIResManager.mianUIRes.getBitmapData(shadowClassName);
         if(Boolean(bmd_shadowBmp))
         {
            this._shadowBmp.bitmapData = bmd_shadowBmp;
            this._shadowBmp.x = -(this._shadowBmp.width / 2);
            this._shadowBmp.y = -(this._shadowBmp.height / 2) - 12;
         }
      }
      
      public function addSelectStyle() : void
      {
         this._bodySP.filters = [new GlowFilter(13434624,0.6,6,6,80)];
      }
      
      public function removeSelectStyle() : void
      {
         if(this._bodySP.filters.length > 0)
         {
            this._bodySP.filters = [];
         }
      }
      
      public function setPos(px:Number, py:Number) : void
      {
         x = px;
         y = py;
      }
      
      private function setOpponentPos() : void
      {
         this._opponentPoint = this._basePoint.clone();
         if(this._avatarInfo.isSelfMember)
         {
            this._opponentPoint.offset(-70,-25);
         }
         else
         {
            this._opponentPoint.offset(70,25);
         }
      }
      
      public function updateHPMP() : void
      {
         var hp:int = this._curHP;
         var mp:int = this._curMP;
         if(hp < 0)
         {
            hp = 0;
         }
         if(mp < 0)
         {
            mp = 0;
         }
         if(hp > this._maxHP)
         {
            hp = this._maxHP;
         }
         if(mp > this._maxMP)
         {
            mp = this._maxMP;
         }
         if(Boolean(this._hpSp))
         {
            this._hpSp.width = this._hpmpWidth * hp / this._maxHP;
         }
         if(Boolean(this._mpSp))
         {
            this._mpSp.width = this._hpmpWidth * mp / this._maxMP;
         }
         this.dispatchEvent(new Event(EVENT_HPMP_UPDATE));
      }
      
      private function onPlayAction(e:Event) : void
      {
         if(this._actionPlayedState)
         {
            this._actionPlayedState = false;
            if(!this._actionLoop)
            {
               this._actionLoop = Utils.getActionIsLoop(this._type,this._actionID);
            }
            if(this._actionLoop)
            {
               this._actionHasDone = true;
            }
            else
            {
               this._actionHasDone = false;
            }
            if(this._actionID <= 0)
            {
               this._actionHasDone = true;
               this._avatarBody.actionSeq = -1;
            }
            else
            {
               this._oldActionID = this._actionID;
               if(this._actionID == 1)
               {
                  this._avatarBody.actionSeq = -1;
               }
               else if(this._actionID == this._oldActionID && !this._actionLoop)
               {
                  this._actionRestart = true;
               }
               this._avatarBody.actionSeq = this._lastActionID;
               this._avatarBody.playAction(this._actionID,this._playRate,this._actionLoop,this._actionRestart);
            }
            if(this._jointEffectID > 1)
            {
               this._avatarBody.actionSeq = this._lastActionID;
               this._effectHasDone = false;
               this.addEffect(this._jointEffectID);
            }
            else
            {
               this._effectHasDone = true;
            }
            if(Boolean(this._avatarInfo))
            {
               BattleUIManager.debugWrite("------------ 播放动作：AvatarID:" + this._avatarInfo.avatarID + "   ActionID:" + this._actionID + "   JointEffectID:" + this._jointEffectID + "   ActionLoop:" + this._actionLoop + "   ActionRestart:" + this._actionRestart + "   " + getTimer());
               trace("------------ 播放动作：AvatarID:" + this._avatarInfo.avatarID + "   ActionID:" + this._actionID + "   JointEffectID:" + this._jointEffectID + "   ActionLoop:" + this._actionLoop + "   ActionRestart:" + this._actionRestart + "   " + getTimer());
            }
         }
      }
      
      public function playAction(actionID:int, jointEffectID:uint = 0, actionLoop:Boolean = false, actionRestart:Boolean = false) : void
      {
         if(this._actionPlayedState)
         {
            if(jointEffectID != 0 || !this.isWait(actionID) || !actionLoop || this._actionLoop)
            {
               this._actionID = actionID;
               this._jointEffectID = jointEffectID;
               this._actionLoop = actionLoop;
               this._actionRestart = actionRestart;
            }
         }
         else
         {
            this._actionPlayedState = true;
            this._actionID = actionID;
            this._jointEffectID = jointEffectID;
            this._actionLoop = actionLoop;
            this._actionRestart = actionRestart;
         }
         if(this._type == AvatarType.PET_FIGHTER)
         {
            this._actionID = Utils.convertActionForPetFighter(this._actionID);
         }
      }
      
      private function isWait(actionID:int) : Boolean
      {
         return actionID == AvatarActionDataType.FRAME_FIGHTER_WAIT || actionID == AvatarActionDataType.FRAME_FIGHTER_WEAKWAIT || actionID == AvatarActionDataType.FRAME_PET_WAIT_WEAK;
      }
      
      public function wait() : void
      {
         if(this._state == STATE_KNOCK_DOWN)
         {
            if(!this._avatarBody.hasFrame(AvatarActionDataType.FRAME_FIGHTER_KNOCK_DOWN) || this._actionPlayedState)
            {
               this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_KNOCK_DOWN));
            }
         }
         else if(this._curHP / this._maxHP < 0.3)
         {
            this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WAIT_WEAK),0,true);
         }
         else
         {
            this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WAIT_NORMAL),0,true);
         }
      }
      
      public function arrowAttack(targetAvatar:AvatarModel, changeHP:int = 0, isMultiAttack:Boolean = false) : void
      {
         var arrowModule:IFlyObjectPlayModule = null;
         var xx:int = 0;
         var yy:int = 0;
         if(Boolean(targetAvatar))
         {
            if(isMultiAttack)
            {
               if(changeHP == 0)
               {
                  this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_ATTACK_MULTI_ARROW),0,false);
               }
               else
               {
                  this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_ATTACK_MULTI_ARROW),0,true);
               }
            }
            else
            {
               this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_ATTACK_ARROW));
            }
            arrowModule = new ArrowFlyModule();
            if(changeHP == 0)
            {
               arrowModule.addEventListener(PlayModuleEvent.PLAY_DONE,this.onFlyObjectAttackDone);
            }
            else
            {
               arrowModule.targetAvatar = targetAvatar;
               arrowModule.changeHP = changeHP;
               arrowModule.addEventListener(PlayModuleEvent.INTERNAL_PLAY_DONE,this.onFlyObjectAttackDoneWithInjured);
            }
            if(this.isSelfMember)
            {
               xx = this.x - 30;
               yy = this.y - 50;
            }
            else
            {
               xx = this.x + 35;
               yy = this.y - 15;
            }
            arrowModule.startPoint = new Point(xx,yy);
            arrowModule.targetPoint = new Point(targetAvatar.x,targetAvatar.y - 30);
            arrowModule.immediately = isMultiAttack;
            this.beginFlyObject();
            arrowModule.startPlay(this._playRate);
         }
      }
      
      public function flyAttack(type:int, targetAvatar:AvatarModel, changeHP:int = 0) : void
      {
         var flyModule:IFlyObjectPlayModule = null;
         var xx:int = 0;
         var yy:int = 0;
         if(Boolean(targetAvatar))
         {
            this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_ATTACK_NORMAL));
            switch(type)
            {
               case AvatarActionDataType.PLAY_BALL_ATTACK:
                  flyModule = new BallFlyModule();
                  break;
               case AvatarActionDataType.PLAY_DARTS_ATTACK:
                  flyModule = new DartsFlyModule();
                  break;
               case AvatarActionDataType.PLAY_RING_ATTACK:
                  flyModule = new RingFlyModule();
                  break;
               case AvatarActionDataType.PLAY_JIANQI_ATTACK:
                  flyModule = new JianQiFlyModule();
                  break;
               case AvatarActionDataType.PLAY_SYURIKEN_ATTACK:
                  flyModule = new SyurikenFlyModule();
            }
            flyModule.addEventListener(PlayModuleEvent.PLAY_DONE,this.onFlyObjectAttackDone);
            yy = this.y - 50;
            if(this.isSelfMember)
            {
               xx = this.x - 30;
            }
            else
            {
               xx = this.x + 30;
            }
            flyModule.startPoint = new Point(xx,yy);
            flyModule.targetPoint = new Point(targetAvatar.x,targetAvatar.y - 30);
            this.beginFlyObject();
            flyModule.startPlay(this._playRate);
         }
      }
      
      public function fallBack() : void
      {
         var tmpPos:Point = new Point();
         if(this.isSelfMember)
         {
            tmpPos.x = this.basePoint.x + 50;
            tmpPos.y = this.basePoint.y + 15;
         }
         else
         {
            tmpPos.x = this.basePoint.x - 50;
            tmpPos.y = this.basePoint.y - 15;
         }
         var duration_time:Number = 0.3;
         switch(this._playRate)
         {
            case AvatarPlayRateType.FAST:
               duration_time = 0.2;
               break;
            case AvatarPlayRateType.VERY_FAST:
               duration_time = 0.1;
               break;
            case AvatarPlayRateType.EXTREMITY:
               duration_time = 0.01;
         }
         if(Math.abs(tmpPos.x - x) < 1 && Math.abs(tmpPos.y - y) < 1)
         {
            duration_time = 0.01;
         }
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WALK_BACK),0,true);
         this.beginBattleMotion();
         TweenLite.to(this,duration_time,{
            "ease":Sine.easeOut,
            "x":tmpPos.x,
            "y":tmpPos.y,
            "onUpdate":this.onWalkStep,
            "onComplete":this.onWalkEnd,
            "onCompleteParams":[false]
         });
         this._leaveSelfLocation = false;
      }
      
      public function winkWalkForward(targetAvatar:AvatarModel, isProtectorPos:Boolean = false) : void
      {
         var targetPoint:Point = null;
         var specialSkill:ISpecialSkill = new WinkSkill(this,targetAvatar);
         specialSkill.start();
         this._specialSkillList.push(specialSkill);
         this._curOpponent = targetAvatar;
         if(isProtectorPos)
         {
            targetPoint = targetAvatar.basePoint;
         }
         else
         {
            targetPoint = targetAvatar.opponentPoint;
         }
         if(this.isSelfMember != targetAvatar.isSelfMember)
         {
            this._isTargetSelfMember = false;
            if(this.isSelfMember)
            {
               this.reverseDirection = !this.isSelfMember;
            }
            else
            {
               this.reverseDirection = this.isSelfMember;
            }
         }
         else
         {
            this._isTargetSelfMember = true;
            if(targetPoint.x - this.x > 0)
            {
               this.reverseDirection = this.isSelfMember;
            }
            else
            {
               this.reverseDirection = !this.isSelfMember;
            }
         }
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WALK_FORWARD),0,true);
         this.beginBattleMotion();
         TweenLite.to(this,0.01,{
            "ease":Sine.easeOut,
            "x":targetPoint.x,
            "y":targetPoint.y,
            "onUpdate":this.onWalkStep,
            "onComplete":this.onWalkEnd,
            "onCompleteParams":[isProtectorPos]
         });
         this._leaveSelfLocation = true;
      }
      
      public function setAcceptStateIcons(states:uint) : void
      {
         var bigShowStateIdx:int = 0;
         var idx:uint = 0;
         var showState:int = 0;
         var bigShowState:int = 0;
         var bigStateIcon:DisplayObject = null;
         if(this._instanceActive)
         {
            if(states > 0)
            {
               bigShowStateIdx = -1;
               this._acceptShowStateList.splice(0,this._acceptShowStateList.length);
               for(idx = 0; idx < AvatarState.SHOW_LIST.length; idx++)
               {
                  showState = int(AvatarState.SHOW_LIST[idx]);
                  if(Boolean(states & 1 << idx))
                  {
                     this._acceptShowStateList.push(showState);
                     bigShowStateIdx = AvatarState.BIG_SHOW_LIST.indexOf(showState);
                  }
               }
               if(this._acceptShowStateList.length > 0)
               {
                  this.onSlideAcceptStateIconTimer(null);
                  this._stateIconSlideTimer.start();
               }
               else
               {
                  this.clearShowAcceptStateIcons();
               }
               DisplayObjTools.clearDisplayObjectContainer(this._bigStateSP,true,true,true,false);
               if(bigShowStateIdx >= 0)
               {
                  bigShowState = int(AvatarState.BIG_SHOW_LIST[bigShowStateIdx]);
                  bigStateIcon = UIResManager.battleUIRes.getMovieClip("Big_State_" + bigShowState);
                  if(Boolean(bigStateIcon))
                  {
                     this._bigStateSP.addChild(bigStateIcon);
                  }
               }
            }
            else
            {
               this.clearShowAcceptStateIcons();
               DisplayObjTools.clearDisplayObjectContainer(this._bigStateSP,true,true,true,false);
            }
         }
      }
      
      public function hasAcceptState(stateType:int) : Boolean
      {
         return this._acceptShowStateList.indexOf(stateType) >= 0;
      }
      
      private function clearShowAcceptStateIcons() : void
      {
         this._stateIconSlideTimer.stop();
         this._acceptShowStateList.splice(0,this._acceptShowStateList.length);
         DisplayUtil.removeAllChild(this._acceptStateIconSp);
      }
      
      private function onSlideAcceptStateIconTimer(e:TimerEvent) : void
      {
         var stateType:int = 0;
         var stateIcon:DisplayObject = null;
         var y:int = 0;
         if(this._acceptShowStateList.length > 0)
         {
            stateType = this._acceptShowStateList.shift();
            this._acceptShowStateList.push(stateType);
            DisplayUtil.removeAllChild(this._acceptStateIconSp);
            stateIcon = UIResManager.battleUIRes.getMovieClip("Icon_State_" + stateType);
            if(Boolean(stateIcon))
            {
               this._acceptStateIconSp.addChild(stateIcon);
               y = this._bodySP.getBounds(this._avatarBody.body).y;
               if(y > -30)
               {
                  y = -60;
               }
               this._acceptStateIconSp.y = y - 30;
            }
         }
      }
      
      public function walkForward(targetAvatar:AvatarModel, isProtectorPos:Boolean = false) : void
      {
         var targetPoint:Point = null;
         this._curOpponent = targetAvatar;
         var duration_time:Number = 0.3;
         switch(this._playRate)
         {
            case AvatarPlayRateType.FAST:
               duration_time = 0.2;
               break;
            case AvatarPlayRateType.VERY_FAST:
               duration_time = 0.1;
               break;
            case AvatarPlayRateType.EXTREMITY:
               duration_time = 0.01;
         }
         if(isProtectorPos)
         {
            targetPoint = targetAvatar.basePoint;
         }
         else
         {
            targetPoint = targetAvatar.opponentPoint;
         }
         if(this.isSelfMember != targetAvatar.isSelfMember)
         {
            this._isTargetSelfMember = false;
            if(this.isSelfMember)
            {
               this.reverseDirection = !this.isSelfMember;
            }
            else
            {
               this.reverseDirection = this.isSelfMember;
            }
         }
         else
         {
            this._isTargetSelfMember = true;
            if(targetPoint.x - this.x > 0)
            {
               this.reverseDirection = this.isSelfMember;
            }
            else
            {
               this.reverseDirection = !this.isSelfMember;
            }
         }
         if(Math.abs(targetPoint.x - x) < 1 && Math.abs(targetPoint.y - y) < 1)
         {
            duration_time = 0.01;
         }
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WALK_FORWARD),0,true);
         this.beginBattleMotion();
         TweenLite.to(this,duration_time,{
            "ease":Sine.easeOut,
            "x":targetPoint.x,
            "y":targetPoint.y,
            "onUpdate":this.onWalkStep,
            "onComplete":this.onWalkEnd,
            "onCompleteParams":[isProtectorPos]
         });
         this._leaveSelfLocation = true;
      }
      
      public function walkBack() : void
      {
         var targetPoint:Point = this._basePoint;
         var duration_time:Number = 0.3;
         switch(this._playRate)
         {
            case AvatarPlayRateType.FAST:
               duration_time = 0.2;
               break;
            case AvatarPlayRateType.VERY_FAST:
               duration_time = 0.1;
               break;
            case AvatarPlayRateType.EXTREMITY:
               duration_time = 0.01;
         }
         if(this._isTargetSelfMember)
         {
            if(this.x - targetPoint.x > 0)
            {
               this.reverseDirection = this.isSelfMember;
            }
            else
            {
               this.reverseDirection = !this.isSelfMember;
            }
         }
         if(Math.abs(targetPoint.x - x) < 1 && Math.abs(targetPoint.y - y) < 1)
         {
            duration_time = 0.01;
         }
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WALK_BACK),0,true);
         this.beginBattleMotion();
         TweenLite.to(this,duration_time,{
            "ease":Sine.easeOut,
            "x":targetPoint.x,
            "y":targetPoint.y,
            "onUpdate":this.onWalkStep,
            "onComplete":this.onWalkEnd,
            "onCompleteParams":[false]
         });
         this._leaveSelfLocation = false;
      }
      
      private function onWalkStep() : void
      {
         if(this._instanceActive)
         {
            DepthManager.swapDepth(this,this.y);
         }
      }
      
      private function onWalkEnd(isProtectorPos:Boolean) : void
      {
         this.endBattleMotion();
         if(this._instanceActive)
         {
            DepthManager.swapDepth(this,this.y);
            if(this._leaveSelfLocation)
            {
               if(this._avatarInfo.isSelfMember)
               {
                  if(isProtectorPos)
                  {
                     this.reverseDirection = !this._curOpponent.isSelfMember;
                  }
                  else
                  {
                     this.reverseDirection = this._curOpponent.isSelfMember;
                  }
               }
               else
               {
                  this.reverseDirection = !this._curOpponent.isSelfMember;
               }
            }
            else
            {
               this.reverseDirection = false;
            }
            this.onActionPhaseDone(null);
         }
      }
      
      private function injured() : void
      {
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_INJURED);
         this.playAction(frame);
      }
      
      public function defense() : void
      {
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_DEFENSE);
         this.playAction(frame,AvatarActionDataType.EFF_DEFANSE);
         var mc:MovieClip = UIResManager.battleUIRes.getMovieClip("Block");
         this.showState(mc);
      }
      
      public function huandun() : void
      {
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_DEFENSE);
         this.playAction(frame,AvatarActionDataType.EFF_HUANDUN);
      }
      
      public function playProtectorEffect() : void
      {
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_WAIT_NORMAL);
         this.playAction(frame,AvatarActionDataType.EFF_PROTECTOR_LAUNCH);
      }
      
      public function mozhang() : void
      {
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_DEFENSE);
         this.playAction(frame,AvatarActionDataType.EFF_MOZHANG);
      }
      
      public function absProtection() : void
      {
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_DEFENSE);
         this.playAction(frame,AvatarActionDataType.EFF_ABS_PROTECTION);
      }
      
      public function avoid() : void
      {
         this._avoidRestorePos.x = this.x;
         this._avoidRestorePos.y = this.y;
         this._isAvoiding = true;
         if(this._avatarInfo.isSelfMember)
         {
            this.x += 30;
            this.y -= 15;
         }
         else
         {
            this.x -= 30;
            this.y += 15;
         }
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_AVOID);
         this.playAction(frame);
         var mc:MovieClip = UIResManager.battleUIRes.getMovieClip("Dodge");
         this.showState(mc);
      }
      
      public function showState(mc:MovieClip) : void
      {
         this._stateSP.y = this.baseIconPoint.y;
         this._stateSP.addChild(mc);
         MovieClipUtil.playEndAndRemove(mc);
      }
      
      public function muyeEscape() : void
      {
         var muyeEscapeSkill:ISpecialSkill = new MuyeEscapeSkill(this);
         muyeEscapeSkill.start();
         this._specialSkillList.push(muyeEscapeSkill);
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_AVOID);
         this.playAction(frame,AvatarActionDataType.EFF_MUYE_ESCAPE);
      }
      
      public function meiying() : void
      {
         var specialSkill:ISpecialSkill = new GhostSkill(this);
         specialSkill.start();
         this._specialSkillList.push(specialSkill);
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_AVOID);
         this.playAction(frame);
      }
      
      public function knockDown() : void
      {
         this._state = STATE_KNOCK_DOWN;
         var frame:uint = Utils.getActionID(this._type,AvatarActionDataType.ACTION_KNOCK_DOWN);
         this.playAction(frame);
      }
      
      public function rangeOut() : void
      {
         var sp:Sprite = null;
         this._state = STATE_RANGE_OUT;
         this._avatarInfo.petState = PetStateType.BEATING_PET;
         for(var i:int = 0; i < this.numChildren; i++)
         {
            sp = this.getChildAt(i) as Sprite;
            if(Boolean(sp))
            {
               if(sp != this._bodySP)
               {
                  sp.visible = false;
               }
            }
         }
         DepthManager.swapDepth(this,1000);
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_RANGE_OUT),0,true);
         var duration_time:Number = 0.5;
         switch(this._playRate)
         {
            case AvatarPlayRateType.FAST:
               duration_time = 0.3;
               break;
            case AvatarPlayRateType.VERY_FAST:
               duration_time = 0.1;
               break;
            case AvatarPlayRateType.EXTREMITY:
               duration_time = 0.01;
         }
         this.beginBattleMotion();
         TweenLite.to(this,duration_time,{
            "ease":Back.easeIn,
            "y":this.y - 50,
            "alpha":0,
            "scaleX":10,
            "scaleY":0.5,
            "rotation":45,
            "onComplete":this.onRangeOutCompleted
         });
         this.playSound("sfx_rangout");
      }
      
      private function onRangeOutCompleted() : void
      {
         this.endBattleMotion();
         if(this._instanceActive)
         {
            this._avatarBody.actionSeq = -1;
            dispatchEvent(new ActionOverEvent(ActionOverEvent.EVENT_ACTION_EFFECT_DONE));
         }
      }
      
      public function escape() : void
      {
         var targetPoint:Point = this._basePoint;
         if(this.isSelfMember)
         {
            targetPoint.offset(400,300);
         }
         else
         {
            targetPoint.offset(-400,-300);
         }
         var duration_time:Number = 0.6;
         switch(this._playRate)
         {
            case AvatarPlayRateType.FAST:
               duration_time = 0.5;
               break;
            case AvatarPlayRateType.VERY_FAST:
               duration_time = 0.2;
               break;
            case AvatarPlayRateType.EXTREMITY:
               duration_time = 0.01;
         }
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WALK_BACK),0,true);
         this.beginBattleMotion();
         TweenLite.to(this,duration_time,{
            "ease":Sine.easeIn,
            "x":targetPoint.x,
            "y":targetPoint.y,
            "onUpdate":this.onWalkStep,
            "onComplete":this.onEscapeEnd
         });
         var myPet:AvatarModel = BattleAvatarManager.getAvatarPet(this._avatarInfo.avatarID);
         if(Boolean(myPet))
         {
            myPet.escape();
         }
         if(this._avatarInfo.petID == 0)
         {
            for each(myPet in BattleAvatarManager.getAidePet(this._avatarInfo.avatarID))
            {
               if(this._state == STATE_NORMAL)
               {
                  myPet.escape();
               }
            }
         }
         this._state = STATE_ESCAPED;
         this.playSound("sfx_escape");
      }
      
      private function onEscapeEnd() : void
      {
         this.endBattleMotion();
         DepthManager.swapDepth(this,this.y);
         this.onActionPhaseDone(null);
      }
      
      public function escapeFailed() : void
      {
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_KNOCK_DOWN),0,false);
      }
      
      public function reLive(jointEffectID:uint) : void
      {
         this._state = STATE_NORMAL;
         this.playAction(Utils.getActionID(this._type,AvatarActionDataType.ACTION_WAIT_NORMAL),jointEffectID,false);
      }
      
      public function changePos() : void
      {
         var targetPos:Point = BattleFieldPosConfig.getAnotherPos(this._basePoint);
         if(Boolean(targetPos))
         {
            this._basePoint = targetPos;
            this.setOpponentPos();
            this.walkBack();
            if(this._avatarInfo.posIdx < 5)
            {
               this._avatarInfo.posIdx += 5;
            }
            else
            {
               this._avatarInfo.posIdx -= 5;
            }
         }
         var myPet:AvatarModel = BattleAvatarManager.getAvatarPet(this._avatarInfo.avatarID);
         if(Boolean(myPet))
         {
            myPet.changePos();
         }
      }
      
      public function callUp() : void
      {
         this.playAction(AvatarActionDataType.FRAME_PET_CALLUP,0,false);
      }
      
      public function callBack() : void
      {
         this.hideInfoDisplay();
         this.playAction(AvatarActionDataType.FRAME_PET_CALLBACK,0,false);
      }
      
      public function bringUp() : void
      {
         DepthManager.swapDepth(this,this.y + 1);
      }
      
      public function putDown() : void
      {
         DepthManager.swapDepth(this,this.y);
      }
      
      public function hideAvatar() : void
      {
         this._bodySP.visible = false;
         this._captionSp.visible = false;
         this._shadowBmp.visible = false;
         this._hpmpSP.visible = false;
      }
      
      public function showAvatar() : void
      {
         this._bodySP.visible = true;
         this._captionSp.visible = true;
         this._shadowBmp.visible = true;
         this._hpmpSP.visible = true;
      }
      
      public function clearEffects() : void
      {
         var mc:MovieClip = null;
         for each(mc in this._playingEffMcList)
         {
            mc.removeEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
            DisplayUtil.removeForParent(mc);
         }
         DisplayUtil.removeAllChild(this._effectUpSp);
         DisplayUtil.removeAllChild(this._effectDownSp);
         this._playingEffMcList = [];
      }
      
      private function hideInfoDisplay() : void
      {
         this._captionSp.visible = false;
         this._shadowBmp.visible = false;
         this._hpmpSP.visible = false;
      }
      
      public function playHPChange(deltaHP:int, withSpark:Boolean = false, playEffect:Boolean = false) : void
      {
         this.HP += deltaHP;
         if(this.HP > this._maxHP)
         {
            this.HP = this._maxHP;
         }
         if(this.HP < 0)
         {
            this.HP = 0;
         }
         this._HPChangeDisplayer.y = -80;
         this._HPChangeDisplayer.play(deltaHP,false,withSpark,this._playRate);
         if(playEffect)
         {
            if(deltaHP >= 0)
            {
               this.addEffect(AvatarActionDataType.EFF_HP_ADD);
            }
            else
            {
               this.addEffect(AvatarActionDataType.EFF_HP_REDUCE);
            }
         }
         this.updateHPMP();
      }
      
      public function playMPChange(deltaMP:int, withSpark:Boolean = false, playEffect:Boolean = false) : void
      {
         this.MP += deltaMP;
         if(this.MP > this._maxMP)
         {
            this.MP = this._maxMP;
         }
         if(this.MP < 0)
         {
            this.MP = 0;
         }
         this._MPChangeDisplayer.y = -100;
         this._MPChangeDisplayer.play(deltaMP,true,withSpark,this._playRate);
         if(playEffect)
         {
            if(deltaMP >= 0)
            {
               this.addEffect(AvatarActionDataType.EFF_MP_ADD);
            }
            else
            {
               this.addEffect(AvatarActionDataType.EFF_MP_REDUCE);
            }
         }
         this.updateHPMP();
      }
      
      public function addEffect(jointEffectID:uint) : void
      {
         var mc:MovieClip = null;
         var useEmptyEffect:Boolean = false;
         var jointEffectIdData:JointEffectIdData = new JointEffectIdData();
         jointEffectIdData.initFromJointEffectID(jointEffectID);
         this._currentPlaySkill = jointEffectIdData.effID;
         if(this._playRate == AvatarPlayRateType.EXTREMITY)
         {
            useEmptyEffect = true;
         }
         else
         {
            BattleEffectResManager.addEventListener(BattleResManagerEvent.EVENT_DUPLICATE_COMPLETED,this.onEffectResReady);
            this._curEffResID = BattleEffectResManager.getEffect(jointEffectID);
            if(this._curEffResID == 0)
            {
               useEmptyEffect = true;
            }
         }
         if(useEmptyEffect)
         {
            BattleEffectResManager.removeEventListener(BattleResManagerEvent.EVENT_DUPLICATE_COMPLETED,this.onEffectResReady);
            this._effectHasDone = true;
            trace("光效[effectID=" + jointEffectIdData.effID + " effectLevel=" + jointEffectIdData.effLevel + "]不存在！！！！！！，使用默认光效。");
            mc = UIResManager.battleUIRes.getMovieClip("defaultEffect");
            if(Boolean(mc))
            {
               if(this.body.isSelfMember)
               {
                  mc.scaleX = 1;
               }
               else
               {
                  mc.scaleX = -1;
               }
               this._effectUpSp.addChild(mc);
               mc.addEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
               mc.gotoAndPlay(1);
               this._playingEffMcList.push(mc);
            }
            else
            {
               trace("找不到默认光效！！！");
               this.checkActionEffectDone();
            }
         }
      }
      
      private function onEffectResReady(e:BattleResManagerEvent) : void
      {
         var isTriggerEffectEvent:Boolean = false;
         if(e.rid == this._curEffResID)
         {
            isTriggerEffectEvent = false;
            BattleEffectResManager.removeEventListener(BattleResManagerEvent.EVENT_DUPLICATE_COMPLETED,this.onEffectResReady);
            if(Boolean(e.upMC))
            {
               e.upMC.skillID = this._currentPlaySkill;
               if(this.body.isSelfMember)
               {
                  e.upMC.scaleX = 1;
               }
               else
               {
                  e.upMC.scaleX = -1;
               }
               this._effectUpSp.addChild(e.upMC);
               e.upMC.rid = e.rid;
               e.upMC.addEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
               e.upMC.gotoAndPlay(1);
               this._playingEffMcList.push(e.upMC);
               isTriggerEffectEvent = true;
            }
            if(Boolean(e.downMC))
            {
               e.downMC.skillID = this._currentPlaySkill;
               if(this.body.isSelfMember)
               {
                  e.downMC.scaleX = 1;
               }
               else
               {
                  e.downMC.scaleX = -1;
               }
               this._effectDownSp.addChild(e.downMC);
               e.downMC.rid = e.rid;
               e.downMC.addEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
               this._playingEffMcList.push(e.downMC);
               e.downMC.gotoAndPlay(1);
            }
            if(Boolean(e.upMC) || Boolean(e.downMC))
            {
               if(Boolean(e.sound))
               {
                  e.sound.play();
               }
            }
            else
            {
               this._effectHasDone = true;
               this.clearSpecial();
               this.checkActionEffectDone();
               dispatchEvent(new ActionOverEvent(ActionOverEvent.EVENT_EFFECT_DONE));
            }
         }
      }
      
      private function onEffectEnterFrame(e:Event) : void
      {
         var targetFrame:uint = 0;
         var tarIdx:uint = 0;
         var targetMC:MovieClip = e.target as MovieClip;
         if(Boolean(targetMC))
         {
            if(this._playRate == AvatarPlayRateType.FAST)
            {
               targetFrame = targetMC.currentFrame + 2;
            }
            else if(this._playRate == AvatarPlayRateType.VERY_FAST)
            {
               targetFrame = targetMC.currentFrame + 3;
            }
            else
            {
               targetFrame = targetMC.currentFrame + 1;
            }
            if(targetFrame >= targetMC.totalFrames)
            {
               this._effectHasDone = true;
               targetMC.removeEventListener(Event.ENTER_FRAME,this.onEffectEnterFrame);
               BattleEffectResManager.releaseDuplicatedEffect(targetMC.rid);
               this.clearSpecial();
               this.checkActionEffectDone();
               dispatchEvent(new ActionOverEvent(ActionOverEvent.EVENT_EFFECT_DONE));
               DisplayUtil.removeForParent(targetMC);
               tarIdx = uint(this._playingEffMcList.indexOf(targetMC));
               if(tarIdx != -1)
               {
                  this._playingEffMcList.splice(tarIdx,1);
               }
            }
            else
            {
               targetMC.gotoAndStop(targetFrame);
            }
         }
      }
      
      private function checkActionEffectDone() : void
      {
         if(this._actionHasDone && this._effectHasDone)
         {
            if(this._isAvoiding)
            {
               this.x = this._avoidRestorePos.x;
               this.y = this._avoidRestorePos.y;
               this._isAvoiding = false;
            }
            dispatchEvent(new ActionOverEvent(ActionOverEvent.EVENT_ACTION_EFFECT_DONE));
         }
      }
      
      public function showPrompt() : void
      {
         this._prompt_mc.y = -120;
         this._prompt_mc.gotoAndPlay(1);
         this._captionSp.addChild(this._prompt_mc);
      }
      
      public function hidePrompt() : void
      {
         this._prompt_mc.stop();
         if(this._prompt_mc != null && this._prompt_mc.parent != null)
         {
            this._prompt_mc.parent.removeChild(this._prompt_mc);
         }
      }
      
      private function playSound(soundName:String) : void
      {
         if(this._playRate == AvatarPlayRateType.NORMAL || this._playRate == AvatarPlayRateType.FAST)
         {
            SoundManager.playSound(SoundManager.LIB_BATTLE,soundName);
         }
      }
      
      public function showSpeak(s:String) : void
      {
         if(this._state == STATE_NORMAL)
         {
            this.closeSpeakDialogs();
            this._dialogBox = new BubbleBox();
            this._dialogBox.show(s);
            this._dialogSp.addChild(this._dialogBox);
            this._dialogSp.y = this.baseIconPoint.y;
         }
      }
      
      private function closeSpeakDialogs() : void
      {
         if(Boolean(this._dialogBox))
         {
            if(this._dialogSp.contains(this._dialogBox))
            {
               this._dialogSp.removeChild(this._dialogBox);
            }
            this._dialogBox.destroy();
            this._dialogBox = null;
         }
      }
      
      public function get baseIconPoint() : Point
      {
         var bodyRect:Rectangle = null;
         if(!this._baseIconPoint)
         {
            if(!Boolean(this._bodySP))
            {
               return new Point(0,-110);
            }
            bodyRect = this._bodySP.getBounds(this);
            if(bodyRect.top > -60)
            {
               return new Point(0,-110);
            }
            this._baseIconPoint = new Point(0,bodyRect.top - 46);
         }
         return this._baseIconPoint;
      }
      
      public function get opponentPoint() : Point
      {
         return this._opponentPoint;
      }
      
      public function get basePoint() : Point
      {
         return this._basePoint;
      }
      
      public function get bodySp() : Sprite
      {
         return this._bodySP;
      }
      
      public function get avatarInfo() : BattleAvatarInfo
      {
         return this._avatarInfo;
      }
      
      public function get isSelfMember() : Boolean
      {
         return this._avatarInfo.isSelfMember;
      }
      
      public function set isSelfMember(b:Boolean) : void
      {
         if(b != this._avatarInfo.isSelfMember)
         {
            this._avatarInfo.isSelfMember = b;
            this.setOpponentPos();
            this._avatarBody.isSelfMember = b;
         }
      }
      
      public function get reverseDirection() : Boolean
      {
         return this._avatarBody.reverseDirection;
      }
      
      public function set reverseDirection(b:Boolean) : void
      {
         if(b != this._avatarBody.reverseDirection)
         {
            this._avatarBody.reverseDirection = b;
         }
      }
      
      public function get HP() : int
      {
         return this._curHP;
      }
      
      public function set HP(n:int) : void
      {
         this._orgHP = this._curHP;
         this._curHP = n;
         this._avatarInfo.hp = this._curHP;
         this.updateHPMP();
         if(this._curHP > 0)
         {
            this._state = STATE_NORMAL;
         }
         else
         {
            this._state = STATE_KNOCK_DOWN;
         }
      }
      
      public function get maxHP() : int
      {
         return this._maxHP;
      }
      
      public function get MP() : int
      {
         return this._curMP;
      }
      
      public function set MP(n:int) : void
      {
         this._orgMP = this._curMP;
         this._curMP = n;
         this._avatarInfo.mp = this._curMP;
         this.updateHPMP();
      }
      
      public function get maxMP() : int
      {
         return this._maxMP;
      }
      
      public function get state() : String
      {
         return this._state;
      }
      
      public function get type() : String
      {
         return this._type;
      }
      
      public function get body() : AvatarBody
      {
         return this._avatarBody;
      }
      
      public function get petState() : int
      {
         return this._avatarInfo.petState;
      }
      
      public function get playRate() : int
      {
         return this._playRate;
      }
      
      public function set playRate(n:int) : void
      {
         this._playRate = n;
         this._avatarBody.playRate = this._playRate;
      }

      public function get battlePresentationBusy() : Boolean
      {
         if(this._pendingMotionCount > 0 || this._pendingFlyObjectCount > 0)
         {
            return true;
         }
         if(Boolean(this._playingEffMcList) && this._playingEffMcList.length > 0)
         {
            return true;
         }
         return Boolean(this._specialSkillList) && this._specialSkillList.length > 0;
      }
      
      private function onFlyObjectAttackDone(e:PlayModuleEvent) : void
      {
         var flyObjectModule:IFlyObjectPlayModule = e.target as IFlyObjectPlayModule;
         if(Boolean(flyObjectModule))
         {
            this.endFlyObject();
            flyObjectModule.removeEventListener(PlayModuleEvent.PLAY_DONE,this.onFlyObjectAttackDone);
            flyObjectModule.dispose();
            dispatchEvent(new Event(ActionOverEvent.EVENT_REMOTE_ATTACK_ON));
         }
      }
      
      private function onFlyObjectAttackDoneWithInjured(e:PlayModuleEvent) : void
      {
         var flyObjectModule:IFlyObjectPlayModule = e.target as IFlyObjectPlayModule;
         if(Boolean(flyObjectModule))
         {
            this.endFlyObject();
            flyObjectModule.removeEventListener(PlayModuleEvent.INTERNAL_PLAY_DONE,this.onFlyObjectAttackDoneWithInjured);
            flyObjectModule.targetAvatar.playHPChange(flyObjectModule.changeHP);
            flyObjectModule.targetAvatar.injured();
            flyObjectModule.dispose();
         }
      }
      
      public function get canCatch() : Boolean
      {
         return this._avatarInfo.canCatch;
      }
      
      private function clearSpecial(id:int = 0) : void
      {
         var specialSkill:ISpecialSkill = null;
         for each(specialSkill in this._specialSkillList)
         {
            specialSkill.destroy();
         }
         this._specialSkillList = [];
         if(id == 0)
         {
            id = int(this._currentPlaySkill);
         }
         this.dispatchEvent(new SkillOverEvent(id,SkillOverEvent.SKILL_PLAY_OVER));
      }

      private function beginBattleMotion() : void
      {
         ++this._pendingMotionCount;
      }

      private function endBattleMotion() : void
      {
         if(this._pendingMotionCount > 0)
         {
            --this._pendingMotionCount;
         }
      }

      private function beginFlyObject() : void
      {
         ++this._pendingFlyObjectCount;
      }

      private function endFlyObject() : void
      {
         if(this._pendingFlyObjectCount > 0)
         {
            --this._pendingFlyObjectCount;
         }
      }
      
      public function get acceptShowStateList() : Array
      {
         return this._acceptShowStateList;
      }
      
      public function get lastActionSeq() : int
      {
         return this._lastActionID;
      }
      
      public function set lastActionSeq(value:int) : void
      {
         this._lastActionID = value;
      }
      
      public function get curActionSeq() : int
      {
         return this._avatarBody.actionSeq;
      }
   }
}

