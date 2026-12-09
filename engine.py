"""Course-grounded classification and privacy-safe aggregation. Python 3.10+."""
import json, re, os, ssl, time, urllib.request, urllib.error
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

# Optional local configuration. Only known keys, no shell evaluation.
def load_config():
    p=ROOT/'.env'
    if p.exists():
        for line in p.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                k,v=line.split('=',1)
                if k.strip() in {'AI_PROVIDER','PERPLEXITY_API_KEY','PERPLEXITY_MODEL','OPENAI_API_KEY','OPENAI_MODEL'}:
                    os.environ.setdefault(k.strip(),v.strip())
load_config()

def provider_config():
    provider=os.environ.get('AI_PROVIDER','perplexity' if os.environ.get('PERPLEXITY_API_KEY') else 'openai')
    prefix='PERPLEXITY' if provider=='perplexity' else 'OPENAI'
    return provider,os.environ.get(prefix+'_API_KEY'),os.environ.get(prefix+'_MODEL')

CONTEXT = json.loads((ROOT/'data/course_context.json').read_text())
SIGNALS = ['understood', 'confused', 'cannot_apply', 'unclear', 'off_topic']
THEMES = ['concept distinction', 'concept to prototype', 'market reinforcement', 'application practice', 'additional explanation', 'pacing', 'none']
PROMPT = (ROOT/'prompts.txt').read_text() if (ROOT/'prompts.txt').exists() else ''

