import { isNumeric, isTemporal, formatValue, compareValues, DAY_MS } from './types.js';

const qualityByColumn = new WeakMap();

export function columnQuality(frame) {
  return frame.fields.map((f, c) => {
    const col = frame.columns[c];
    const cached = qualityByColumn.get(col);
    if (cached && cached.rows === frame.rowCount) return {empty:cached.empty,valid:frame.rowCount-cached.empty};
    let empty = 0;
    for (let r = 0; r < frame.rowCount; r++) {
      const v = col[r];
      if (v == null || (typeof v === 'string' && v.trim() === '')) empty++;
    }
    qualityByColumn.set(col,{empty,rows:frame.rowCount});
    return { empty, valid: frame.rowCount - empty };
  });
}

export function profileColumn(frame, name, opts = {}) {
  const col = frame.col(name);
  const type = frame.typeOf(name);
  const n = frame.rowCount;
  let empty = 0, whitespace = 0;
  const counts = new Map();
  const nums = [];
  let minLen = Infinity, maxLen = 0, lenSum = 0, textCount = 0;
  for (let r = 0; r < n; r++) {
    const v = col[r];
    if (v == null) { empty++; continue; }
    if (typeof v === 'string') {
      const trimmed = v.trim();
      if (!trimmed) { empty++; continue; }
      if (v !== trimmed) whitespace++;
      const l = v.length;
      if (l < minLen) minLen = l;
      if (l > maxLen) maxLen = l;
      lenSum += l; textCount++;
    }
    const key = typeof v === 'string' ? v : formatValue(v, type);
    counts.set(key, (counts.get(key) || 0) + 1);
    if (typeof v === 'number') nums.push(v);
  }
  const distinct = counts.size;
  let unique = 0;
  for (const c of counts.values()) if (c === 1) unique++;
  const top = boundedEntries(counts, opts.top || 12, (a,b) => b[1]-a[1] || compareValues(a[0],b[0]));
  const out = { name, type, rows: n, empty, valid: n - empty, distinct, unique, whitespace, top };
  if ((isNumeric(type) || isTemporal(type)) && nums.length) {
    nums.sort((a, b) => a - b);
    const sum = nums.reduce((s, x) => s + x, 0);
    const mean = sum / nums.length;
    let sq = 0, zeros = 0, negatives = 0;
    for (const x of nums) {
      sq += (x - mean) * (x - mean);
      if (x === 0) zeros++;
      if (x < 0) negatives++;
    }
    const q = (p) => {
      const idx = (nums.length - 1) * p;
      const lo = Math.floor(idx), hi = Math.ceil(idx);
      return nums[lo] + (nums[hi] - nums[lo]) * (idx - lo);
    };
    out.stats = { min: nums[0], max: nums[nums.length - 1], mean, median: q(0.5), q1: q(0.25), q3: q(0.75), sum, std: nums.length > 1 ? Math.sqrt(sq / (nums.length - 1)) : 0, zeros, negatives };
    out.histogram = histogram(nums, isTemporal(type));
  }
  if (textCount) out.text = { minLen, maxLen, avgLen: lenSum / textCount };
  return out;
}

function histogram(sorted, temporal) {
  const min = sorted[0], max = sorted[sorted.length - 1];
  if (min === max) return [{ from: min, to: max, count: sorted.length }];
  const bins = Math.min(24, Math.max(6, Math.ceil(Math.sqrt(sorted.length))));
  let width = (max - min) / bins;
  if (temporal && width < DAY_MS) width = DAY_MS;
  const out = [];
  for (let i = 0; i < bins; i++) out.push({ from: min + i * width, to: min + (i + 1) * width, count: 0 });
  for (const x of sorted) {
    let i = Math.floor((x - min) / width);
    if (i >= bins) i = bins - 1;
    out[i].count++;
  }
  return out;
}

function boundedEntries(counts, limit, compare) {
  const best = [];
  if (limit <= 0) return best;
  for (const entry of counts) {
    if (best.length >= limit && compare(entry,best[limit-1]) >= 0) continue;
    best.push(entry);
    if (best.length === limit || best.length >= limit * 2) {
      best.sort(compare);
      best.length = limit;
    }
  }
  return best.sort(compare).slice(0,limit).map(([value,count]) => ({value,count}));
}

export function distinctValues(frame, name, { search = '', limit = 500 } = {}) {
  const col = frame.col(name);
  const type = frame.typeOf(name);
  const counts = new Map();
  const s = search.trim().toLowerCase();
  const byValue = isNumeric(type) || isTemporal(type);
  const raw = new Map();
  let nulls = 0;
  for (let r = 0; r < frame.rowCount; r++) {
    const v = col[r];
    if (v == null) { nulls++; continue; }
    const key = typeof v === 'string' ? v : formatValue(v, type);
    if (s && !key.toLowerCase().includes(s)) continue;
    if (byValue && !counts.has(key)) raw.set(key, v);
    counts.set(key, (counts.get(key) || 0) + 1);
  }
  const total = counts.size;
  const values = boundedEntries(counts, Math.floor(limit), byValue ? (a, b) => raw.get(a[0]) - raw.get(b[0]) : (a, b) => compareValues(a[0], b[0]));
  if (nulls && (!s || 'empty'.includes(s) || '(empty)'.includes(s))) values.unshift({ value: null, count: nulls });
  return { values, total, truncated: total > limit };
}
