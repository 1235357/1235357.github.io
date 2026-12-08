// Own the disposal algorithm, not the record-specific rendering or acceptance.
export function createRecordPaneLifecycle({excluded=[]}={}) {
  const excludedNodes=new Set(excluded);
  function capture(nodes){
    return Array.from(nodes??[]).flatMap(node=>excludedNodes.has(node)?[]:
      [node,...capture(node.childNodes??node.children??[])]);
  }
  function scrubCaptured(nodes) {
    // Revoke each captured old node, never enumerate a newly rendered subtree.
    for (const node of nodes) {
      const tag=node.tagName?.toLowerCase();
      if(['button','input','select'].includes(tag))node.disabled=true;
      if(tag==='a'){node.removeAttribute('href');node.removeAttribute('download');}
      node.textContent='';
    }
  }
  function scrub(nodes) {scrubCaptured(capture(nodes));}
  function retire(previous,{host}={}) {
    if(!previous)return;
    previous.alive=false;
    const oldNodes=capture(host?host.children:previous.nodes);
    const entries=previous.entries;
    previous.entries=[];
    if(!host)previous.nodes=[];
    for(const entry of entries)entry.dispose();
    scrubCaptured(oldNodes);
  }
  return Object.freeze({retire,scrub});
}
