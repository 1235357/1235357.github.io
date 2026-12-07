// This binding authorizes a presentation callback only. Session owns acceptance.
export function createQueryInspectionBinding({readOwner,readAction,ownsOwner,isIdle,onRender,onRevoke}) {
  let current=null;
  function revoke(){current=null;onRevoke();}
  function isCurrent(binding){
    return binding!==null&&binding!==undefined&&current===binding&&binding.nonce===readAction()
      &&ownsOwner(binding.owner)&&isIdle();
  }
  function sync(){
    const owner=readOwner();
    if(owner===null||owner.retrieval===null||!ownsOwner(owner)||!isIdle()){revoke();return;}
    const nonce=readAction();
    if(current?.owner===owner&&current.nonce===nonce)return;
    const binding=Object.freeze({owner,nonce});
    current=binding;
    onRender(binding);
  }
  return Object.freeze({revoke,isCurrent,sync});
}