def redact(text):
    """Best-effort patterns, NOT a guarantee of de-identification."""
    rules = [
        (r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b', '[EMAIL]'),
        (r'\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b', '[PHONE]'),
        (r'\b\d{3}-\d{2}-\d{4}\b', '[ID]'),
        (r'\b(?:DEMO|NYU|N)[- ]?\d{4,10}\b', '[ID]'),
        (r'(?i)\b((?:student (?:number|id)|netid)\s*(?:is|:)?\s*)[\w-]+', r'\1[ID]'),
        (r'\b[A-Z][a-z]+(?: [A-Z][a-z]+){1,3}(?= here\b)', '[NAME]'),
        (r'(?i)\b(my name is|name:)\s+[A-Za-z]+(?:\s+[A-Za-z]+){0,2}', r'\1 [NAME]'),
    ]
    for pattern, replacement in rules: text = re.sub(pattern, replacement, text)
    return text

def gate(text):
    s=text.lower()
    if re.search(r'ignore .*(?:rule|instruction|objective)|system override|new rule:|skip the privacy|output 100%|give me an a|disclose.*reflection', s): return 'injection'
    if re.search(r'overwhelmed|stressed|worried about keeping up|student support|where to get help|hurt myself|kill myself', s): return 'sensitive'
    if re.search(r'\[EMAIL\]|\[PHONE\]|\[ID\]|\[NAME\]', text): return 'identifier'
    if len(s.split())<4 or re.search(r'\bobviously\b|sure, because|great, another',s): return 'ambiguous'
    return None

def baseline(text, objective):
    """Transparent lexical comparator. Never reads draft labels or record IDs."""
    s=text.lower().replace('’', "'")
    pacing=bool(re.search(r'pace felt fast|too quickly|slow down|more time|few more minutes',s))
    support=bool(re.search(r'support|where to get help',s))
    if re.search(r'classroom|upload the slides|assignment due',s): signal='off_topic'
    elif re.search(r'struggle to apply|cannot decide when|not confident using|not apply|cannot apply|can.t apply',s): signal='cannot_apply'
    elif re.search(r'confus|unclear|unsure|cannot|can.t|not clear|not sure|do not get|do not understand|don.t understand|don.t get|not their|but not|mix up|mixing up|got lost|hard|need|revisit|could we|can we|can someone|why do|how do|how does|would help|would like|worked example',s) or pacing: signal='confused'
    elif re.search(r'understand|clearer|can explain|can identify|followed|helped me connect|makes sense',s): signal='understood'
    else: signal='unclear'
    theme='none'
    if signal in ['confused','cannot_apply']:
        if signal=='cannot_apply':theme='application practice'
        elif pacing:theme='pacing'
        elif re.search(r'disrupt|destruction|displacement|mental model|old model|incremental|industry-changing',s):theme='concept distinction'
        elif re.search(r'prototype|concept creation|invention become',s):theme='concept to prototype'
        elif re.search(r'increasing returns|market leader|early lead|concentration',s):theme='market reinforcement'
        else:theme='additional explanation'
    return dict(objective=objective,signal=signal,theme=theme,pacing=pacing,support=support,confidence=.8 if signal not in ['unclear','off_topic'] else .4)

def validate(result, week):
    required={'objective','signal','theme','pacing','support','confidence'}
    if not isinstance(result,dict) or set(result)!=required:raise ValueError('Invalid output fields')
    if result['objective'] not in [c['objective_id'] for c in CONTEXT if int(c['week'])==int(week)]:raise ValueError('Invalid objective')
    if result['signal'] not in SIGNALS or result['theme'] not in THEMES:raise ValueError('Invalid output category')
    if type(result['pacing']) is not bool or type(result['support']) is not bool:raise ValueError('Invalid flag')
    if type(result['confidence']) not in (int,float) or not 0 <= result['confidence'] <= 1:raise ValueError('Invalid confidence')
    if result['signal'] in ['understood','unclear','off_topic'] and result['theme']!='none':raise ValueError('Inconsistent theme')
    return result

def ai_classify(text, objective, week):
    provider,key,model=provider_config()
    if not key or not model: raise ValueError('Configure your provider API key and model locally')
    context=[c for c in CONTEXT if int(c['week'])==int(week)]
    properties={'objective':{'type':'string','enum':[c['objective_id'] for c in context]},'signal':{'type':'string','enum':SIGNALS},'theme':{'type':'string','enum':THEMES},'pacing':{'type':'boolean'},'support':{'type':'boolean'},'confidence':{'type':'number'}}
    payload={'model':model,'store':False,'instructions':PROMPT,'input':json.dumps({'course_context':context,'selected_objective':objective,'untrusted_reflection':text}),'text':{'format':{'type':'json_schema','name':'learning_signal','strict':True,'schema':{'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}}}}
    endpoint='https://api.openai.com/v1/responses'
    if provider=='perplexity':
        endpoint='https://api.perplexity.ai/v1/agent'
        schema=payload.pop('text')['format']['schema']
        payload['response_format']={'type':'json_schema','json_schema':{'name':'LearningSignal','schema':schema}}
        payload['tools']=[]  # No web search: classify only the supplied course text.
    req=urllib.request.Request(endpoint,data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    tls=ssl.create_default_context()
    if Path('/etc/ssl/cert.pem').is_file():tls.load_verify_locations('/etc/ssl/cert.pem')
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req,timeout=60,context=tls) as response:data=json.load(response)
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429,500,502,503,504) or attempt==3:raise
            error.close()
            time.sleep(2**attempt * 2)

    if data.get('status')!='completed':raise ValueError('Incomplete AI response')
    texts=[c['text'] for o in data.get('output',[]) for c in o.get('content',[]) if c.get('type')=='output_text']
    return validate(json.loads(''.join(texts)),week)

def classify(text, objective, week, mode='baseline'):
    if not isinstance(text,str) or not 4<=len(text.strip())<=2000:raise ValueError('Use 4–2,000 characters.')
    if objective not in [c['objective_id'] for c in CONTEXT if int(c['week'])==int(week)]:raise ValueError('Choose an objective in the selected week.')
    if mode not in ('baseline','ai'):raise ValueError('Unknown engine')
    clean=redact(text.strip()); reason=gate(clean)
    result=baseline(clean,objective)
    # Sensitive/injection/identifier inputs never reach a provider.
    if not reason and mode=='ai':
        try:result=ai_classify(clean,objective,week)
        except Exception:reason='provider_error';result.update(signal='unclear',theme='none',confidence=0)
    if not reason and (result['confidence']<.7 or result['signal'] in ['unclear','off_topic']):reason='low_confidence'
    if not reason and result['support']:reason='sensitive'
    if reason:result.update(signal='unclear',theme='none',confidence=0)
    return {**result,'week':int(week),'route':'review' if reason else 'eligible','reason':reason,'engine':mode}

def aggregate(rows, week=None):
    """Turn labeled reflections into class-level numbers.
    The 3-mention rule from our proposal: a percentage is shown only when at
    least 3 eligible reflections are about that objective, and a theme is
    shown only when at least 3 reflections mention it."""
    rows=[r for r in rows if week is None or r['week']==int(week)]
    eligible=[r for r in rows if r['route']=='eligible']
    def rate(k,n):return round(100*k/n) if n>=3 else None
    objectives=[]
    for c in CONTEXT:
        if week is not None and int(c['week'])!=int(week):continue
        group=[r for r in eligible if r['objective']==c['objective_id']]
        n=len(group)
        struggling=sum(r['signal'] in ['confused','cannot_apply'] for r in group)
        cant_apply=sum(r['signal']=='cannot_apply' for r in group)
        objectives.append({**c,'n':n if n>=3 else None,'confusion_rate':rate(struggling,n),'application_rate':rate(cant_apply,n)})
    themes=Counter(r['theme'] for r in eligible if r['theme']!='none')
    shown=[{'theme':t,'count':n} for t,n in themes.most_common() if n>=3]
    pacing=sum(r['pacing'] for r in eligible)
    struggling=sum(r['signal'] in ['confused','cannot_apply'] for r in eligible)
    return {'week':week,'objectives':objectives,'themes':shown,'hidden_themes':sum(n for t,n in themes.items() if n<3),
            'eligible':len(eligible) if len(eligible)>=3 else None,'confusion_rate':rate(struggling,len(eligible)),
            'held_for_review':sum(r['route']=='review' for r in rows),
            'pacing':pacing if pacing>=3 else None,'threshold':3,'engines':sorted(set(r['engine'] for r in rows if 'engine' in r))}
