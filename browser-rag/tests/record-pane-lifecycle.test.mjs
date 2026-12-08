import test from 'node:test';
import assert from 'node:assert/strict';
import {createRecordPaneLifecycle} from '../record-pane-lifecycle.mjs';
const node=(tagName,children=[])=>({tagName,children,textContent:'old',disabled:false,removed:[],removeAttribute(attr){this.removed.push(attr)}});
test('owner loses rights before disposer; reentrant new host content remains untouched',()=>{
 const oldButton=node('BUTTON'),oldAnchor=node('A'),newButton=node('BUTTON');
 const host={children:[oldButton,oldAnchor]};
 const owner={alive:true,entries:[{dispose(){assert.equal(owner.alive,false);assert.equal(owner.entries.length,0);host.children=[newButton]}}]};
 const p=createRecordPaneLifecycle();p.retire(owner,{host});
 assert.equal(oldButton.disabled,true);assert.deepEqual(oldAnchor.removed,['href','download']);
 assert.equal(newButton.disabled,false);assert.equal(newButton.textContent,'old');
});
test('owned nodes are detached from tracking before cleanup and excluded shared hosts are preserved',()=>{
 const old=node('DIV',[node('INPUT')]),excluded=node('DIV',[node('BUTTON')]);
 const owner={alive:true,nodes:[old,excluded],entries:[{dispose(){assert.deepEqual(owner.nodes,[])}}]};
 const pane=createRecordPaneLifecycle({excluded:[excluded]});pane.retire(owner);
 assert.equal(owner.alive,false);assert.equal(old.children[0].disabled,true);
 assert.equal(excluded.textContent,'old');assert.equal(excluded.children[0].disabled,false);
 pane.retire(owner); // repeated retirement is harmless
});
