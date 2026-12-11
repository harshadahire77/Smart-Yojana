import React,{useMemo,useState,useEffect,useRef} from 'react';import {Link,useNavigate,useParams,useSearchParams} from 'react-router-dom';import {Search,ArrowRight,ArrowLeft,Bookmark,FileCheck,UserRound,CheckCircle2,SlidersHorizontal,Send,ExternalLink,LayoutGrid,List,Plus,MessageCircle,Copy} from 'lucide-react';import toast from 'react-hot-toast';import {categories} from '../data/schemes';import {PageTitle,SchemeCard,Notice,Empty,Status} from '../components/UI';import {api, request} from '../services/api';
import {useSchemeDetails} from '../services/useSchemes';
import {safeUrl} from '../services/schemeApi';
function CatalogueStatus({catalog}) {
  if (catalog.status === 'loading') return <div className="panel" role="status">Loading government schemes…</div>;
  if (catalog.status === 'error') return <div className="panel"><p role="alert">Could not load government schemes. Check that FastAPI is running.</p><button className="button secondary" onClick={catalog.retry}>Retry</button></div>;
  return null;
}
function SchemeGrid({rows,saved,onSave,list=false}) {return <div className={`scheme-grid ${list?'list-view':''}`}>{rows.map(s=><SchemeCard key={s.id} scheme={s} saved={saved.includes(s.id)} onSave={onSave}/>)}</div>}
// Public hybrid search; abort superseded requests and never present stale results.
function useDirectorySearch(query, state) {
  const [revision, setRevision] = useState(0);
  const [remote, setRemote] = useState({key: null, status: 'loading', data: null});
  const key = JSON.stringify([query, state, revision]);
  const valid = query.length >= 2 && query.length <= 200;
  useEffect(() => {
    if (!valid) return;
    const controller = new AbortController();
    setRemote({key, status: 'loading', data: null});
    async function load() {
      try {
        const {data} = await api.get('/api/search/hybrid', {
          params: {q: query, ...(state ? {state} : {}), limit: 50},
          signal: controller.signal,
          timeout: 120000,
        });
        if (controller.signal.aborted) return;
        if (data?.success !== true || data.model_version !== 'hybrid-rrf-v1' ||
            !['ready', 'no_matches'].includes(data.status) ||
            !['hybrid', 'lexical_fallback'].includes(data.retrieval_mode) ||
            data.vector_available !== (data.retrieval_mode === 'hybrid') ||
            !Array.isArray(data.results) || data.total !== data.results.length ||
            (data.status === 'ready') !== (data.results.length > 0) ||
            !data.results.every(item => item && typeof item.scheme?.id === 'string' &&
              typeof item.scheme.name === 'string' && typeof item.scheme.category === 'string' &&
              item.scheme.is_active === true && item.scheme.is_verified === true &&
              Number.isFinite(item.relevance_score) && item.relevance_score >= 0 && item.relevance_score <= 100 &&
              ['hybrid', 'lexical', 'semantic'].includes(item.retrieval_source) &&
              Array.isArray(item.matched_terms) && item.matched_terms.every(t => typeof t === 'string') &&
              Array.isArray(item.reasons) && item.reasons.every(r => typeof r === 'string'))) {
          throw new Error('Invalid hybrid search response');
        }
        setRemote({key, status: 'ready', data});
      } catch (error) {
        if (!controller.signal.aborted) setRemote({key, status: 'error', data: null});
      }
    }
    load();
    return () => controller.abort();
  }, [query, state, key, valid]);
  const current = !query ? {status: 'idle', data: null} : !valid ? {status: 'invalid', data: null} :
    remote.key === key ? remote : {status: 'loading', data: null};
  return {...current, retry: () => setRevision(v => v + 1)};
}

