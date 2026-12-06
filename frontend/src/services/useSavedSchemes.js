import { useEffect, useRef, useState } from 'react';
import toast from 'react-hot-toast';
import { api } from './api';

// Never use browser storage for authenticated bookmarks.
export function useSavedSchemes(auth) {
  const [demo, setDemo] = useState([]);
  const [remote, setRemote] = useState({
    owner: null, ids: [], status: 'loading'
  });
  const [revision, setRevision] = useState(0);
  const context = useRef(null);
  const tokenRef = useRef(auth.getToken);

  useEffect(() => {
    tokenRef.current = auth.getToken;
  }, [auth.getToken]);

  const owner = auth.enabled && auth.ready && auth.signedIn
    ? auth.userId || null : null;

  useEffect(() => {
    if (!owner) return;
    const controller = new AbortController();
    const ctx = { owner, controller, ids: [], busy: false, ready: false };
    context.current = ctx;
    const active = () => !controller.signal.aborted && context.current === ctx;
    setRemote({ owner, ids: [], status: 'loading' });

    async function load() {
      try {
        const token = await tokenRef.current();
        if (!active()) return;
        if (!token) throw new Error('Session unavailable');
        const { data } = await api.get('/api/saved-schemes', {
          headers: { Authorization: `Bearer ${token}` },
          signal: controller.signal
        });
        if (!active()) return;
        if (data?.success !== true || !Array.isArray(data.saved_scheme_ids) ||
            !data.saved_scheme_ids.every(id => typeof id === 'string')) {
          throw new Error('Invalid saved schemes response');
        }
        ctx.ids = [...new Set(data.saved_scheme_ids)];
        ctx.ready = true;
        setRemote({ owner, ids: ctx.ids, status: 'ready' });
      } catch {
        if (active()) setRemote({ owner, ids: [], status: 'error' });
      }
    }
    load();
    return () => {
      controller.abort();
      if (context.current === ctx) context.current = null;
    };
  }, [owner, revision]);

  async function onSave(id) {
    if (!auth.enabled) {
      setDemo(old => old.includes(id) ? old.filter(x => x !== id) : [...old, id]);
      toast.success('Demo shortlist updated');
      return;
    }
    if (!auth.ready) return toast.error('Session is loading');
    if (!owner) return toast.error('Sign in to save schemes');
    const ctx = context.current;
    if (!ctx || ctx.owner !== owner || !ctx.ready || ctx.controller.signal.aborted) {
      return toast.error('Load your saved schemes before making changes');
    }
    if (ctx.busy) return;
    ctx.busy = true;
    const active = () => context.current === ctx && !ctx.controller.signal.aborted;
    const shouldSave = !ctx.ids.includes(id);
    try {
      const token = await tokenRef.current();
      if (!active()) return;
      if (!token) throw new Error('Session unavailable');
      const { data } = await api({
        url: '/api/saved-schemes/' + encodeURIComponent(id),
        method: shouldSave ? 'put' : 'delete',
        headers: { Authorization: `Bearer ${token}` },
        signal: ctx.controller.signal
      });
      if (!active()) return;
      if (data?.success !== true || data.scheme_id !== id || data.saved !== shouldSave) {
        throw new Error('Invalid bookmark response');
      }
      ctx.ids = shouldSave ? [...new Set([...ctx.ids, id])] : ctx.ids.filter(x => x !== id);
      setRemote({ owner, ids: ctx.ids, status: 'ready' });
      toast.success(shouldSave ? 'Scheme saved' : 'Scheme removed');
    } catch (err) {
      if (!active()) return;
      if (err.response?.status === 409) {
        toast.error('Create your citizen profile before saving schemes');
      } else {
        // A failed network response may hide a successful write. Reload before another write.
        ctx.ready = false;
        setRemote({ owner, ids: [], status: 'error' });
        toast.error(err.response?.status === 401 ? 'Sign in again' : 'Bookmark update could not be confirmed. Retry to reload.');
      }
    } finally {
      ctx.busy = false;
    }
  }

  const savedStatus = !auth.enabled ? 'ready' : !auth.ready ? 'loading' : !owner ? 'signed-out' : remote.owner === owner ? remote.status : 'loading';
  return {
    saved: !auth.enabled ? demo : savedStatus === 'ready' ? remote.ids : [],
    savedStatus,
    onSave,
    retrySaved: () => setRevision(n => n + 1),
    clearDemoSaved: () => setDemo([]),
  };
}
