import { describe, it, expect } from 'vitest';
import { cleanWord, getSelectedWord } from '@/utils/utils';

describe('cleanWord', () => {
  it('lowercases and trims', () => {
    expect(cleanWord('  Buddha  ')).toBe('buddha');
    expect(cleanWord('Ṭhānaṁ')).toBe('ṭhānaṁ');
  });

  it('strips punctuation and digits, keeps Pāḷi letters', () => {
    expect(cleanWord('dhamma.')).toBe('dhamma');
    expect(cleanWord('(dhamma)')).toBe('dhamma');
    expect(cleanWord('dhamma123')).toBe('dhamma');
    expect(cleanWord('“jhānan”ti')).toBe('jhānanti');
  });

  it('collapses the double-click doubling artifact (even length, halves equal)', () => {
    expect(cleanWord('dhammadhamma')).toBe('dhamma');
    expect(cleanWord('BuddhaBuddha')).toBe('buddha');
  });

  it('does not collapse when the halves differ or it contains a space', () => {
    expect(cleanWord('dhammabuddha')).toBe('dhammabuddha');
    expect(cleanWord('sabbe dhamma')).toBe('sabbe dhamma');
  });

  it('treats an em-dash as a word boundary, not a joinable char', () => {
    // Regression: "upakkileso’ti—iti" was glued into "upakkilesotiiti".
    expect(cleanWord('upakkileso’ti—iti')).toBe('upakkilesoti iti');
    expect(cleanWord('word — word')).toBe('word word');
  });

  it('does not collapse short even words below the length threshold', () => {
    expect(cleanWord('koko')).toBe('koko'); // length 4 < 6
  });
});

describe('getSelectedWord', () => {
  // Double-click: the browser selects `picked`, and the extension expands it.
  function doubleClick(text: string, picked: string): string | null {
    document.body.textContent = text;
    const node = document.body.firstChild!;
    const start = text.indexOf(picked);
    window.getSelection()!.setBaseAndExtent(node, start, node, start + picked.length);
    return getSelectedWord();
  }

  it('expands over quotes inside a Pāḷi word, and stops at spaces', () => {
    expect(doubleClick('idaṁ “jhānan”ti vuccati', 'jhānan')).toBe('“jhānan”ti');
  });

  it('stops at Chinese punctuation', () => {
    expect(doubleClick('如是我聞。一時，佛在舍衛國，告諸比丘：「當修」', '舍衛')).toBe('佛在舍衛國');
    expect(doubleClick('「當修八正道。」', '正道')).toBe('當修八正道');
  });

  it('keeps rare characters, which take two code units', () => {
    expect(doubleClick('。一\u{20000}二。', '一')).toBe('一\u{20000}二');
  });

  it('stops between Chinese and Pāḷi', () => {
    expect(doubleClick('正念sammāsati，離欲', '正念')).toBe('正念');
    expect(doubleClick('正念sammāsati，離欲', 'sammāsati')).toBe('sammāsati');
  });

  it('still joins Pāḷi compounds written with a middle dot', () => {
    expect(doubleClick('dhamma・cakka', 'cakka')).toBe('dhamma・cakka');
    expect(doubleClick('dhamma·cakka', 'cakka')).toBe('dhamma·cakka');
  });
});