export function Directory({catalog, saved, onSave}) {
  const [params, setParams] = useSearchParams();
  const q = (params.get('q') || '').trim();
  const cat = params.get('category') || '';
  const scope = params.get('scope') || '';
  const state = params.get('state') || '';
  const [draft, setDraft] = useState(q);
  const [list, setList] = useState(false);
  const [filters, setFilters] = useState(false);
  const [sort, setSort] = useState('default');
  const [page, setPage] = useState(1);
  const search = useDirectorySearch(q, state);
  useEffect(() => { setDraft(q); }, [q]);
  useEffect(() => { setPage(1); }, [q, cat, scope, state, sort]);

  function update(k, v) {
    const p = new URLSearchParams(params);
    v ? p.set(k, v) : p.delete(k);
    setParams(p);
    setPage(1);
  }
  function submit(e) {
    e.preventDefault();
    const value = draft.trim();
    if (value && value.length < 2) return;
    if (value === q && value) search.retry();
    else update('q', value);
  }
  function clearAll() {
    setDraft(''); setParams({}); setPage(1); setSort('default');
  }
  const searching = Boolean(q);
  const source = searching ? (search.data?.results || []) : catalog.schemes.map(scheme => ({scheme}));
  const results = source.filter(({scheme: s}) =>
    (!cat || s.category === cat) && (!scope || s.scope === scope) &&
    (!state || s.scope === 'central' || (s.state || '').trim().toLowerCase() === state.trim().toLowerCase()));
  if (sort === 'name') results.sort((a,b) => a.scheme.name.localeCompare(b.scheme.name));
  const pages = Math.max(1, Math.ceil(results.length / 12));
  const current = Math.min(page, pages);
  const ready = searching ? search.status === 'ready' : catalog.status === 'ready';
  const categoryOptions = [...new Set([...catalog.categories, ...source.map(x => x.scheme.category), ...(cat ? [cat] : [])])].sort();

  return <div className="wrap section">
    <PageTitle eyebrow="DISCOVER" title="Explore schemes" description="Describe your needs in ordinary words, or browse government schemes by category and location."/>
    <Notice>Search ranks published scheme information by relevance, not eligibility. Confirm current requirements with official sources. Do not include private identity or financial details in your search.</Notice>
    <div className="directory">
      <aside className={`filters ${filters ? 'open' : ''}`}>
        <div className="card-top"><h3>Filters</h3><button className="text-link" onClick={clearAll}>Clear all</button></div>
        <label>Category<select value={cat} onChange={e => update('category', e.target.value)}><option value="">All categories</option>{categoryOptions.map(x => <option key={x}>{x}</option>)}</select></label>
        <label>Government level<select value={scope} onChange={e => update('scope', e.target.value)}><option value="">All levels</option><option value="central">Central</option><option value="state">State</option></select></label>
        <label>State or union territory<select value={state} onChange={e => update('state', e.target.value)}><option value="">All states</option>{[...new Set([...states, ...(state ? [state] : [])])].map(x => <option key={x}>{x}</option>)}</select></label>
        <p className="muted">State selection includes central schemes unless you select State only.</p>
      </aside>
      <div>
        <form className="search-tools" onSubmit={submit}>
          <div className="field-search"><Search size={19}/><input aria-label="Natural-language scheme search" value={draft} maxLength={200} onChange={e => setDraft(e.target.value)} placeholder="e.g. Financial assistance for farmers"/></div>
          <button type="submit" className="button primary" disabled={draft.trim().length === 1}>Search</button>
          <button type="button" className="icon-btn filter-toggle" aria-label="Toggle filters" aria-expanded={filters} onClick={() => setFilters(!filters)}><SlidersHorizontal/></button>
          <button type="button" className="icon-btn" aria-label="Toggle list view" aria-pressed={list} onClick={() => setList(!list)}>{list ? <LayoutGrid/> : <List/>}</button>
        </form>
        <div className="suggestions" aria-label="Example searches">
          {['Scholarships for college students', 'Financial assistance for farmers', 'Skill development for artisans', 'छात्रों के लिए छात्रवृत्ति', 'शेतकऱ्यांसाठी आर्थिक मदत'].map(example => <button key={example} type="button" onClick={() => {setDraft(example); update('q', example);}}>{example}</button>)}
          {searching && <button type="button" onClick={() => {setDraft(''); update('q','');}}>Clear search</button>}
        </div>
        {!searching && <CatalogueStatus catalog={catalog}/>}
        {searching && search.status === 'loading' && <div className="panel" role="status">Searching published government schemes using hybrid retrieval…</div>}
        {searching && search.status === 'invalid' && <div className="panel" role="alert">Enter a search query between 2 and 200 characters.</div>}
        {searching && search.status === 'error' && <div className="panel"><p role="alert">Search is unavailable. Check that FastAPI is running, then retry.</p><button className="button secondary" onClick={search.retry}>Retry search</button></div>}
        {ready && <>
          {searching && <div className="panel">
            <p className="eyebrow">INTELLIGENT HYBRID SEARCH</p>
            <p>Results for <strong>{q}</strong></p>
            {search.data.retrieval_mode === 'hybrid' ? (
              <p><strong>Search mode:</strong> Lexical and semantic retrieval</p>
            ) : (
              <p role="status"><strong>Keyword search fallback:</strong>{' '}{search.data.fallback_reason || 'Semantic search is temporarily unavailable. Showing keyword-based results.'}</p>
            )}
            {search.data.detected_intent && <p>Detected category: <strong>{search.data.detected_intent}</strong></p>}
            {search.data.retrieval_mode === 'hybrid' && search.data.accepted_semantic_candidates === 0 && <p className="muted">No semantic candidates met the current similarity threshold.</p>}
            <p className="muted">Model: {search.data.model_version}. Showing up to 50 ranked matches before category and government-level filters.</p>
            <p className="muted">Ranking scores indicate relative retrieval order, not eligibility or approval probability.</p>
          </div>}
          <div className="card-top result-count"><span role="status">{results.length} government schemes</span><select aria-label="Sort schemes" value={sort} onChange={e => setSort(e.target.value)}><option value="default">{searching ? 'Most relevant' : 'Default order'}</option><option value="name">Name A–Z</option></select></div>
          {results.length ? <>
            {searching ? <div className={`scheme-grid ${list ? 'list-view' : ''}`}>
              {results.slice((current-1)*12,current*12).map(item => <div key={item.scheme.id}>
                <SchemeCard scheme={item.scheme} saved={saved.includes(item.scheme.id)} onSave={onSave}/>
                <div className="panel">
                  <div className="card-top"><strong>Search ranking score</strong><strong>{item.relevance_score.toFixed(2)}/100</strong></div>
                  <div className="progress" role="progressbar" aria-label="Search ranking score" aria-valuemin={0} aria-valuemax={100} aria-valuenow={item.relevance_score}><span style={{width: `${item.relevance_score}%`}}/></div>
                  <p><strong>Retrieved by:</strong>{' '}{item.retrieval_source === 'hybrid' ? 'Keyword and semantic search' : item.retrieval_source === 'semantic' ? 'Semantic search' : 'Keyword search'}</p>
                  {Number.isFinite(item.lexical_score) && <p className="muted">Lexical score: {item.lexical_score.toFixed(2)}/100</p>}
                  {Number.isFinite(item.semantic_similarity) && <p className="muted">Semantic cosine similarity: {item.semantic_similarity.toFixed(3)}</p>}
                  {item.intent_match === true && <p className="muted">Matches your detected search category.</p>}
                  {item.matched_terms.length > 0 && <p className="muted">Matched terms: {item.matched_terms.join(', ')}</p>}
                  {item.reasons.length > 0 && <details><summary>Why this scheme appears</summary><ul>{item.reasons.map((reason, index) => <li key={index}>{reason}</li>)}</ul></details>}
                  <p className="muted">Eligibility not checked.</p>
                  <Link className="text-link" to={`/eligibility?scheme=${encodeURIComponent(item.scheme.id)}`}>Check eligibility <ArrowRight size={17}/></Link>
                </div>
              </div>)}
            </div> : <SchemeGrid rows={results.slice((current-1)*12,current*12).map(x => x.scheme)} saved={saved} onSave={onSave} list={list}/>}
            {pages > 1 && <div className="card-top"><button className="button secondary" disabled={current===1} onClick={() => setPage(current-1)}>Previous</button><span>Page {current} of {pages}</span><button className="button secondary" disabled={current===pages} onClick={() => setPage(current+1)}>Next</button></div>}
          </> : <div className="panel"><h3>No matching schemes</h3><p>Try different search terms or remove a filter. No results does not mean you are ineligible for government schemes.</p><button className="button secondary" onClick={clearAll}>Clear search and filters</button></div>}
        </>}
      </div>
    </div>
  </div>;
}

