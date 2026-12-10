/* A quiz session contains question IDs and option order. Answers live separately,
   allowing independent tabs to save different questions without losing work. */
(function () {
  'use strict';
  const course = window.IOT_COURSE;
  const bank = new Map();
  for (const lesson of course) {
    for (const variant of lesson.study.variants) bank.set(variant.id, { ...variant, n: lesson.n });
  }
  const prefix = 'song-review-v1:';
  const memory = new Map();
  const pending = new Set();
  let persistent = true;
  const slots = ['diagnostic', 'mock', 'mistakes', 'chapter1', 'chapter2', 'chapter3', 'chapter4'];

  function read(key) {
    if (pending.has(key)) return memory.get(key);
    try {
      const value = localStorage.getItem(prefix + key);
      if (value !== null) {
        const parsed = JSON.parse(value);
        memory.set(key, parsed);
        return parsed;
      }
    } catch { persistent = false; }
    return memory.get(key);
  }

  function write(key, value) {
    memory.set(key, value);
    try { localStorage.setItem(prefix + key, JSON.stringify(value)); pending.delete(key); }
    catch { persistent = false; pending.add(key); }
  }

  function shuffled(values) {
    const result = [...values];
    for (let i = result.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
  }

  function load(slot) {
    if (!slots.includes(slot)) return null;
    const session = read('session:' + slot);
    if (!session || session.slot !== slot || typeof session.id !== 'string' || !session.id ||
        !Number.isSafeInteger(session.started) || session.started <= 0 || !Number.isSafeInteger(session.finished) || session.finished < 0 ||
        !Array.isArray(session.items) ||
        !session.items.length || session.items.length > course.length) return null;
    if (!session.items.every(item => item && bank.has(item.id) && Array.isArray(item.order) &&
        item.order.length === 3 && new Set(item.order).size === 3 && item.order.every(i => [0,1,2].includes(i)))) return null;
    const ids = session.items.map(item => bank.get(item.id).n);
    if (new Set(ids).size !== ids.length) return null;
    const distribution = [1,2,3,4].map(g => ids.filter(n => course[n-1].group === g).length);
    if (slot === 'diagnostic' && distribution.some(count => count !== 2)) return null;
    if (slot === 'mock' && ids.length !== course.length) return null;
    if (slot.startsWith('chapter')) {
      const group = Number(slot.slice(-1));
      if (ids.some(n => course[n-1].group !== group) || ids.length !== course.filter(q => q.group === group).length) return null;
    }
    return session;
  }

  function resultFor(n) {
    const last = read('result:' + n);
    return last && bank.get(last.id)?.n === n && [-1,0,1,2].includes(last.answer) ? last : null;
  }

  function mistakes() {
    return course.filter(q => {
      const last = resultFor(q.n);
      const progress = window.SongProgress.state;
      const grade = progress.grades[q.n];
      if (last && (grade === undefined || (progress.gradedAt[q.n] || 0) <= (last.at || 0))) return last.answer !== 0;
      return grade !== undefined && grade !== q.correct;
    });
  }

  function start(slot) {
    if (!slots.includes(slot)) return null;
    const previous = load(slot);
    if (previous && !previous.finished) return previous;
    let selected;
    if (slot === 'diagnostic') {
      selected = [1,2,3,4].flatMap(g => shuffled(course.filter(q => q.group === g)).slice(0,2));
    } else if (slot === 'mock') selected = shuffled(course);
    else if (slot === 'mistakes') selected = shuffled(mistakes());
    else selected = shuffled(course.filter(q => q.group === Number(slot.slice(-1))));
    if (!selected.length) return null;
    const items = selected.map(q => {
      const old = resultFor(q.n)?.id;
      const variants = q.study.variants.filter(v => v.id !== old);
      const chosen = shuffled(variants)[0];
      return { id: chosen.id, order: shuffled([0,1,2]) };
    });
    const session = { id: Date.now().toString(36) + '-' + Math.random().toString(36).slice(2,10), slot, items, started: Date.now(), finished: 0 };
    write('session:' + slot, session);
    return session;
  }

  function key(session, index) { return 'answer:' + session.id + ':' + index; }
  function answer(session, index) {
    const value = read(key(session, index));
    return [-1,0,1,2].includes(value) ? value : null;
  }

  function select(session, index, value) {
    const current = load(session.slot);
    if (!current || current.id !== session.id || current.finished || !session.items[index] || ![-1,0,1,2].includes(value)) return false;
    write(key(session,index), value);
    return true;
  }

  function cursor(session, index) {
    if (index !== undefined) write('cursor:' + session.id, index);
    const saved = read('cursor:' + session.id);
    return Number.isInteger(saved) && saved >= 0 && saved < session.items.length ? saved : 0;
  }

  function finish(session) {
    const current = load(session.slot);
    if (!current || current.id !== session.id) return null;
    if (current.finished) return current;
    const responses = current.items.map((_, i) => answer(current,i));
    if (responses.some(a => a === null)) return null;
    const at = Date.now();
    current.items.forEach((item, index) => {
      const n = bank.get(item.id).n;
      write('result:' + n, { id: item.id, answer: responses[index], at });
    });
    current.finished = at;
    write('session:' + current.slot, current);
    return current;
  }
  window.SongReview = { bank, slots, load, start, answer, select, cursor, finish, resultFor, mistakes, canPersist: () => persistent };
})();
