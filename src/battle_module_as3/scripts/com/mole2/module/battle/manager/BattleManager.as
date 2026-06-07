package com.mole2.module.battle.manager
{
   import com.mole2.core.battle.BattleProgressManager;
   import com.mole2.core.config.BattleActionListConfig;
   import com.mole2.core.data.JointActionIdData;
   import com.mole2.core.events.BattleActionListEvent;
   import com.mole2.core.events.BattleResultEvent;
   import com.mole2.core.events.BattleRoundDataSyncEvent;
   import com.mole2.core.events.SkillListEvent;
   import com.mole2.core.info.BattleActionConfigDataInfo;
   import com.mole2.core.info.BattleResultInfo;
   import com.mole2.core.info.BattleResultPVEInfo;
   import com.mole2.core.info.BattleResultPVPInfo;
   import com.mole2.core.type.ItemType;
   import com.mole2.core.type.ProfessionType;
   import com.mole2.core.type.battle.BattleResultType;
   import com.mole2.core.ui.UIApplyManager;
   import com.mole2.core.ui.dialogs.Alert;
   import com.mole2.core.utils.FilterLib;
   import com.mole2.module.battle.config.BattleFieldPosConfig;
   import com.mole2.module.battle.manager.UI.BattleUIManager;
   import com.mole2.module.battle.manager.UI.UIControl.AutoBattleControl;
   import com.mole2.module.battle.manager.UI.skillMenu.BattleSkillInfoManager;
   import com.mole2.module.battle.manager.actionPlayBack.BattleActionManager;
   import com.mole2.module.battle.manager.actionPlayBack.BattlePlayAccelerateManager;
   import com.mole2.module.battle.manager.avatar.BattleAvatarManager;
   import com.mole2.module.battle.model.AvatarModel;
   import com.mole2.module.battle.type.AvatarActionCommandType;
   import com.mole2.module.battle.type.AvatarActionDataType;
   import com.mole2.module.battle.type.CursorType;
   import com.mole2.module.battle.type.action.ActionApplyAvatarType;
   import com.mole2.module.battle.type.action.ActionApplyStatusType;
   import com.mole2.module.battle.type.action.ActionApplyTargetType;
   import com.mole2.module.battle.type.avatar.AvatarState;
   import com.mole2.module.battle.type.avatar.AvatarType;
   import flash.events.Event;
   import flash.events.MouseEvent;
   import flash.events.TimerEvent;
   import flash.utils.Timer;
   
   public class BattleManager
   {
      
      private static var _actionQueue:Array;
      
      private static var _nextRoundSkipActionQueue:Array;
      
      private static var _useActionID:uint;
      
      private static var _useActionLevel:uint;
      
      private static var _useItemId:uint;
      
      private static var _useItemType:uint;
      
      private static var _battleIsOver:Boolean;
      
      private static var _active:Boolean;
      
      private static var _battleRoundSyncInfo:Array;
      
      private static var _battleResultInfo:BattleResultInfo;
      
      private static var _isUseCapture:Boolean;
      
      private static var _aptCaptureAvatar:AvatarModel;
      
      private static var _dataBackCount:uint = 0;

      private static var _roundPlayDoneDelayTimer:Timer;

      private static var _beginUserOperationDelayTimer:Timer;

      private static const ROUND_PLAY_DONE_DELAY_MS:uint = 800;

      private static const BEGIN_USER_OPERATION_DELAY_MS:uint = 1000;
      
      public function BattleManager()
      {
         super();
      }
      
      private static function get useActionID() : uint
      {
         return _useActionID;
      }
      
      private static function set useActionID(value:uint) : void
      {
         _useActionID = value;
         if(_useActionID != 10 && _useActionID != 5010)
         {
            addPrompt();
         }
         else
         {
            removePrompt();
         }
      }
      
      public static function setup() : void
      {
         _active = true;
         _battleIsOver = false;
         _actionQueue = new Array();
         _nextRoundSkipActionQueue = new Array();
         BattleAvatarManager.addEventListener(BattleAvatarManager.EVENT_READY,onBattleAvatarManagerReady);
         BattleAvatarManager.initAvatars();
         BattleUIManager.setup();
         BattleSkillInfoManager.setup(BattleAvatarManager.selfFighterAvatar.avatarInfo.skillList,BattleAvatarManager.selfFighterAvatar.avatarInfo.petID);
         BattleAvatarManager.selfFighterAvatar.addEventListener(AvatarModel.EVENT_HPMP_UPDATE,onSelfAvatarHpMpUpdate);
         BattlePlayAccelerateManager.setup();
         BattleActionManager.addEventListener(BattleActionManager.EVENT_ROUND_PLAY_DONE,onRoundPlayDone);
         BattleProgressManager.addEventListener(BattleProgressManager.EVENT_BATTLE_BEGIN_OPERATE,BattleBeginNotice);
         BattleProgressManager.addEventListener(BattleProgressManager.EVENT_ROUND_ACTION_LIST_DATA,onBattleActionListData);
         BattleProgressManager.addEventListener(BattleProgressManager.EVENT_ROUND_DATA_SYNC,onBattleDataSync);
         BattleProgressManager.addEventListener(BattleProgressManager.EVENT_BATTLE_RESULT_DATA,onBattleResultData);
         BattleProgressManager.addEventListener(BattleProgressManager.EVENT_ROUND_ACT_NOTICE,onBattleRoundActNotice);
      }
      
      public static function clear() : void
      {
         if(_active)
         {
            clearActionQueue();
            clearSkipActionQueue();
            BattleActionManager.clearRound();
            BattlePlayAccelerateManager.clear();
            BattleProgressManager.removeEventListener(BattleProgressManager.EVENT_BATTLE_BEGIN_OPERATE,BattleBeginNotice);
            BattleProgressManager.removeEventListener(BattleProgressManager.EVENT_ROUND_ACTION_LIST_DATA,onBattleActionListData);
            BattleProgressManager.removeEventListener(BattleProgressManager.EVENT_ROUND_DATA_SYNC,onBattleDataSync);
            BattleProgressManager.removeEventListener(BattleProgressManager.EVENT_BATTLE_RESULT_DATA,onBattleResultData);
            BattleProgressManager.removeEventListener(BattleProgressManager.EVENT_ROUND_ACT_NOTICE,onBattleRoundActNotice);
            BattleAvatarManager.removeEventListener(BattleAvatarManager.EVENT_READY,onBattleAvatarManagerReady);
            BattleActionManager.removeEventListener(BattleActionManager.EVENT_ROUND_PLAY_DONE,onRoundPlayDone);
            BattleAvatarManager.selfFighterAvatar.removeEventListener(AvatarModel.EVENT_HPMP_UPDATE,onSelfAvatarHpMpUpdate);
            BattleAvatarManager.clear();
            BattleActionManager.clear();
            BattleLevelManager.clearLevel(BattleLevelManager.fighterLevel);
            BattleUIManager.clear();
            BattleUIManager.setCursor(CursorType.SYSTEM);
            _battleRoundSyncInfo = null;
            _battleResultInfo = null;
            _actionQueue = null;
            _nextRoundSkipActionQueue = null;
            clearRoundPlayDoneDelayTimer();
            clearBeginUserOperationDelayTimer();
            _isUseCapture = false;
            _active = false;
         }
      }
      
      private static function onBattleAvatarManagerReady(e:Event) : void
      {
         var avatar:AvatarModel = null;
         BattleProgressManager.battleResInitComplete();
         for each(avatar in BattleAvatarManager.avatarMap.getValues())
         {
            avatar.wait();
         }
      }
      
      private static function BattleBeginNotice(e:Event) : void
      {
         BattleLevelManager.setMouseEnable();
         BattleUIManager.beginUserOperation();
      }
      
      public static function sendUseCapture() : void
      {
         _isUseCapture = false;
         sendUseItem(_useItemId,_aptCaptureAvatar);
      }
      
      private static function onSelectMe(e:Event) : void
      {
         var aptAvatar:AvatarModel = null;
         var avatar:AvatarModel = null;
         if(BattleProgressManager.isWatchMode == false)
         {
            aptAvatar = _aptCaptureAvatar = e.target as AvatarModel;
            if(_isUseCapture && aptAvatar.canCatch)
            {
               _isUseCapture = false;
               BattleUIManager.setCursor(CursorType.NORMAL);
               BattleUIManager.showFighterCaptureItemPanel(aptAvatar.avatarInfo.race);
               return;
            }
            if(Boolean(BattleUIManager.accessUserSelectAvatar) && Boolean(aptAvatar) && (aptAvatar.canCatch || !_isUseCapture))
            {
               for each(avatar in BattleAvatarManager.avatarMap.getValues())
               {
                  avatar.removeSelectStyle();
               }
               if(_actionQueue.length > 1 && _actionQueue[0] == _actionQueue[1])
               {
                  aptAvatar.addSelectStyle();
               }
               BattleUIManager.setCursor(CursorType.NORMAL);
               if(checkCanApplyTarget(useActionID,aptAvatar))
               {
                  BattleUIManager.closeAllPanel();
                  removePrompt();
                  if(_useItemId == 0)
                  {
                     sendAction(useActionID,_useActionLevel,aptAvatar);
                  }
                  else
                  {
                     sendUseItem(_useItemId,aptAvatar);
                  }
               }
            }
         }
      }
      
      public static function selectFighterSkill(skillJointID:uint, skillLvel:uint) : void
      {
         var jointActionIdData:JointActionIdData = null;
         var skillID:uint = 0;
         var actionListConfig:BattleActionConfigDataInfo = null;
         var aptAvatar:AvatarModel = null;
         var avatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(avatar))
         {
            jointActionIdData = new JointActionIdData();
            jointActionIdData.initFromJointActionID(skillJointID);
            skillID = uint(jointActionIdData.actionID);
            actionListConfig = BattleActionListConfig.getAction(skillID,avatar.avatarInfo.weaponType);
            if(Boolean(actionListConfig))
            {
               useActionID = skillID;
               _useActionLevel = skillLvel;
               if(actionListConfig.applyTarget == ActionApplyTargetType.SELF)
               {
                  aptAvatar = getCurOperateAvatar();
                  sendAction(useActionID,_useActionLevel,aptAvatar);
               }
            }
            else
            {
               trace(skillJointID,avatar.avatarInfo.weaponType);
               Alert.show("您装备的武器与此技能不相符，不能使用此技能。");
            }
         }
      }
      
      public static function selectPetSkill(skillJointID:uint, skillLvel:uint) : void
      {
         var jointActionIdData:JointActionIdData = null;
         var skillID:uint = 0;
         var actionListConfig:BattleActionConfigDataInfo = null;
         var aptAvatar:AvatarModel = null;
         var avatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(avatar))
         {
            jointActionIdData = new JointActionIdData();
            jointActionIdData.initFromJointActionID(skillJointID);
            skillID = uint(jointActionIdData.actionID);
            actionListConfig = BattleActionListConfig.getAction(skillID);
            if(Boolean(actionListConfig))
            {
               useActionID = skillID;
               _useActionLevel = skillLvel;
               if(actionListConfig.applyTarget == ActionApplyTargetType.SELF)
               {
                  aptAvatar = getCurOperateAvatar();
                  sendAction(useActionID,_useActionLevel,aptAvatar);
               }
            }
         }
      }
      
      public static function selectFighterItem(itemID:uint) : void
      {
         _useItemId = itemID;
      }
      
      public static function selectFighterItemType(type:int) : void
      {
         _useItemType = type;
      }
      
      public static function selectCallPet(petID:int) : void
      {
         sendCallPet(petID);
      }
      
      public static function addAvatarMouseInterAction(avatar:AvatarModel) : void
      {
         avatar.addEventListener(AvatarModel.EVENT_OPERATION_SELECT_ME,onSelectMe);
         avatar.bodySp.addEventListener(MouseEvent.ROLL_OVER,onAvatarMouseOver);
         avatar.bodySp.addEventListener(MouseEvent.ROLL_OUT,onAvatarMouseOut);
      }
      
      public static function removeAvatarMouseInterAction(avatar:AvatarModel) : void
      {
         avatar.removeEventListener(AvatarModel.EVENT_OPERATION_SELECT_ME,onSelectMe);
         avatar.bodySp.removeEventListener(MouseEvent.ROLL_OVER,onAvatarMouseOver);
         avatar.bodySp.removeEventListener(MouseEvent.ROLL_OUT,onAvatarMouseOut);
      }
      
      public static function doAttack() : void
      {
         _useActionLevel = 1;
         var avatar:AvatarModel = getCurOperateAvatar();
         if(avatar.type == AvatarType.FIGHTER || avatar.type == AvatarType.PET_FIGHTER)
         {
            useActionID = AvatarActionDataType.INSTR_FIGHTER_ATTACK;
         }
         else
         {
            useActionID = AvatarActionDataType.INSTR_PET_ATTACK;
         }
      }
      
      public static function doStandBy() : void
      {
         var atkAvatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(atkAvatar))
         {
            if(atkAvatar.type == AvatarType.FIGHTER || atkAvatar.type == AvatarType.PET_FIGHTER)
            {
               sendAction(AvatarActionDataType.INSTR_FIGHTER_NONE,1);
            }
            else
            {
               sendAction(AvatarActionDataType.INSTR_PET_NONE,1);
            }
            BattleUIManager.closeAllPanel();
         }
      }
      
      public static function doAllStandBy() : void
      {
         while(_actionQueue.length > 0)
         {
            doStandBy();
         }
      }
      
      public static function doSkill() : void
      {
         var atkAvatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(atkAvatar))
         {
            if(atkAvatar.type == AvatarType.FIGHTER || atkAvatar.type == AvatarType.PET_FIGHTER)
            {
               if(!BattleUIManager.fighterActionLimit)
               {
                  BattleUIManager.showFighterSkillPanel();
               }
            }
            else
            {
               BattleUIManager.showPetSkillPanel();
            }
         }
      }
      
      public static function doDefense() : void
      {
         var avatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(avatar))
         {
            if(avatar.state == AvatarModel.STATE_NORMAL)
            {
               if(avatar.type == AvatarType.FIGHTER || avatar.type == AvatarType.PET_FIGHTER)
               {
                  sendAction(AvatarActionDataType.INSTR_FIGHTER_DEFANSE,1);
               }
               else
               {
                  sendAction(AvatarActionDataType.INSTR_PET_DEFANSE,1);
               }
            }
         }
      }
      
      public static function doChangePos() : void
      {
         var atkAvatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(atkAvatar))
         {
            if(atkAvatar.type == AvatarType.FIGHTER || atkAvatar.type == AvatarType.PET_FIGHTER)
            {
               sendAction(AvatarActionDataType.INSTR_FIGHTER_CHANGE_POS,1);
            }
            else
            {
               sendAction(AvatarActionDataType.INSTR_PET_CHANGE_POS,1);
            }
         }
      }
      
      public static function doCallPet() : void
      {
         if(!BattleUIManager.fighterActionLimit)
         {
            if(_actionQueue.length > 0)
            {
               BattleUIManager.showPetChangePanel();
            }
         }
      }
      
      public static function doEscape() : void
      {
         var atkAvatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(atkAvatar))
         {
            if(atkAvatar.state == AvatarModel.STATE_NORMAL)
            {
               sendAction(AvatarActionDataType.INSTR_FIGHTER_ESCAPE,1);
            }
         }
      }
      
      public static function doItem() : void
      {
         if(_actionQueue.length > 0)
         {
            BattleUIManager.showFighterItemPanel();
         }
      }
      
      public static function doCaptureItem() : void
      {
         if(!BattleUIManager.fighterActionLimit)
         {
            if(_actionQueue.length > 0)
            {
               BattleUIManager.setItemCursor();
            }
         }
      }
      
      public static function sendAidePetCall() : void
      {
         sendAction(12,1);
      }
      
      public static function sendAutoBattle() : void
      {
         var i:int = 0;
         var queueLength:uint = _actionQueue.length;
         if(Boolean(queueLength))
         {
            for(i = 0; i < queueLength; i++)
            {
               sendAction(AvatarActionCommandType.AUTO_BATTLE_COMMAND,1);
            }
            _actionQueue = [];
            BattleUIManager.endUserOperation();
         }
      }
      
      private static function sendAction(actionID:int, actionLevel:uint, aptAvatar:AvatarModel = null) : void
      {
         var aptIsOpponent:int = 0;
         var aptPos:int = 0;
         var nextAtkAvatar:AvatarModel = null;
         var atkAvatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(atkAvatar))
         {
            aptIsOpponent = 0;
            aptPos = -1;
            if(Boolean(aptAvatar))
            {
               if(aptAvatar.isSelfMember)
               {
                  aptIsOpponent = 0;
               }
               else
               {
                  aptIsOpponent = 1;
               }
               aptPos = int(aptAvatar.avatarInfo.posIdx);
            }
            if(atkAvatar.type == AvatarType.FIGHTER || atkAvatar.type == AvatarType.PET_FIGHTER)
            {
               BattleProgressManager.sendAction(atkAvatar.avatarInfo.petID,aptIsOpponent,aptPos,actionID,actionLevel);
               if(!(actionID == AvatarActionDataType.INSTR_FIGHTER_ATTACK || actionID == AvatarActionDataType.INSTR_FIGHTER_DEFANSE || actionID == AvatarActionDataType.INSTR_FIGHTER_ESCAPE || actionID == AvatarActionDataType.INSTR_FIGHTER_NONE))
               {
                  BattleUIManager.fighterActionLimit = true;
               }
               if(actionID > 100)
               {
                  if(actionID == 701)
                  {
                     BattleUIManager.fighterLastUseSkill = false;
                  }
                  else
                  {
                     BattleUIManager.isRoundSkill = true;
                     BattleUIManager.fighterLastUseSkill = true;
                  }
                  if(actionID == 101)
                  {
                     if(_actionQueue.length > 1)
                     {
                        nextAtkAvatar = _actionQueue[1];
                        if(Boolean(nextAtkAvatar))
                        {
                           if(nextAtkAvatar.type == AvatarType.FIGHTER || nextAtkAvatar.type == AvatarType.PET_FIGHTER)
                           {
                              addAvatarToSkipActionQueue(atkAvatar);
                           }
                        }
                     }
                  }
               }
               else
               {
                  BattleUIManager.fighterLastUseSkill = false;
               }
            }
            else if(atkAvatar.type == AvatarType.PET)
            {
               if(actionID == 5008 || actionID == 5005 || actionID == 5010 || actionID == 5701)
               {
                  UIApplyManager.dispatchEvent(new Event(SkillListEvent.EVENT_SKILLLIST_STATUS_RESET_PET));
               }
               BattleProgressManager.sendAction(atkAvatar.avatarInfo.petID,aptIsOpponent,aptPos,actionID,actionLevel);
            }
            nextAvatarAction();
         }
      }
      
      private static function sendUseItem(itemID:int, aptAvatar:AvatarModel) : void
      {
         var aptIsOpponent:int = 0;
         var aptPos:int = 0;
         if(Boolean(aptAvatar))
         {
            aptIsOpponent = -1;
            aptPos = -1;
            if(Boolean(aptAvatar))
            {
               if(aptAvatar.isSelfMember)
               {
                  aptIsOpponent = 0;
               }
               else
               {
                  aptIsOpponent = 1;
               }
               aptPos = int(aptAvatar.avatarInfo.posIdx);
            }
            if(_useItemType == ItemType.CAPTURE)
            {
               BattleProgressManager.sendUseCaptureItem(aptIsOpponent,aptPos,itemID);
            }
            else
            {
               BattleProgressManager.sendUseItem(aptIsOpponent,aptPos,itemID);
            }
            BattleUIManager.fighterActionLimit = true;
            BattleUIManager.fighterLastUseSkill = true;
            BattleUIManager.clearItemSelect();
            nextAvatarAction();
         }
      }
      
      private static function sendCallPet(petID:uint) : void
      {
         BattleProgressManager.sendCallPet(petID);
         BattleUIManager.fighterActionLimit = true;
         BattleUIManager.fighterLastUseSkill = true;
         nextAvatarAction();
      }
      
      private static function nextAvatarAction() : void
      {
         BattleUIManager.setAllBtnDisable();
         BattleUIManager.removeActorIcon();
         shiftActionQueue();
         if(_actionQueue.length > 0)
         {
            BattleUIManager.putActorIcon();
         }
         else
         {
            BattleUIManager.endUserOperation();
         }
      }
      
      public static function readyToAccessOperate() : void
      {
         var avatar:AvatarModel = null;
         var isSkipAction:Boolean = false;
         var curOperatorAvatar:AvatarModel = null;
         var invalidSkillList:Array = null;
         var invalidSkillID:uint = 0;
         if(_actionQueue.length > 0)
         {
            avatar = getCurOperateAvatar();
            if(avatar.type == AvatarType.FIGHTER || avatar.type == AvatarType.PET_FIGHTER)
            {
               BattleSkillInfoManager.setup(BattleAvatarManager.selfFighterAvatar.avatarInfo.skillList,BattleAvatarManager.selfFighterAvatar.avatarInfo.petID);
               useActionID = AvatarActionDataType.INSTR_FIGHTER_ATTACK;
            }
            else
            {
               BattleSkillInfoManager.setup(BattleAvatarManager.selfPetAvatar.avatarInfo.skillList,BattleAvatarManager.selfPetAvatar.avatarInfo.petID);
               useActionID = AvatarActionDataType.INSTR_PET_ATTACK;
            }
            BattleUIManager.setOperateType(avatar.type);
            BattleUIManager.setBtnStyle(avatar.type);
            isSkipAction = false;
            if(avatar.avatarInfo.invalidSkillArr.length != 0)
            {
               invalidSkillList = avatar.avatarInfo.invalidSkillArr;
               if(invalidSkillList.length >= BattleSkillInfoManager.skillTotal + BattleUIManager.skillTotal)
               {
                  isSkipAction = true;
               }
               else
               {
                  for each(invalidSkillID in invalidSkillList)
                  {
                     BattleSkillInfoManager.addInvalidSkill(invalidSkillID);
                  }
                  BattleUIManager.setForgetSkillList(BattleSkillInfoManager.invalidSkillHashMap);
               }
            }
            curOperatorAvatar = getCurOperateAvatar();
            if(_nextRoundSkipActionQueue.indexOf(avatar) >= 0 || isSkipAction || curOperatorAvatar.hasAcceptState(AvatarState.STONE))
            {
               removeAvatarToSkipActionQueue(avatar);
               doStandBy();
            }
         }
      }
      
      private static function onBattleActionListData(e:BattleActionListEvent) : void
      {
         var roundActionList:Array = e.data.fighterActionInfoList;
         if(roundActionList.length > 0)
         {
            BattleUIManager.debugWrite(BattleProgressManager.battleRoundActionListString);
            BattleActionManager.clearRound();
            BattleActionManager.initRound(roundActionList);
         }
         BattleUIManager.removeAllThinkIcons();
         removePrompt();
         if(BattleProgressManager.isWatchMode)
         {
            BattleUIManager.setBattleWatchWaitPanelVisible(false);
         }
      }
      
      private static function onBattleDataSync(e:BattleRoundDataSyncEvent) : void
      {
         _battleRoundSyncInfo = e.data;
         ++_dataBackCount;
         if(_dataBackCount == 2)
         {
            roundPlayDone();
            _dataBackCount = 0;
         }
         else if(_battleIsOver)
         {
            trace("onBattleDataSync----回合一");
            roundPlayDone();
            _dataBackCount = 0;
         }
      }
      
      private static function onBattleRoundActNotice(e:Event) : void
      {
         var avatarID:String = null;
         for each(avatarID in BattleProgressManager.curRoundActedAvatarList)
         {
            BattleUIManager.removeThinkIcon(avatarID);
         }
      }
      
      private static function onBattleResultData(e:BattleResultEvent) : void
      {
         _battleResultInfo = e.resultInfo;
         clearActionQueue();
         _battleIsOver = true;
         BattleUIManager.debugWrite("[收到服务器战斗结算数据]");
         trace("/** 收到服务器战斗结算数据 */");
         if(BattleProgressManager.battleStartInfo.isPK == 1)
         {
            BattleProgressManager.autoBattleState = AutoBattleControl.REAL_STATE;
         }
      }
      
      private static function onRoundPlayDone(e:Event) : void
      {
         delayRoundPlayDoneSignal();
      }

      private static function delayRoundPlayDoneSignal() : void
      {
         if(_roundPlayDoneDelayTimer == null)
         {
            _roundPlayDoneDelayTimer = new Timer(ROUND_PLAY_DONE_DELAY_MS,1);
            _roundPlayDoneDelayTimer.addEventListener(TimerEvent.TIMER_COMPLETE,onRoundPlayDoneDelayComplete);
         }
         _roundPlayDoneDelayTimer.reset();
         _roundPlayDoneDelayTimer.start();
      }

      private static function onRoundPlayDoneDelayComplete(e:TimerEvent) : void
      {
         if(!_active)
         {
            return;
         }
         if(BattleActionManager.isPlaying)
         {
            delayRoundPlayDoneSignal();
            return;
         }
         acceptRoundPlayDoneSignal();
      }

      private static function acceptRoundPlayDoneSignal() : void
      {
         ++_dataBackCount;
         if(_dataBackCount == 2)
         {
            roundPlayDone();
            _dataBackCount = 0;
         }
         else if(_battleIsOver)
         {
            trace("onRoundPlayDone----回合一");
            roundPlayDone();
            _dataBackCount = 0;
         }
      }

      private static function clearRoundPlayDoneDelayTimer() : void
      {
         if(_roundPlayDoneDelayTimer != null)
         {
            _roundPlayDoneDelayTimer.stop();
            _roundPlayDoneDelayTimer.removeEventListener(TimerEvent.TIMER_COMPLETE,onRoundPlayDoneDelayComplete);
            _roundPlayDoneDelayTimer = null;
         }
      }

      private static function delayBeginUserOperation() : void
      {
         if(_beginUserOperationDelayTimer == null)
         {
            _beginUserOperationDelayTimer = new Timer(BEGIN_USER_OPERATION_DELAY_MS,1);
            _beginUserOperationDelayTimer.addEventListener(TimerEvent.TIMER_COMPLETE,onBeginUserOperationDelayComplete);
         }
         _beginUserOperationDelayTimer.reset();
         _beginUserOperationDelayTimer.start();
      }

      private static function onBeginUserOperationDelayComplete(e:TimerEvent) : void
      {
         if(!_active || _battleIsOver)
         {
            return;
         }
         if(BattleActionManager.isPlaying)
         {
            delayBeginUserOperation();
            return;
         }
         BattleUIManager.beginUserOperation();
         if(BattleProgressManager.isWatchMode)
         {
            BattleUIManager.setBattleWatchWaitPanelVisible(true);
         }
      }

      private static function clearBeginUserOperationDelayTimer() : void
      {
         if(_beginUserOperationDelayTimer != null)
         {
            _beginUserOperationDelayTimer.stop();
            _beginUserOperationDelayTimer.removeEventListener(TimerEvent.TIMER_COMPLETE,onBeginUserOperationDelayComplete);
            _beginUserOperationDelayTimer = null;
         }
      }
      
      private static function roundPlayDone() : void
      {
         var showResultPanel:Boolean = false;
         var battleResultPVPInfo:BattleResultPVPInfo = null;
         var battleResultPVEInfo:BattleResultPVEInfo = null;
         BattleAvatarManager.syncAllAvatarData(_battleRoundSyncInfo);
         if(_battleIsOver)
         {
            if(Boolean(_battleResultInfo))
            {
               trace("roundPlayDone---");
               showResultPanel = true;
               battleResultPVPInfo = _battleResultInfo as BattleResultPVPInfo;
               if(Boolean(battleResultPVPInfo))
               {
                  showResultPanel = Boolean(battleResultPVPInfo.canShow);
               }
               battleResultPVEInfo = _battleResultInfo as BattleResultPVEInfo;
               if(Boolean(battleResultPVEInfo))
               {
                  if(battleResultPVEInfo.battleResult == BattleResultType.LOSE && battleResultPVEInfo.battleFlag == 1)
                  {
                     showResultPanel = false;
                  }
               }
               if(BattleProgressManager.isWatchMode)
               {
                  showResultPanel = false;
               }
               if(showResultPanel)
               {
                  UIApplyManager.showBattleResultPanel(_battleResultInfo);
               }
               if(_battleResultInfo.flyToMapID > 0)
               {
                  BattleProgressManager.setFlyToMapID(_battleResultInfo.flyToMapID);
               }
            }
            BattleProgressManager.dispatchEvent(new Event(BattleProgressManager.EVENT_BATTLE_EXIT));
         }
         else
         {
            delayBeginUserOperation();
         }
      }
      
      private static function onSelfAvatarHpMpUpdate(e:Event) : void
      {
         BattleUIManager.updateSelfHpMpDisplay();
      }
      
      public static function getCurOperateAvatar() : AvatarModel
      {
         var avatar:AvatarModel = null;
         if(_actionQueue.length > 0)
         {
            avatar = _actionQueue[0] as AvatarModel;
            if(Boolean(avatar))
            {
               return avatar;
            }
         }
         return null;
      }
      
      private static function checkCanApplyTarget(actionID:uint, targetAvatar:AvatarModel) : Boolean
      {
         var actionConfigDataInfo:BattleActionConfigDataInfo = null;
         var targetPass:Boolean = false;
         var avatarPass:Boolean = false;
         var statusPass:Boolean = false;
         var distancePass:Boolean = false;
         var atkFrontAvatar:AvatarModel = null;
         var targetFrontAvatar:AvatarModel = null;
         var atkAvatar:AvatarModel = getCurOperateAvatar();
         if(Boolean(atkAvatar))
         {
            if(atkAvatar.type == AvatarType.PET && useActionID == AvatarActionDataType.INSTR_FIGHTER_ATTACK)
            {
               return false;
            }
            if(_useItemId != 0)
            {
               if(_useItemType == ItemType.CAPTURE)
               {
                  actionID = 6;
               }
               else
               {
                  actionID = 4;
               }
            }
            actionConfigDataInfo = BattleActionListConfig.getAction(actionID,atkAvatar.avatarInfo.weaponType);
            if(Boolean(actionConfigDataInfo))
            {
               targetPass = false;
               switch(actionConfigDataInfo.applyTarget)
               {
                  case ActionApplyTargetType.ALL:
                     targetPass = true;
                     break;
                  case ActionApplyTargetType.ALL_EXCEPT_SELF:
                     targetPass = targetAvatar != atkAvatar;
                     break;
                  case ActionApplyTargetType.ALL_PAL:
                     targetPass = targetAvatar.isSelfMember;
                     break;
                  case ActionApplyTargetType.ALL_OPPONENT:
                     targetPass = !targetAvatar.isSelfMember;
                     break;
                  case ActionApplyTargetType.ALL_PAL_EXCEPT_SELF:
                     targetPass = targetAvatar.isSelfMember && targetAvatar != atkAvatar;
                     break;
                  case ActionApplyTargetType.SELF:
                     targetPass = targetAvatar == atkAvatar;
               }
               avatarPass = false;
               switch(actionConfigDataInfo.applyAvatar)
               {
                  case ActionApplyAvatarType.ALL:
                     avatarPass = true;
                     break;
                  case ActionApplyAvatarType.FIGHTER:
                     avatarPass = targetAvatar.type == AvatarType.FIGHTER || targetAvatar.type == AvatarType.PET_FIGHTER;
                     break;
                  case ActionApplyAvatarType.PET:
                     avatarPass = targetAvatar.type == AvatarType.PET;
                     break;
                  case ActionApplyAvatarType.MONSTER:
                     avatarPass = targetAvatar.type == AvatarType.MONSTER;
                     break;
                  case ActionApplyAvatarType.PET_MONSTER:
                     avatarPass = targetAvatar.type == AvatarType.PET || targetAvatar.type == AvatarType.MONSTER;
               }
               statusPass = false;
               switch(actionConfigDataInfo.applyStatus)
               {
                  case ActionApplyStatusType.ALL:
                     statusPass = true;
                     break;
                  case ActionApplyStatusType.NORMAL:
                     statusPass = targetAvatar.state == AvatarModel.STATE_NORMAL;
                     break;
                  case ActionApplyStatusType.KNOCK_DOWN:
                     statusPass = targetAvatar.state == AvatarModel.STATE_KNOCK_DOWN;
               }
               distancePass = true;
               if(!actionConfigDataInfo.isRemote)
               {
                  if(atkAvatar.avatarInfo.profession != ProfessionType.PRO_KUANG)
                  {
                     if(atkAvatar.isSelfMember != targetAvatar.isSelfMember)
                     {
                        if(atkAvatar.avatarInfo.posIdx >= 5 && targetAvatar.avatarInfo.posIdx >= 5)
                        {
                           atkFrontAvatar = BattleAvatarManager.getAvatarByPos(atkAvatar.avatarInfo.posIdx - 5,atkAvatar.isSelfMember);
                           targetFrontAvatar = BattleAvatarManager.getAvatarByPos(targetAvatar.avatarInfo.posIdx - 5,targetAvatar.isSelfMember);
                           if(Boolean(atkFrontAvatar) && Boolean(targetFrontAvatar))
                           {
                              if(atkFrontAvatar.state == AvatarModel.STATE_NORMAL && targetFrontAvatar.state == AvatarModel.STATE_NORMAL)
                              {
                                 distancePass = false;
                              }
                           }
                        }
                     }
                  }
               }
               return targetPass && avatarPass && statusPass && distancePass;
            }
         }
         return false;
      }
      
      private static function addPrompt() : void
      {
         var avatar:AvatarModel = null;
         removePrompt();
         var isMember:Boolean = false;
         for each(avatar in BattleAvatarManager.avatarMap.getValues())
         {
            if(checkCanApplyTarget(useActionID,avatar) && !avatar.avatarInfo.isSelfMember)
            {
               isMember = true;
               break;
            }
         }
         for each(avatar in BattleAvatarManager.avatarMap.getValues())
         {
            if(isMember)
            {
               if(!avatar.avatarInfo.isSelfMember)
               {
                  if(checkCanApplyTarget(useActionID,avatar))
                  {
                     if(BattleProgressManager.battleType == BattleProgressManager.BATTLE_NORMAL || avatar.type == AvatarType.PET)
                     {
                        avatar.showPrompt();
                     }
                  }
               }
            }
            else if(checkCanApplyTarget(useActionID,avatar))
            {
               if(BattleProgressManager.battleType == BattleProgressManager.BATTLE_NORMAL || avatar.type == AvatarType.PET)
               {
                  avatar.showPrompt();
               }
            }
         }
      }
      
      private static function removePrompt() : void
      {
         var avatar:AvatarModel = null;
         for each(avatar in BattleAvatarManager.avatarMap.getValues())
         {
            avatar.hidePrompt();
         }
      }
      
      private static function onAvatarMouseOver(e:MouseEvent) : void
      {
         var atkAvatar:AvatarModel = null;
         var actionConfigDataInfo:BattleActionConfigDataInfo = null;
         var targetAmount:uint = 0;
         var inRangeAvatarPosIdxList:Array = null;
         var targetIsSelfMember:Boolean = false;
         var avatar:AvatarModel = null;
         var aptAvatar:AvatarModel = e.currentTarget.parent as AvatarModel;
         aptAvatar.body.body.filters = [FilterLib.glow_0x00A8FF];
         if(Boolean(aptAvatar) && (aptAvatar.canCatch || !_isUseCapture))
         {
            if(_actionQueue.length > 0)
            {
               if(checkCanApplyTarget(useActionID,aptAvatar))
               {
                  atkAvatar = getCurOperateAvatar();
                  actionConfigDataInfo = BattleActionListConfig.getAction(useActionID,atkAvatar.avatarInfo.weaponType);
                  targetAmount = uint(actionConfigDataInfo.targetAmount);
                  inRangeAvatarPosIdxList = BattleFieldPosConfig.getTargetAmountPosIdxList(aptAvatar.avatarInfo.posIdx,targetAmount);
                  if(Boolean(inRangeAvatarPosIdxList))
                  {
                     targetIsSelfMember = aptAvatar.isSelfMember;
                     for each(avatar in BattleAvatarManager.avatarMap.getValues())
                     {
                        if(avatar.isSelfMember == targetIsSelfMember)
                        {
                           if(inRangeAvatarPosIdxList.indexOf(avatar.avatarInfo.posIdx) >= 0)
                           {
                              avatar.addSelectStyle();
                           }
                        }
                     }
                     if(!_isUseCapture)
                     {
                        BattleUIManager.setCursor(CursorType.SELECT);
                     }
                  }
               }
            }
            BattleUIManager.showAvatarProp(aptAvatar);
         }
         else if(!aptAvatar.canCatch)
         {
            BattleUIManager.setCursor(CursorType.NOCAPTURE);
         }
      }
      
      private static function onAvatarMouseOut(e:MouseEvent) : void
      {
         var avatar:AvatarModel = null;
         var aptAvatar:AvatarModel = e.currentTarget.parent as AvatarModel;
         aptAvatar.body.body.filters = [];
         if(Boolean(aptAvatar))
         {
            if(_actionQueue.length > 0)
            {
               for each(avatar in BattleAvatarManager.avatarMap.getValues())
               {
                  avatar.removeSelectStyle();
               }
            }
            BattleUIManager.showAvatarProp(null);
         }
         if(!_isUseCapture)
         {
            BattleUIManager.setCursor(CursorType.NORMAL);
         }
         else
         {
            BattleUIManager.setCursor(CursorType.CAPTURE);
         }
      }
      
      public static function addAvatarToActionQueue(avatar:AvatarModel) : void
      {
         _actionQueue.push(avatar);
      }
      
      private static function shiftActionQueue() : void
      {
         _actionQueue.shift();
      }
      
      public static function clearActionQueue() : void
      {
         if(_actionQueue.length > 0)
         {
            _actionQueue.splice(0,_actionQueue.length);
         }
      }
      
      public static function addAvatarToSkipActionQueue(avatar:AvatarModel) : void
      {
         _nextRoundSkipActionQueue.push(avatar);
      }
      
      private static function removeAvatarToSkipActionQueue(avatar:AvatarModel) : void
      {
         for(var i:int = 0; i < _nextRoundSkipActionQueue.length; i++)
         {
            if(_nextRoundSkipActionQueue[i] == avatar)
            {
               _nextRoundSkipActionQueue.splice(i,1);
               return;
            }
         }
      }
      
      private static function clearSkipActionQueue() : void
      {
         if(_nextRoundSkipActionQueue.length > 0)
         {
            _nextRoundSkipActionQueue.splice(0,_nextRoundSkipActionQueue.length);
         }
      }
      
      public static function get actionQueue() : Array
      {
         return _actionQueue;
      }
      
      public static function get isUseCapture() : Boolean
      {
         return _isUseCapture;
      }
      
      public static function set isUseCapture(b:Boolean) : void
      {
         _isUseCapture = b;
      }
      
      public static function get active() : Boolean
      {
         return _active;
      }
   }
}