export function Details({saved,onSave}) {
  const {id}=useParams(); const {scheme:s,status,retry}=useSchemeDetails(id);
  if(status==='missing')return <div className="wrap section"><Empty title="Scheme not found">This record is not currently published.</Empty></div>;
  if(status!=='ready')return <div className="wrap section"><CatalogueStatus catalog={{status,retry}}/></div>;
  const official=safeUrl(s.official_url),apply=safeUrl(s.application_url);
  const sources=Array.isArray(s.sources)?s.sources.filter(x=>safeUrl(x.source_url)):[];
  return <div className="wrap section"><Link to="/schemes" className="text-link"><ArrowLeft size={17}/> Back to schemes</Link><PageTitle eyebrow={s.category.toUpperCase()} title={s.name} description={`${s.scope==='central'?'Central':s.state||'State'} • ${s.department||s.ministry||'Government scheme'}`}/><Notice>{s.disclaimer||'Check the official government source before applying. Publication is not proof that applications are open.'}</Notice><div className="detail-grid"><div><section className="panel"><h2>Overview</h2><p>{s.description}</p></section><section className="panel"><h2>Benefits</h2><p>{s.benefits||'See the official source for benefits.'}</p></section><section className="panel"><h2>Eligibility and required documents</h2><p>Preliminary eligibility screening is available. Review the official scheme guidelines for all conditions and documents.</p><Link to="/eligibility" className="text-link">Check eligibility <ArrowRight size={17}/></Link></section><section className="panel"><h2>Application information</h2><p>{s.application_deadline?`Recorded deadline: ${s.application_deadline}. Confirm on the official portal.`:'Application dates have not been confirmed in this catalogue.'}</p>{s.last_verified_at&&<p>Record reviewed: {new Date(s.last_verified_at).toLocaleDateString('en-IN')}</p>}</section><section className="panel"><h2>Official sources</h2>{sources.length?<ul>{sources.map(x=><li key={x.source_url}><a href={safeUrl(x.source_url)} target="_blank" rel="noreferrer">{x.source_name||x.source_url} <ExternalLink size={14}/></a></li>)}</ul>:<p>See the official scheme link.</p>}</section></div><aside className="panel sticky"><h3>Next steps</h3><button className="button secondary full" onClick={()=>onSave(id)}><Bookmark size={17}/>{saved.includes(id)?'Remove saved scheme':'Save scheme'}</button>{official&&<a className="button secondary full" href={official} target="_blank" rel="noreferrer">Official information <ExternalLink size={16}/></a>}{apply&&<a className="button primary full" href={apply} target="_blank" rel="noreferrer">Visit application portal <ExternalLink size={16}/></a>}</aside></div></div>
}
const states = ['Andaman and Nicobar Islands','Andhra Pradesh','Arunachal Pradesh','Assam','Bihar','Chandigarh','Chhattisgarh','Dadra and Nagar Haveli and Daman and Diu','Delhi','Goa','Gujarat','Haryana','Himachal Pradesh','Jammu and Kashmir','Jharkhand','Karnataka','Kerala','Ladakh','Lakshadweep','Madhya Pradesh','Maharashtra','Manipur','Meghalaya','Mizoram','Nagaland','Odisha','Puducherry','Punjab','Rajasthan','Sikkim','Tamil Nadu','Telangana','Tripura','Uttar Pradesh','Uttarakhand','West Bengal'];
const questions = [
  {key:'state', label:'Where do you live?', opts:states, select:true},
  {key:'age', label:'What is your age in years?', type:'age'},
  {key:'occupation', label:'What best describes you?', opts:['Student','Farmer','Employed','Self-employed','Retired','Unemployed','Other']},
  {key:'education', label:'What is your education level?', opts:['No formal education','Primary','Secondary','Higher secondary','Diploma','Undergraduate','Postgraduate','Other']},
  {key:'annual_income', label:'Annual household income in rupees (optional)', type:'income'},
  {key:'interest', label:'What support are you looking for?', opts:categories.map(x=>x.name)},
];

function ProfileStatus({status, retry}) {
  if (status === 'loading') return <div className="panel" role="status">Loading your saved profile…</div>;
  return <div className="panel"><p role="alert">Your profile could not be loaded. Check that FastAPI is running, then try again.</p><button className="button secondary" onClick={retry}>Retry</button></div>;
}

export function Onboarding(props) {
  if (props.profileStatus !== 'ready') return <div className="wrap section wizard-wrap"><ProfileStatus status={props.profileStatus} retry={props.retryProfile}/></div>;
  return <ProfileWizard {...props}/>;
}

