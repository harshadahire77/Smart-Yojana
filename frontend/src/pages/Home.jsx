import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ArrowRight, ArrowUpRight, Search, Mic, ShieldCheck, FileCheck, Globe, MessageCircle, X, ChevronRight, Compass, ExternalLink, CheckCircle2 } from 'lucide-react';
import { categories, schemes } from '../data/schemes';
import { CategoryIcon, SchemeCard, Notice } from '../components/UI';

const entryPoints = [
  { icon: Compass, title: 'Find schemes for me', detail: 'Discover support based on your situation', to: '/onboarding', num: '01' },
  { icon: ShieldCheck, title: 'Check my eligibility', detail: 'Understand the conditions before applying', to: '/eligibility', num: '02' },
  { icon: FileCheck, title: 'Prepare my documents', detail: 'Know what you need for your application', to: '/documents', num: '03' },
];

export default function Home() {
  const { t, i18n } = useTranslation();
  const [query, setQuery] = useState('');
  const [voice, setVoice] = useState('');
  const [tab, setTab] = useState('All');
  const navigate = useNavigate();
  const english = i18n.language === 'en';
  function search(e) { e.preventDefault(); navigate('/schemes?q=' + encodeURIComponent(query.trim())); }
  function listen() {
    const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Speech) { setVoice('Voice search is not supported here. Please type your search.'); return; }
    const speech = new Speech();
    speech.lang = ({hi:'hi-IN',mr:'mr-IN'})[i18n.language] || 'en-IN';
    speech.onresult = e => { setQuery(e.results[0][0].transcript); setVoice(''); };
    speech.onend = () => setVoice(v => v === 'Listening…' ? '' : v);
    speech.onerror = () => setVoice('Voice input unavailable. Try typing instead.');
    try { speech.start(); setVoice('Listening…'); } catch { setVoice('Unable to start voice input.'); }
  }
  return <div className="civic-home">
    <section className="civic-hero">
      <div className="wrap civic-hero-grid">
        <div className="civic-intro">
          <div className="civic-kicker"><span className="civic-rule"/> An easier way to access public services</div>
          <h1>{english ? <>Find the support<br className="desktop-break"/> <em>meant for you.</em></> : t('headline')}</h1>
          <p className="civic-lead">{t('intro')}</p>
          <form className="civic-search" onSubmit={search}>
            <label className="sr-only" htmlFor="home-search">Search schemes</label>
            <Search size={21} strokeWidth={1.7}/>
            <input id="home-search" value={query} onChange={e=>setQuery(e.target.value)} placeholder={t('search')}/>
            {query && <button type="button" className="icon-btn" onClick={()=>setQuery('')} aria-label="Clear search"><X size={17}/></button>}
            <button type="button" className="icon-btn voice-action" onClick={listen} aria-label="Voice search"><Mic size={19}/></button>
            <button className="button primary" type="submit">Search <ArrowRight size={17}/></button>
          </form>
          {voice && <p role="status" className="small">{voice}</p>}
          <div className="civic-suggestions"><span>Popular topics</span>{['Education','Agriculture','Healthcare'].map(x=><Link key={x} to={'/schemes?q='+encodeURIComponent(x)}>{x} <ChevronRight size={13}/></Link>)}</div>
          <div className="civic-hero-note"><CheckCircle2 size={17}/> Browse without an account <span>·</span> Free to explore</div>
        </div>
        <div className="service-guide">
          <div className="guide-top"><span>THE CITIZEN GUIDE</span><span>01 — START HERE</span></div>
          <div className="guide-heading">
            <div><h2>What brings<br/>you here?</h2><p>Choose a starting point.</p></div>
            <svg className="gateway" viewBox="0 0 150 133" fill="none" aria-hidden="true">
              <circle cx="111" cy="28" r="20" fill="#D8AA66"/>
              <path d="M11 123h132M27 123V61a46 46 0 0 1 92 0v62M41 123V61a32 32 0 0 1 64 0v62M55 123V61a18 18 0 0 1 36 0v62" stroke="#D9E4D5" strokeWidth="1.5"/>
              <path d="M73 80v43M54 102l19-21 19 21M3 129h144" stroke="#D8AA66" strokeWidth="1.5"/>
            </svg>
          </div>
          <div className="guide-links">{entryPoints.map(({icon: Icon,title,detail,to,num})=><Link to={to} key={to} className="guide-link"><span className="guide-num">{num}</span><Icon size={22} strokeWidth={1.6}/><span className="guide-link-copy"><strong>{title}</strong><small>{detail}</small></span><ArrowUpRight size={19}/></Link>)}</div>
          <div className="guide-footer"><Globe size={16}/> English · हिन्दी · मराठी <span>Partial translations in demo</span></div>
        </div>
      </div>
      <div className="wrap civic-credentials"><span><ShieldCheck size={18}/> Independent GovTech prototype</span><span><FileCheck size={18}/> Eligibility explained, not guessed</span><span><ExternalLink size={17}/> Apply through official portals</span></div>
    </section>

    <section className="wrap civic-section civic-categories">
      <div className="editorial-heading"><div><span className="section-index">01 / EXPLORE</span><h2>Support for every<br className="desktop-break"/> stage of life.</h2></div><div><p>Start with what matters to you. Browse by life situation instead of navigating government departments.</p><Link to="/schemes" className="text-link">View all schemes <ArrowRight size={17}/></Link></div></div>
      <div className="category-index">{categories.map((c,i)=><Link className="index-entry" key={c.name} to={'/schemes?category='+encodeURIComponent(c.name)}><span className="index-number">{String(i+1).padStart(2,'0')}</span><CategoryIcon name={c.icon} size={24} strokeWidth={1.55}/><span className="index-copy"><strong>{c.name}</strong><small>{c.description}</small></span><ArrowUpRight className="index-arrow" size={18}/></Link>)}</div>
    </section>

    <section className="civic-steps"><div className="wrap civic-section steps-grid"><div><span className="section-index">02 / HOW IT WORKS</span><h2>One step<br/>at a time.</h2><p>No complicated forms just to get started. Find your next step with confidence.</p><Link to="/onboarding" className="button primary">Find my schemes <ArrowRight size={18}/></Link></div><ol className="step-list">{[['Tell us a little about yourself','Share only the information needed for preliminary matching.'],['Discover relevant schemes','Browse opportunities that fit your situation.'],['Understand the requirements','Review eligibility conditions and document checklists.'],['Continue to the official portal','Apply with the responsible government authority.']].map(([title,detail],i)=><li key={title}><span className="step-counter">0{i+1}</span><div><h3>{title}</h3><p>{detail}</p></div></li>)}</ol></div></section>

    <section className="wrap civic-section civic-directory"><div className="editorial-heading"><div><span className="section-index">03 / DIRECTORY</span><h2>Discover opportunities.</h2></div><Link className="text-link" to="/schemes">Explore the directory <ArrowRight size={18}/></Link></div><Notice>Demonstration records only — not actual government schemes or benefits.</Notice><div className="tabs" aria-label="Filter example schemes">{['All','Education','Agriculture','Healthcare'].map(v=><button key={v} className={tab===v?'selected':''} aria-pressed={tab===v} onClick={()=>setTab(v)}>{v}</button>)}</div><div className="scheme-grid">{schemes.filter(s=>tab==='All'||s.category===tab).slice(0,3).map(s=><SchemeCard key={s.id} scheme={s}/>)}</div></section>

    <section className="civic-language"><div className="wrap civic-section language-grid"><div><span className="section-index">04 / ASSISTANCE</span><h2>In your own<br/><em>words.</em></h2><p>Government information should be easy to understand. Explore the Yojana AI interface, or switch to your preferred language.</p><Link className="button light" to="/chatbot"><MessageCircle size={18}/> Explore Yojana AI <ArrowRight size={16}/></Link></div><div className="language-example"><div className="language-example-head"><span><MessageCircle size={18}/> Yojana AI</span><small>INTERFACE PREVIEW</small></div><div className="language-script" lang="hi">आपके लिए सही योजनाएँ।</div><div className="language-script" lang="mr">तुमच्यासाठी योग्य योजना.</div><div className="language-example-foot">English · हिन्दी · मराठी <span>Live AI not connected</span></div></div></div></section>
    <section className="wrap civic-section civic-resources"><div><span className="section-index">05 / TRUST & TRANSPARENCY</span><h2>Know where your<br/>information comes from.</h2><p>Smart Yojana is an independent prototype. Always verify eligibility and apply on official government portals.</p></div><div className="resource-links"><a href="https://www.myscheme.gov.in/"><div><strong>myScheme</strong><small>Official scheme discovery portal</small></div><ArrowUpRight size={20}/></a><a href="https://www.india.gov.in/"><div><strong>India.gov.in</strong><small>National portal of India</small></div><ArrowUpRight size={20}/></a><Link to="/privacy"><div><strong>How we handle your data</strong><small>Privacy information for this prototype</small></div><ArrowRight size={20}/></Link></div></section>
  </div>;
}
