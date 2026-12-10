/* Progress is stored per lesson and field so editing notes in one tab cannot replace a quiz in another. */
(function () {
  'use strict';
  const legacyKey = 'song-iot-classroom-1';
  const prefix = 'song-iot:';
  const lessonFields = ['positions', 'grades', 'gradedAt', 'passed', 'notes', 'oralRating', 'oralNotes'];
  const allowedSpeeds = [0.75, 1, 1.25, 1.5, 2];
  const lessons = window.IOT_COURSE;
  const state = { last: 1, speed: 1, positions: {}, grades: {}, gradedAt: {}, passed: {}, notes: {}, oralRating: {}, oralNotes: {}, oralLast: 1 };

  function read(key) {
    try {
      const value = localStorage.getItem(key);
      return value === null ? undefined : JSON.parse(value);
    } catch { return undefined; }
  }

  function valid(field, value, n) {
    switch (field) {
      case 'oralLast':
      case 'last': return Number.isInteger(value) && value >= 1 && value <= lessons.length;
      case 'speed': return allowedSpeeds.includes(value);
      case 'positions': return Number.isFinite(value) && value >= 0 && value <= lessons[n - 1].duration + 1;
      case 'grades': return Number.isInteger(value) && value >= 0 && value < lessons[n - 1].choices.length;
      case 'gradedAt': return Number.isSafeInteger(value) && value > 0;
      case 'passed': return typeof value === 'boolean';
      case 'oralRating': return ['again','explained'].includes(value);
      case 'oralNotes':
      case 'notes': return typeof value === 'string';
      default: return false;
    }
  }

  const storageKey = (field, n) => prefix + field + (n ? ':' + n : '');

  function assign(field, value, n) {
    if (!valid(field, value, n)) return false;
    if (n) state[field][n] = value;
    else state[field] = value;
    return true;
  }

  const legacy = read(legacyKey);
  for (const field of ['last', 'speed', 'oralLast']) {
    assign(field, legacy?.[field]);
    assign(field, read(storageKey(field)));
  }
  for (const field of lessonFields) {
    for (let n = 1; n <= lessons.length; n++) {
      assign(field, legacy?.[field]?.[n], n);
      assign(field, read(storageKey(field, n)), n);
    }
  }

  function set(field, value, n) {
    if (n !== undefined && (!Number.isInteger(n) || n < 1 || n > lessons.length)) return false;
    if (!assign(field, value, n)) return false;
    try {
      localStorage.setItem(storageKey(field, n), JSON.stringify(value));
      return true;
    } catch { return false; }
  }

  window.addEventListener('storage', event => {
    if (!event.key?.startsWith(prefix) || event.newValue === null) return;
    const [field, id] = event.key.slice(prefix.length).split(':');
    const n = id === undefined ? undefined : Number(id);
    if (n !== undefined && (!lessonFields.includes(field) || !Number.isInteger(n) || n < 1 || n > lessons.length)) return;
    if (n === undefined && !['last', 'speed', 'oralLast'].includes(field)) return;
    let value;
    try { value = JSON.parse(event.newValue); } catch { return; }
    if (assign(field, value, n)) {
      window.dispatchEvent(new CustomEvent('song:progress', { detail: {field, n} }));
    }
  });
  window.SongProgress = { state, set };
})();