function ProfileWizard({profile, setProfile, cloudProfile, catalog}) {
  const [step,setStep] = useState(0), [draft,setDraft] = useState(()=>({...profile}));
  const [saving,setSaving] = useState(false), [error,setError] = useState('');
  const nav=useNavigate(), q=questions[step];
  const value=draft[q.key] ?? '';
  const choices=q.key==='interest'?[...new Set([...q.opts,...(catalog?.categories||[])])]:q.opts;
  const options=choices && value !== '' && !choices.includes(value) ? [...choices,value] : choices;
  function change(v) { setDraft(old=>({...old,[q.key]:v})); setError(''); }
  async function next(skip=false) {
    if(saving) return;
    const updated={...draft,[q.key]:skip ? null : value};
    if(!skip && String(value).trim()==='') {setError('Choose an answer or select Skip.');return;}
    if(!skip && q.type==='age' && (!/^\d+$/.test(String(value)) || Number(value)>120)) {setError('Enter a whole number from 0 to 120.');return;}
    if(!skip && q.type==='income' && !/^\d{1,12}(\.\d{1,2})?$/.test(String(value))) {setError('Enter a non-negative amount in rupees, with up to two decimal places.');return;}
    setDraft(updated); setError('');
    if(step < questions.length-1) {setStep(step+1);return;}
    setSaving(true);
    try {
      await setProfile(updated);
      toast.success(cloudProfile?'Profile saved successfully':'Demo profile saved for this visit');
      nav('/recommendations');
    } catch {setError('Could not save your profile. Check your connection and try again.');}
    finally {setSaving(false);}
  }
  return <div className="wrap section wizard-wrap"><div className="wizard panel">
    <p className="eyebrow">YOUR CITIZEN PROFILE</p>
    <div className="card-top"><span>Step {step+1} of {questions.length}</span><span>{Math.round((step+1)/questions.length*100)}%</span></div>
    <div className="progress"><span style={{width:(step+1)/questions.length*100+'%'}}/></div>
    <h1>{q.label}</h1>
    <p className="muted">{cloudProfile?'Your answers are saved to your account. Use fictional details for this prototype.':'Your answers are for this visit only.'} You can skip any question.</p>
    <div className="options" role="group" aria-label={q.label}>
      {q.select ? <select aria-label={q.label} value={value} disabled={saving} onChange={e=>change(e.target.value)}><option value="">Select your state or union territory</option>{options.map(v=><option key={v}>{v}</option>)}</select>
      : q.type ? <input aria-label={q.label} type="number" min="0" max={q.type==='age'?120:undefined} step={q.type==='age'?1:0.01} inputMode={q.type==='age'?'numeric':'decimal'} value={value} placeholder={q.type==='age'?'e.g. 21':'e.g. 150000'} disabled={saving} onChange={e=>change(e.target.value)}/>
      : options.map(v=><button key={v} disabled={saving} className={value===v?'option active':'option'} aria-pressed={value===v} onClick={()=>change(v)}>{v}{value===v&&<CheckCircle2 size={18}/>}</button>)}
    </div>
    {error&&<p className="error" role="alert">{error}</p>}
    <div className="card-top"><button className="button secondary" disabled={!step||saving} onClick={()=>{setStep(step-1);setError('')}}><ArrowLeft size={17}/> Back</button><div className="actions"><button className="text-link" disabled={saving} onClick={()=>next(true)}>Skip</button><button className="button primary" disabled={saving} onClick={()=>next()}>{saving?'Saving…':step===questions.length-1?'Save and see recommendations':'Continue'} <ArrowRight size={17}/></button></div></div>
  </div></div>;
}

// Fetch the current citizen's ranked recommendations; never cache them in browser storage.
function useMLRecommendations({profile, profileStatus, cloudProfile, getToken}) {
  const [revision, setRevision] = useState(0);
  const [remote, setRemote] = useState({key: null, status: 'loading', data: null});
  const tokenRef = useRef(getToken);
  useEffect(() => { tokenRef.current = getToken; }, [getToken]);
  const key = JSON.stringify([profile?.interest, profile?.occupation, profile?.education, profile?.state, revision]);
  const enabled = cloudProfile && profileStatus === 'ready';

  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    const active = () => !controller.signal.aborted;
    setRemote({key, status: 'loading', data: null});
    async function load() {
      try {
        const token = await tokenRef.current();
        if (!active()) return;
        if (!token) {
          setRemote({key, status: 'sign_in', data: null});
          return;
        }
        const {data} = await api.get('/api/recommendations', {
          params: {limit: 10},
          headers: {Authorization: `Bearer ${token}`},
          signal: controller.signal,
        });
        if (!active()) return;
        if (data?.success !== true ||
            !['ready', 'no_matches', 'profile_required'].includes(data.status) ||
            !Array.isArray(data.recommendations) ||
            data.total !== data.recommendations.length ||
            (data.status === 'ready') !== (data.recommendations.length > 0) ||
            !data.recommendations.every(item =>
              item && typeof item.scheme?.id === 'string' &&
              typeof item.scheme.name === 'string' &&
              typeof item.scheme.category === 'string' &&
              item.scheme.is_active === true && item.scheme.is_verified === true &&
              Number.isFinite(item.relevance_score) &&
              item.relevance_score >= 0 && item.relevance_score <= 100 &&
              Array.isArray(item.reasons) && item.reasons.every(reason => typeof reason === 'string'))) {
          throw new Error('Invalid recommendation response');
        }
        setRemote({key, status: data.status, data});
      } catch (error) {
        if (active()) setRemote({key, status: error.response?.status === 401 ? 'sign_in' : 'error', data: null});
      }
    }
    load();
    return () => controller.abort();
  }, [enabled, key]);

  const current = !cloudProfile ? {status: 'demo', data: null} :
    enabled && remote.key === key ? remote : {status: 'loading', data: null};
  return {...current, retry: () => setRevision(old => old + 1)};
}

