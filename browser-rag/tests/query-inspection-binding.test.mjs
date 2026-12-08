import test from 'node:test';
import assert from 'node:assert/strict';
import {createQueryInspectionBinding} from '../query-inspection-binding.mjs';
const setup=()=>{
 let owner={retrieval:{same:'result'}},nonce=1,idle=true,last,revokeCalls=0,renderCalls=0;
 const c=createQueryInspectionBinding({readOwner:()=>owner,readAction:()=>nonce,ownsOwner:o=>o===owner,isIdle:()=>idle,onRender:b=>{last=b;renderCalls++},onRevoke:()=>{revokeCalls++}});
 return {c,binding:()=>last,advance:()=>nonce++,replace:()=>owner={retrieval:owner.retrieval},busy:()=>idle=false,counts:()=>[renderCalls,revokeCalls]};
};
test('identical accepted data cannot resurrect the old owner binding',()=>{
 const h=setup();h.c.sync();const old=h.binding();
 assert.equal(h.c.isCurrent(old),true);h.replace();
 assert.equal(h.c.isCurrent(old),false);h.c.sync();
 assert.notEqual(h.binding(),old);assert.equal(h.c.isCurrent(h.binding()),true);
});
test('action identity revokes old callback even before rendering new binding',()=>{
 const h=setup();h.c.sync();const old=h.binding();h.c.sync();assert.deepEqual(h.counts(),[1,0]);
 h.advance();assert.equal(h.c.isCurrent(old),false);h.c.sync();
 assert.equal(h.c.isCurrent(h.binding()),true);assert.equal(h.c.isCurrent(old),false);
});
test('active work and explicit revocation suppress inspection',()=>{
 const h=setup();h.c.sync();const old=h.binding();h.busy();
 assert.equal(h.c.isCurrent(old),false);h.c.sync();assert.deepEqual(h.counts(),[1,1]);
 h.c.revoke();assert.equal(h.c.isCurrent(old),false);assert.equal(h.c.isCurrent(null),false);
});
