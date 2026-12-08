import test from 'node:test';
import assert from 'node:assert/strict';
import {projectStatus} from '../status-projection.mjs';
const base={source:null,chunks:null,embeddings:null,raw:null,inspection:null,retrieval:null,context:null,queryEmbedding:null,generate:false,preparePdfWorker:false,parserPreparation:false,errorHelp:{}};
const state=(status,active=null,error=null)=>({status,lifecycle:{active},error});
const view=(status,active=null,extra={})=>projectStatus({...base,state:state(status,active),...extra});
test('idle projection is immutable and cannot enable unaccepted work',()=>{
 const x=view('idle');
 assert.equal(x.title,'Waiting for a PDF');assert.equal(x.controls['run-query'],true);
 assert.equal(x.controls['build-chunks'],true);assert.equal(x.progress.hidden,true);
 assert.ok(Object.isFrozen(x)&&Object.isFrozen(x.controls)&&Object.isFrozen(x.steps[0]));
});
test('accepted chunks do not enable query, and active progress uses its true unit',()=>{
 const x=view('chunked-not-embedded',null,{source:{},chunks:{counts:{chunks:2,outputUtf16:451,fragments:16}}});
 assert.equal(x.controls['embed-chunks'],false);assert.equal(x.controls['run-query'],true);
 const y=view('embedding',{operation:'embed',stage:'encode',progress:{completed:1,total:2,unit:'chunks'}},{source:{},chunks:{}});
 assert.equal(y.controls['run-query'],true);assert.deepEqual(y.progress,{hidden:false,max:2,value:1});
 assert.match(y.detailText,/1 \/ 2 completed chunks/);
 assert.equal(y.steps.find(s=>s.name==='embed').running,true);
});
test('a cancelled query with retained artifact describes revocation, never an answer',()=>{
 const x=view('cancelled',null,{source:{},chunks:{},embeddings:{},cancelledOperation:'query'});
 assert.match(x.detailText,/Late query work cannot update/);assert.equal(x.controls['run-query'],false);
 assert.equal(x.steps.find(s=>s.name==='query').accepted,false);
});