function MLRecommendationCard({item, saved, onSave, savedStatus}) {
  const s = item.scheme;
  const score = item.relevance_score;
  const isSaved = saved.includes(s.id);
  const encodedId = encodeURIComponent(s.id);
  return <article className="scheme-card">
    <div className="card-top">
      <span className="tag">{s.category}</span>
      <button type="button" className="icon-btn" aria-label={isSaved ? 'Remove bookmark' : 'Save scheme'}
        aria-pressed={isSaved} disabled={savedStatus !== 'ready'} onClick={() => onSave(s.id)}>
        <Bookmark size={19} fill={isSaved ? 'currentColor' : 'none'}/>
      </button>
    </div>
    <small className="muted">{s.scope === 'central' ? 'Central' : s.state || 'State'} • Published record</small>
    <h3>{s.name}</h3>
    <p>{s.description}</p>
    <div className="card-top"><span>Profile relevance</span><strong>{score.toFixed(2)}/100</strong></div>
    <div className="progress" role="progressbar" aria-label="Profile relevance" aria-valuemin={0} aria-valuemax={100} aria-valuenow={score}>
      <span style={{width: `${score}%`}}/>
    </div>
    <h4>Why recommended?</h4>
    <ul>{item.reasons.map((reason, index) => <li key={index}>{reason}</li>)}</ul>
    <p className="muted">Eligibility not checked. This score is not an approval probability.</p>
    <div className="actions" style={{flexWrap: 'wrap'}}>
      <Link className="text-link" to={`/schemes/${encodedId}`}>View details <ArrowRight size={15}/></Link>
      <Link className="button secondary" to={`/eligibility?scheme=${encodedId}`}>Check eligibility</Link>
    </div>
  </article>;
}

function MLRecommendationResults({recommendation, saved, onSave, savedStatus, maxItems = 10}) {
  const {status, data, retry} = recommendation;
  if (status === 'loading') return <div className="panel" role="status">Finding relevant government schemes…</div>;
  if (status === 'error') return <div className="panel"><p role="alert">Could not load recommendations. Check the backend connection and try again.</p><button className="button secondary" onClick={retry}>Retry recommendations</button></div>;
  if (status === 'sign_in' || status === 'demo') return <div className="panel"><p>Sign in with a configured Clerk account to receive personalized ML recommendations.</p><Link className="button primary" to="/sign-in">Sign in <ArrowRight size={17}/></Link></div>;
  if (status === 'profile_required') return <Empty title="Add your profile interests">{data.message || 'Add your interests, occupation or education.'} <Link to="/onboarding">Update profile</Link></Empty>;
  if (status === 'no_matches') return <Empty title="No matching published schemes">Try updating your profile or browse all published schemes. <Link to="/onboarding">Update profile</Link></Empty>;
  return <>
    <div className="card-top result-count"><span>Showing {Math.min(maxItems, data.total)} of {data.total} returned recommendations</span><button type="button" className="text-link" onClick={retry}>Refresh results</button></div>
    <div className="scheme-grid">{data.recommendations.slice(0, maxItems).map(item => <MLRecommendationCard key={item.scheme.id} item={item} saved={saved} onSave={onSave} savedStatus={savedStatus}/>)}</div>
    <p className="muted">Model: {data.model_version || 'Content-based ranking'} · {data.disclaimer || 'Relevance is not eligibility. Verify official requirements.'}</p>
  </>;
}

export function Dashboard({profile,saved,onSave,completion,profileStatus,retryProfile,cloudProfile,savedStatus,getToken}) {
  const recommendation = useMLRecommendations({profile,profileStatus,cloudProfile,getToken});
  if (profileStatus !== 'ready') return <><PageTitle eyebrow="YOUR CITIZEN SPACE" title="Welcome to Smart Yojana" description="A clearer path to exploring public benefits."/><ProfileStatus status={profileStatus} retry={retryProfile}/></>;
  const count = completion.completed_fields, total = completion.total_fields;
  const recommendationCount = recommendation.data ? recommendation.data.total : '—';
  return <>
    <PageTitle eyebrow="YOUR CITIZEN SPACE" title="Welcome to Smart Yojana" description="A clearer path to exploring public benefits." action={<Link to="/onboarding" className="button primary">Update profile <ArrowRight size={17}/></Link>}/>
    <Notice>{cloudProfile ? 'Your profile and bookmarks are stored in your account.' : 'Profile answers are held for this visit only.'}</Notice>
    <div className="metric-grid">{[[UserRound,'Profile completion',completion.percentage+'%'],[LayoutGrid,'Recommendations (up to 10)',recommendationCount],[Bookmark,'Saved schemes',savedStatus==='ready'?saved.length:'—']].map(([Icon,label,v])=><div className="metric panel" key={label}><Icon size={23}/><strong>{v}</strong><span>{label}</span></div>)}</div>
    <div className="panel"><div className="card-top"><h2>Your next step</h2><span className="tag">{count}/{total} profile fields</span></div><p>Improve personalized discovery by updating your profile.</p><div className="progress"><span style={{width:completion.percentage+'%'}}/></div><Link className="text-link" to="/onboarding">Update your profile <ArrowRight size={17}/></Link></div>
    <div className="card-top"><h2>Suggested for you</h2><Link className="text-link" to="/recommendations">View recommendations <ArrowRight size={17}/></Link></div>
    <MLRecommendationResults recommendation={recommendation} saved={saved} onSave={onSave} savedStatus={savedStatus} maxItems={3}/>
  </>;
}

