import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync('dist/insights/n8n-ai-workflow-webhook-validated-output/index.html', 'utf8');
const source = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)]
  .map(match => match[1]).find(script => script.includes('High-value analytics events'));
assert.ok(source, 'actual built consent-gated handler exists');
function click(href, { consent = 'granted', loaded = true, blockedStorage = false, tag = true } = {}) {
  const calls = [];
  let handler;
  class Element {
    closest() { return { getAttribute: () => href }; }
  }
  const location = new URL('https://ahmadrastibarzoki.ir/insights/n8n-ai-workflow-webhook-validated-output');
  vm.runInNewContext(source, {
    document: { addEventListener(type, cb) { assert.equal(type, 'click'); handler = cb; } },
    Element, URL, ANALYTICS_CONSENT_KEY: 'analytics_consent_v1',
    localStorage: { getItem() { if (blockedStorage) throw Error('blocked'); return consent; } },
    window: { location, __ga4Loaded: loaded, gtag: tag ? (...args) => calls.push(JSON.parse(JSON.stringify(args))) : undefined }
  });
  handler({ target: new Element() });
  return calls;
}
const checks = [
  ['https://www.pellebepelle.com/landing/?utm_source=test', 'course_enrollment_click', {course:'applied_ai_masterclass'}],
  ['/downloads/n8n-ai-workflow/n8n-ai-workflow.zip','tutorial_download_click',{tutorial:'n8n_ai_workflow',asset:'n8n-ai-workflow.zip'}],
  ['/downloads/n8n-ai-workflow/workflow.json','tutorial_download_click',{tutorial:'n8n_ai_workflow',asset:'workflow.json'}],
  ['/downloads/n8n-ai-workflow/README.txt','tutorial_download_click',{tutorial:'n8n_ai_workflow',asset:'README.txt'}],
  ['https://github.com/ahmadrastibarzoki/personal-website/tree/main/public/downloads/n8n-ai-workflow','tutorial_source_click',{tutorial:'n8n_ai_workflow'}],
  ['https://github.com/ahmadrastibarzoki/personal-website/blob/main/public/downloads/n8n-ai-workflow/mock_model.py','tutorial_source_click',{tutorial:'n8n_ai_workflow'}],
  ['https://github.com/ahmadrastibarzoki/applied-ai-masterclass','project_click',{project:'applied_ai_masterclass'}],
  ['https://github.com/ahmadrastibarzoki/ChatHandoffKit','project_click',{project:'chathandoffkit'}],
  ['https://x.com/AhmadRastiB','profile_click',{platform:'x'}],
  ['https://twitter.com/AhmadRastiB','profile_click',{platform:'x'}],
  ['/cv/Ahmad_Rasti_Barzoki_CV.pdf','cv_download',{asset:'public_cv'}],
  ['mailto:synthetic@example.test','contact_click',{channel:'email'}],
  ['https://doi.org/10.0000/example','publication_click',{destination:'doi'}],
  ['https://github.com/ahmadrastibarzoki/graph-anomaly-detection','project_click',{project:'graph_anomaly_detection'}],
  ['https://www.linkedin.com/in/example/','profile_click',{platform:'linkedin'}],
];
for (const [href,event,params] of checks) test(event+' '+href,()=>{
  const actual=click(href);
  assert.deepEqual(actual,[['event',event,{page_path:'/insights/n8n-ai-workflow-webhook-validated-output',...params}]]);
});
for (const [label,opts] of [
  ['no consent',{consent:null}],['denied',{consent:'denied'}],['not loaded',{loaded:false}],['storage blocked',{blockedStorage:true}],['tag absent',{tag:false}]
]) test(label,()=>{for(const [href] of checks)assert.deepEqual(click(href,opts),[])});
for(const href of ['https://example.test/downloads/n8n-ai-workflow/workflow.json','https://pellebepelle.com.example.test/landing/','https://www.pellebepelle.com/other','/downloads/n8n-ai-workflow/unknown.txt','https://x.com/ahmadrastib_other']) test('no new event '+href,()=>assert.deepEqual(click(href),[]));
