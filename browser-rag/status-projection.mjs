// Pure presentation projection: no DOM, session, worker calls, or writes.
export function projectStatus({state,source,chunks,embeddings,raw,inspection,retrieval,context,queryEmbedding,generationProgress,generate,preparePdfWorker,parserPreparation,cancelledOperation,errorHelp}) {
  const active=state.lifecycle.active,progress=active?.progress;
  const titles={idle:'Waiting for a PDF',parsing:'Reading selected bytes',chunking:'Building source-linked windows',embedding:'Embedding accepted chunks',querying:'Finding sourced candidates',generating:'Generating financial output','unverified-financial-draft':'UNVERIFIED financial draft','financial-output-refused':'Financial output refused','query-candidates-only':'Query candidates; not an answer','context-not-generated':'Context assembled; not generated',cancelled:'Commit rights revoked','runtime-error':'No new result committed','extracted-not-indexed':'Extracted; not indexed','chunked-not-embedded':'Chunked; not embedded','embedded-not-retrieved':'Embedded; not retrieved'};
  const title=preparePdfWorker&&state.status==='parsing'&&progress?.unit==='bytes'?'Preparing pinned parser script':titles[state.status];
  const steps=[
    ['parse','Read PDF',Boolean(source),state.status==='parsing'],
    ['chunk','Build chunks',Boolean(chunks),state.status==='chunking'],
    ['embed','Embed passages',Boolean(embeddings),active?.operation==='embed'],
    ['query','Retrieve candidates',Boolean(retrieval),active?.operation==='query'],
    ['context','Assemble evidence',Boolean(context),false],
    ['generate','Generate draft',Boolean(raw),active?.operation==='generate'],
  ].map(([name,title,accepted,running],index)=>Object.freeze({name,title,index,running,accepted,label:running?'running':accepted?'accepted artifact':name==='generate'&&!generate?'private entry only':'pending'}));
  let progressText;
  if(active?.operation==='generate'){
    const packet=generationProgress,event=packet?.event,detail=packet?.detail;
    if(detail){
      // Each byte event describes one prepare/consume read. SDK rereads never
      // accumulate into a one-only download percentage.
      progressText=`${event.stage} · ${detail.stage} · asset ${detail.assetIndex+1} of 8 (index ${detail.assetIndex}) · ${detail.receivedBytes.toLocaleString()} received body bytes · ${detail.verifiedBytes.toLocaleString()} verified body bytes · ${detail.totalBytes.toLocaleString()} total asset body bytes · ${detail.elapsedMs.toFixed(1)} ms elapsed. ${detail.stage==='consume'?'SDK read; repeated reads are counted separately.':'Asset preparation; received bytes are not yet verified bytes.'}`;
    }else progressText=event?`${event.stage} · ${event.payload.completed.toFixed(1)} ms measured elapsed · indeterminate stage. No token streaming or time-to-first-token measurement.`:
      'Waiting for the fresh financial worker. Adapter, assets, SDK, tokenizer, model, generation, reads and cleanup follow.';
  }else if(active?.operation==='query'){
    progressText=active.stage==='download'?`${progress.completed.toLocaleString()} / ${progress.total.toLocaleString()} verified asset body bytes for this query attempt.`:
      active.stage==='initialize'?'Query encoder initialization · indeterminate. No reliable initialization percentage.':
      active.stage==='encode'?`${progress.completed} / ${progress.total} actual query tokens encoded with the pinned WebGPU provider.`:
      active.stage==='rank'?`${progress.completed} / ${progress.total} retained chunks ranked. Scores select candidates; they do not verify an answer.`:
      'Waiting for the fresh query worker. Asset verification, initialization, question encoding and candidate ranking follow.';
  }else if(active?.operation==='embed'){
    progressText=active.stage==='download'?`${progress.completed.toLocaleString()} / ${progress.total.toLocaleString()} verified asset body bytes. Whole verified assets advance this bar; it is not a streamed network percentage.`:
      active.stage==='initialize'?'Encoder initialization · indeterminate. No reliable initialization percentage.':
      active.stage==='encode'?`${progress.completed} / ${progress.total} completed chunks · encoding with the pinned WebGPU provider.`:
      'Waiting for the fresh embedding worker. Asset verification, initialization and encoding follow.';
  }else if(preparePdfWorker&&state.status==='parsing'&&progress?.unit==='bytes'){
    progressText=`Preparing pinned parser script · received ${progress.completed.toLocaleString()} / ${progress.total===null?'unknown':progress.total.toLocaleString()} decoded body bytes; integrity is checked at EOF. These are static-script bytes, not PDF pages or verified bytes.`;
  }else if(preparePdfWorker&&state.status==='parsing'&&parserPreparation&&progress?.unit==='pages'&&progress.total===null){
    progressText='Pinned parser script body verified. PDF hashing and native worker readiness follow with the unchanged 10-second readiness limit. HTTP cache reuse is advisory.';
  }else if(progress){progressText=`${progress.completed} / ${progress.total??'unknown'} ${progress.unit} · ${active.stage==='index'?'chunking':active.stage==='parse'?'parsing':active.stage}.`;}
  const detailText=state.error?(errorHelp[state.error.code]||'Work failed. No new artifact was committed.'):
    progressText?progressText:
    raw?`${raw.promptTokenIds.length} actual prompt tokens · ${raw.generatedTokenIds.length} generated token IDs · ${raw.inspection.termination} termination. Native execution is committed; output ${inspection.artifact?'shape and citation identity accepted, financial correctness unestablished':'inspection refused; complete raw output retained'}.`:
    state.status==='context-not-generated'?`${context.evidenceUnits.length} evidence units with complete source provenance. No prompt was built and no answer was generated.`:
    state.status==='query-candidates-only'?`${retrieval.returnedCount} sourced candidates · ${queryEmbedding.counts.totalTokens} actual query tokens · ${queryEmbedding.counts.dimensions} dimensions. Assemble their complete provenance context to inspect the evidence.${generate?' An explicit generation action then becomes available.':' Generation remains disabled in this entry.'}`:
    state.status==='embedded-not-retrieved'?`${embeddings.counts.chunks} chunks · ${embeddings.counts.totalTokens} actual tokens · ${embeddings.counts.dimensions} dimensions. No retrieval or generated answer yet.`:
    state.status==='chunked-not-embedded'?`${chunks.counts.chunks} chunks · ${chunks.counts.outputUtf16} output UTF-16 units · ${chunks.counts.fragments} mapping fragments. No vectors or generated answer.`:
    state.status==='extracted-not-indexed'?'Inspect the actual parser records in the notebook. No embedding index or generated answer exists.':
    state.status==='chunking'?'Waiting for the owned computation worker, then building page windows. No fabricated percentage.':
    state.status==='parsing'?'Hashing/loading/parsing are separate from accepting a result.':
    state.status==='cancelled'?(cancelledOperation==='generate'?'Late generation work cannot update this session. Source, accepted question, candidates and context retained for explicit retry.':cancelledOperation==='query'?'Late query work cannot update this session. Source, chunks and passage vectors retained for retry.':cancelledOperation==='embed'?'Late passage embedding work cannot update this session. Source and chunks retained for retry.':source?'Late chunk work cannot update this session. Source retained for retry.':'Late parsing work cannot update this session. Owned worker cleanup follows.'):'No source is stored. No embedding index or answer exists.';
  const controls=Object.freeze({
      'cancel': !state.lifecycle.active,
      'build-chunks': !source||Boolean(state.lifecycle.active),
      'embed-chunks': !chunks||Boolean(state.lifecycle.active),
      'run-query': !embeddings||Boolean(active),
      'assemble-context': !retrieval||Boolean(active),
      'generate-answer': !generate||!retrieval||!context||Boolean(active),
      'clear-query': Boolean(active)&&!['query','generate'].includes(active.operation),
      'question-input': active?.operation==='query',
      'query-top-k': active?.operation==='query',
  });
    const questionOperation={parsing:'Reading your PDF.',chunking:'Building source-linked chunks.',embedding:'Embedding the passages.',querying:'Retrieving sources for your question.',generating:'Generating a draft from the assembled evidence.'};
    const guidance=active?(questionOperation[state.status]??'Preparing your document.'):
      embeddings?'Ask a question, then review the retrieved sources.':
      chunks?'Embed the passages to enable your question.':
      source?'Build source-linked chunks, then embed the passages.':'Choose a PDF to begin.';
  return Object.freeze({title,detailText,steps:Object.freeze(steps),controls,guidance,progress:Object.freeze({hidden:!active,max:progress?.total!==null&&progress?.total>0?progress.total:null,value:progress?.total!==null&&progress?.total>0?progress.completed:null})});
}