export function Recommendations({profile,saved,onSave,profileStatus,retryProfile,cloudProfile,savedStatus,getToken}) {
  const recommendation = useMLRecommendations({profile,profileStatus,cloudProfile,getToken});
  return <>
    <PageTitle eyebrow="PERSONALIZED DISCOVERY" title="Your recommendations" description="Discover published schemes ranked by relevance to your saved interests, occupation and education." action={<Link to="/onboarding" className="button secondary">Update profile <ArrowRight size={17}/></Link>}/>
    <Notice>Recommendation scores measure profile relevance, not eligibility or probability of government approval. Check official requirements before applying.</Notice>
    {profileStatus !== 'ready' ? <ProfileStatus status={profileStatus} retry={retryProfile}/> : <MLRecommendationResults recommendation={recommendation} saved={saved} onSave={onSave} savedStatus={savedStatus}/>}
  </>;
}

export function Eligibility({catalog, getToken}) {
  const [params] = useSearchParams();
  const [schemeId, setSchemeId] = useState(() => params.get('scheme') || '');
  const [income, setIncome] = useState('');
  const [land, setLand] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [needsSignIn, setNeedsSignIn] = useState(false);

  function resetResult() {
    setResult(null);
    setError('');
    setNeedsSignIn(false);
  }

  async function checkEligibility(e) {
    e.preventDefault();
    if (!schemeId || loading) return;
    resetResult();
    if (schemeId === 'pm-usp-csss' && income !== '' &&
        !/^\d{1,12}(\.\d{1,2})?$/.test(income)) {
      setError('Enter a non-negative family income with up to two decimal places, or leave it empty.');
      return;
    }
    setLoading(true);
    try {
      const token = typeof getToken === 'function' ? await getToken() : null;
      if (!token) {
        setNeedsSignIn(true);
        setError('Please sign in to check your eligibility.');
        return;
      }
      const answers = {};
      if (schemeId === 'pm-usp-csss') {
        answers.family_income = income === '' ? null : income;
      }
      if (schemeId === 'pm-kisan') {
        answers.landholding_farmer_family = land === '' ? null : land === 'yes';
      }
      const data = await request('/api/eligibility/' + encodeURIComponent(schemeId), {
        method: 'post', token, data: answers
      });
      const screening = data?.eligibility;
      if (data?.success !== true || screening?.scheme_id !== schemeId ||
          !['criteria_matched', 'criteria_not_met', 'more_information_required'].includes(screening.status) ||
          !['passed_rules', 'failed_rules', 'missing_rules', 'manual_checks'].every(key => Array.isArray(screening[key]))) {
        throw new Error('Invalid eligibility response');
      }
      setResult(data);
    } catch (err) {
      const status = err.response?.status;
      setNeedsSignIn(status === 401);
      setError(status === 401 ? 'Please sign in again.' :
        status === 404 ? 'This scheme is no longer published. Refresh the catalogue and try again.' :
        status === 422 ? 'Please check your answers and try again.' :
        'Eligibility check failed. Check the backend connection and try again.');
    } finally {
      setLoading(false);
    }
  }

  const labels = {
    criteria_matched: 'Initial criteria matched',
    criteria_not_met: 'Criteria not met',
    more_information_required: 'More information required'
  };
  const officialUrl = safeUrl(result?.official_url);
  const screening = result?.eligibility;

  return <>
    <PageTitle eyebrow="UNDERSTAND THE REQUIREMENTS" title="Eligibility checker" description="Check initial government scheme requirements using your citizen profile."/>
    <Notice>Preliminary screening only. Passing initial criteria does not establish full eligibility. Government authorities determine final approval. Use fictional information in this prototype.</Notice>
    <CatalogueStatus catalog={catalog}/>
    {catalog.status === 'ready' && (catalog.schemes.length ?
      <form className="panel" onSubmit={checkEligibility}>
        <h2>Select a government scheme</h2>
        <label htmlFor="eligibility-scheme">Government scheme</label>
        <select id="eligibility-scheme" required disabled={loading} value={schemeId} onChange={e=>{
          setSchemeId(e.target.value); setIncome(''); setLand(''); resetResult();
        }}>
          <option value="">Choose a scheme</option>
          {catalog.schemes.map(s=><option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
        {schemeId === 'pm-usp-csss' && <div className="section">
          <label htmlFor="family-income">Annual gross parental or family income in rupees</label>
          <input id="family-income" type="number" min="0" step="0.01" placeholder="e.g. 150000" disabled={loading} value={income} onChange={e=>{setIncome(e.target.value); resetResult();}}/>
          <p className="muted">Leave blank if you are not sure.</p>
        </div>}
        {schemeId === 'pm-kisan' && <div className="section">
          <label htmlFor="landholding">Do you belong to a landholding farmer family?</label>
          <select id="landholding" disabled={loading} value={land} onChange={e=>{setLand(e.target.value); resetResult();}}>
            <option value="">Not sure</option><option value="yes">Yes</option><option value="no">No</option>
          </select>
        </div>}
        {schemeId === 'pm-vishwakarma' && <p>Your age will be retrieved from your saved citizen profile. <Link to="/profile">Update profile</Link></p>}
        <button type="submit" className="button primary" disabled={!schemeId || loading || !catalog.schemes.some(s=>s.id===schemeId)}>{loading?'Checking eligibility…':'Check eligibility'} <ArrowRight size={17}/></button>
        {error && <p className="error" role="alert">{error} {needsSignIn && <Link to="/sign-in">Sign in</Link>}</p>}
      </form> : <Empty title="No published schemes">Check the directory after schemes have been reviewed and published.</Empty>)}
    {screening && <section className="panel" aria-live="polite">
      <p className="eyebrow">ELIGIBILITY SCREENING RESULT</p>
      <h2>{result.scheme_name}</h2>
      <h3>{labels[screening.status]}</h3>
      <div className="card-top"><span>Matched: {screening.passed_count}</span><span>Failed: {screening.failed_count}</span><span>Missing: {screening.missing_count}</span></div>
      {[["Matched conditions", screening.passed_rules], ["Failed conditions", screening.failed_rules], ["Missing information", screening.missing_rules]].map(([label, rules])=><div key={label}>
        <h3>{label}</h3>
        {rules.length ? <ul>{rules.map((r,i)=>{const url=safeUrl(r.source); return <li key={r.field+'-'+i}>{r.description} {url && <a href={url} target="_blank" rel="noreferrer">Source <ExternalLink size={13}/></a>}</li>;})}</ul> : <p className="muted">None.</p>}
      </div>)}
      <h3>Additional verification required</h3>
      <ul>{screening.manual_checks.map((item,i)=><li key={i}>{item}</li>)}</ul>
      <Notice>{screening.disclaimer}</Notice>
      {officialUrl && <a className="button primary" href={officialUrl} target="_blank" rel="noreferrer">Official scheme information <ExternalLink size={16}/></a>}
    </section>}
  </>;
}
export function Documents({ catalog, getToken, cloudProfile }) {
  const [schemeId, setSchemeId] = useState('');
  const selected = catalog.schemes.find(s => s.id === schemeId);

  return <>
    <PageTitle eyebrow="PREPARE YOUR NEXT STEP" title="Document checklist"
      description="Prepare the known requirements for a government scheme and save your progress." />
    <Notice>Do not enter or upload Aadhaar numbers, bank details or documents. Checklist progress is self-reported and does not establish eligibility or government approval.</Notice>
    {!cloudProfile ? <div className="panel"><p>Sign in with a configured Clerk account to save checklist progress.</p><Link className="button primary" to="/sign-in">Sign in <ArrowRight size={17}/></Link></div> : <>
      <CatalogueStatus catalog={catalog}/>
      {catalog.status === 'ready' && <>
        <div className="panel">
          <label htmlFor="document-scheme">Select a government scheme</label>
          <select id="document-scheme" value={selected ? schemeId : ''} onChange={e => setSchemeId(e.target.value)}>
            <option value="">Choose a scheme</option>
            {catalog.schemes.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
          </select>
          {!catalog.schemes.length && <p>No published schemes are available.</p>}
        </div>
        {selected && <DocumentChecklist key={selected.id} scheme={selected} getToken={getToken}/>}
      </>}
    </>}
  </>;
}

function DocumentChecklist({ scheme, getToken }) {
  const [state, setState] = useState({ status: 'loading', data: null });
  const [revision, setRevision] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const tokenRef = useRef(getToken);
  const activeRef = useRef(false);
  const busyRef = useRef(false);
  const base = '/api/documents/' + encodeURIComponent(scheme.id);

  useEffect(() => { tokenRef.current = getToken; }, [getToken]);
  useEffect(() => {
    activeRef.current = true;
    return () => { activeRef.current = false; };
  }, []);

  async function call(path, method = 'get', body) {
    const token = await tokenRef.current();
    if (!token) throw new Error('Sign in required');
    const data = await request(path, { token, method, data: body });
    if (data?.success !== true || data.scheme_id !== scheme.id ||
        !Array.isArray(data.documents) || !data.progress ||
        !data.documents.every(d => typeof d.id === 'string' && typeof d.document_name === 'string' && typeof d.completed === 'boolean') ||
        !(data.progress.percentage === null || (Number.isFinite(data.progress.percentage) && data.progress.percentage >= 0 && data.progress.percentage <= 100))) {
      throw new Error('Unexpected checklist response');
    }
    return data;
  }

  function errorMessage(err) {
    if (err.response?.status === 401 || err.message === 'Sign in required') return 'Please sign in again.';
    if (err.response?.status === 409) return 'Create your citizen profile before saving checklist progress.';
    if (err.response?.status === 404) return 'This scheme or document is no longer available.';
    return 'Could not access checklist progress. Check the backend and retry.';
  }

  useEffect(() => {
    let current = true;
    setState({ status: 'loading', data: null });
    setError('');
    call(base).then(data => {
      if (current) setState({ status: 'ready', data });
    }).catch(err => {
      if (current) {
        setState({ status: 'error', data: null });
        setError(errorMessage(err));
      }
    });
    return () => { current = false; };
  }, [base, revision]);

  async function mutate(path, method, body) {
    if (busyRef.current || state.status !== 'ready') return;
    busyRef.current = true;
    setBusy(true);
    setError('');
    try {
      const data = await call(path, method, body);
      if (activeRef.current) setState({ status: 'ready', data });
    } catch (err) {
      if (activeRef.current) {
        // The request might have succeeded before a network error.
        // Require a fresh read rather than showing potentially stale progress.
        setState({ status: 'error', data: null });
        setError(errorMessage(err));
      }
    } finally {
      busyRef.current = false;
      if (activeRef.current) setBusy(false);
    }
  }

  const official = safeUrl(scheme.official_url);
  const data = state.data;
  const progress = data?.progress;

  return <section className="panel" aria-busy={busy || state.status === 'loading'}>
    <h2>{scheme.name}</h2>
    {state.status === 'loading' && <p role="status">Loading document checklist…</p>}
    {state.status === 'error' && <><p role="alert">{error}</p><button className="button secondary" disabled={busy} onClick={() => setRevision(n => n + 1)}>Retry checklist</button>{' '}<Link to="/profile">My profile</Link></>}
    {state.status === 'ready' && <>
      {!data.documents.length ? <Notice>No reviewed checklist items are available for this scheme yet. Consult its official portal for requirements.</Notice> : <>
        <div className="card-top">
          <h3>Known document readiness</h3>
          <strong>{progress.percentage === null ? 'Not available' : `${progress.percentage}%`}</strong>
        </div>
        {progress.percentage !== null && <progress aria-label="Known document readiness" value={progress.percentage} max={100} style={{width:'100%'}}/>}
        <p>{progress.completed_documents} of {progress.required_documents} known required items marked ready.</p>
        <fieldset disabled={busy} style={{border:0,padding:0,minWidth:0}}>
          <legend className="eyebrow">PREPARATION CHECKLIST</legend>
          {data.documents.map(doc => <div key={doc.id}>
            <label className="check-row">
              <input type="checkbox" checked={doc.completed} onChange={e => mutate(base + '/' + encodeURIComponent(doc.id), 'put', {completed:e.target.checked})}/>
              <span>{doc.document_name} ({doc.is_required ? 'Required' : 'Optional'})</span>
            </label>
            {doc.description && <p className="muted">{doc.description}</p>}
          </div>)}
        </fieldset>
        <button className="button secondary" disabled={busy} onClick={() => {
          if (window.confirm('Reset the checklist for this scheme?')) mutate(base + '/progress', 'delete');
        }}>Reset checklist</button>
        {busy && <p role="status">Saving progress…</p>}
        <p className="muted" aria-live="polite">{progress.checklist_complete ? 'All known required items are marked ready.' : 'Mark items ready as you prepare them.'} Full requirements may not yet be recorded.</p>
      </>}
      <Notice>{data.disclaimer || 'This is a partial preparation checklist, not an eligibility decision.'}</Notice>
    </>}
    {official && <a className="button secondary" href={official} target="_blank" rel="noreferrer">Official scheme information <ExternalLink size={16}/></a>}
  </section>;
}

export function Saved({catalog,saved,onSave,savedStatus,cloudProfile}) {
  const rows = catalog.schemes.filter(s => saved.includes(s.id));
  const unavailable = saved.filter(id => !catalog.schemes.some(s => s.id === id));
  return <>
    <PageTitle eyebrow="YOUR SHORTLIST" title="Saved schemes" description="Keep published opportunities you want to revisit in one place."/>
    <Notice>{cloudProfile ? 'Your bookmarks are saved to your account.' : 'Demo bookmarks are held in memory for this visit only.'}</Notice>
    <CatalogueStatus catalog={catalog}/>
    {catalog.status === 'ready' && savedStatus === 'ready' && <>
      {rows.length ? <SchemeGrid rows={rows} saved={saved} onSave={onSave}/> : <Empty title="No published saved schemes">Bookmark a published scheme to see it here.</Empty>}
      {unavailable.length > 0 && <section className="panel"><h3>Unavailable saved schemes</h3><p>These records are no longer in the published catalogue. You can remove their bookmarks.</p>{unavailable.map(id => <div className="card-top" key={id}><span>{id}</span><button className="button secondary" onClick={() => onSave(id)}>Remove bookmark</button></div>)}</section>}
    </>}
  </>;
}
export function Chat({getToken}){const [messages,setMessages]=useState([]),[input,setInput]=useState(''),[loading,setLoading]=useState(false),[error,setError]=useState('');async function send(e){e?.preventDefault();if(!input.trim()||loading)return;const q=input.trim();setMessages(m=>[...m,{role:'user',text:q}]);setInput('');setLoading(true);setError('');try{const data=await request('/api/chatbot',{method:'post',token:await getToken(),data:{question:q}});if(typeof data.answer!=='string')throw Error('Invalid response');setMessages(m=>[...m,{role:'assistant',text:data.answer,sources:Array.isArray(data.sources)?data.sources:[]}])}catch{setError('The AI backend is not connected or could not respond. Your question was not answered.')}finally{setLoading(false)}}return <><PageTitle eyebrow="CITIZEN ASSISTANCE" title="Yojana AI" description="Ask about government schemes, requirements and next steps." action={<button className="button secondary" onClick={()=>{setMessages([]);setError('')}} disabled={loading}><Plus size={17}/> New chat</button>}/><Notice>Live answers require a connected FastAPI / Gemini / RAG backend. No AI answers are fabricated in demo mode.</Notice><div className="panel chat"><div className="messages" aria-live="polite">{!messages.length&&<div className="empty"><MessageCircle size={32}/><h3>What would you like to know?</h3><div className="suggestions">{['How do I find scholarships?','What documents might I need?','How can I check eligibility?'].map(x=><button key={x} onClick={()=>setInput(x)}>{x}</button>)}</div></div>}{messages.map((m,i)=><div key={i} className={'bubble '+m.role}>{m.text}{m.role==='assistant'&&<><div>{m.sources.filter(s=>typeof s==='string'&&/^https?:\/\//.test(s)).map(s=><a key={s} href={s} target="_blank" rel="noreferrer">{s}</a>)}</div><button className="icon-btn" aria-label="Copy answer" onClick={()=>navigator.clipboard.writeText(m.text).then(()=>toast.success('Copied')).catch(()=>toast.error('Copy unavailable'))}><Copy size={15}/></button></>}</div>)}{loading&&<p role="status">Waiting for the backend…</p>}{error&&<p className="error" role="alert">{error}</p>}</div><form className="field-search" onSubmit={send}><input aria-label="Your question" placeholder="Ask a question…" value={input} onChange={e=>setInput(e.target.value)}/><button className="button primary" disabled={loading||!input.trim()}><Send size={18}/> Send</button></form></div></>}