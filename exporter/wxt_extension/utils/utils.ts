import { MessageRequest } from '../types/extension';

const PUNCTUATION_REGEX = /[-'\u2018\u2019\u201c\u201d\"'.,;:!?()\[\]{}\\\/\u00b7\u2027\u2219\u22c5\u30fb0-9]/g;

export function cleanWord(word: string): string {
  let cleaned = word
    // Em-dash is a word boundary, not a joinable char \u2014 split on it (e.g.
    // "upakkileso\u2019ti\u2014iti") instead of gluing into "upakkilesotiiti".
    .replace(/\u2014/g, " ")
    .replace(PUNCTUATION_REGEX, "")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();

  // Handle double-click "word expansion" artifact for some Pāli words
  if (cleaned.length >= 6 && cleaned.length % 2 === 0 && !cleaned.includes(" ")) {
    const mid = cleaned.length / 2;
    if (
      cleaned.slice(0, mid).toLowerCase() ===
      cleaned.slice(mid).toLowerCase()
    ) {
      cleaned = cleaned.slice(0, mid);
    }
  }

  return cleaned;
}

// Chinese has no spaces, so its punctuation has to end a word, and so does the border between
// Chinese and Pāḷi. \ud800-\udfff are the halves of rare characters. The dots \u30fb and \uff65
// are left out because cleanWord joins Pāḷi compounds written with \u30fb.
const CHINESE_REGEX = /[\p{Script=Han}\ud800-\udfff]/u;
const CHINESE_PUNCTUATION_REGEX = /[\u3000-\u303f\uff00-\uff64]/;

export function expandSelectionToWord(): void {
  const selection = window.getSelection();
  if (!selection || !selection.rangeCount) return;
  const range = selection.getRangeAt(0);

  // If the selection already spans across multiple nodes, trust it.
  if (range.startContainer !== range.endContainer) return;

  const initialNode = range.startContainer;
  if (initialNode.nodeType !== Node.TEXT_NODE) return;

  // Characters to stop on - SPACE is critical and must never be crossed
  // Note: Closing quotes (’ ”) are removed from stopChars so expansion includes suffixes like ”ti.
  const stopChars = /[ \t\n\r\.\,\;\:\!\?\(\)\[\]\{\}\\\/\*\&\%\$\#\@\+\=\<\>\♦—0-9]/;
  const inChinese = CHINESE_REGEX.test(range.toString().trim().charAt(0));
  const isStop = (char: string) =>
    !char ||
    stopChars.test(char) ||
    CHINESE_REGEX.test(char) !== inChinese ||
    (!inChinese && CHINESE_PUNCTUATION_REGEX.test(char));

  // Explicit space check - spaces should NEVER be crossed under any circumstances
  const isSpace = (char: string) => !char || /[ \t\n\r]/.test(char);

  let startNode: Node | null = initialNode;
  let startOffset = range.startOffset;
  let endNode: Node | null = initialNode;
  let endOffset = range.endOffset;

  // First, ensure the current selection boundaries don't include a space
  // This handles cases where the browser's native double-click included extra whitespace
  if (startNode.nodeValue) {
    while (startOffset < endOffset && isSpace(startNode.nodeValue[startOffset])) {
      startOffset++;
    }
  }
  if (endNode.nodeValue) {
    while (endOffset > startOffset && isSpace(endNode.nodeValue[endOffset - 1])) {
      endOffset--;
    }
  }

  // Helper to find the next/previous text node in the document order
  const getNextTextNode = (node: Node, forward: boolean): Node | null => {
    let current: Node | null = node;
    while (current) {
      // Move to sibling or parent's sibling
      let next: Node | null = forward ? current.nextSibling : current.previousSibling;
      if (!next) {
        current = current.parentElement;
        // Don't cross out of a block element
        if (current && window.getComputedStyle(current as Element).display !== 'inline') return null;
        continue;
      }
      current = next;

      // If we hit a block element or <br> tag, stop
      if (current.nodeType === Node.ELEMENT_NODE) {
        const element = current as Element;
        if (window.getComputedStyle(element).display !== 'inline' || element.tagName.toLowerCase() === 'br') {
          return null;
        }
      }

      // If it's a text node, return it
      if (current.nodeType === Node.TEXT_NODE) return current;

      // If it's an inline element, go inside it
      if (current.nodeType === Node.ELEMENT_NODE) {
        const walker = document.createTreeWalker(current, NodeFilter.SHOW_TEXT, null);
        const textNode = forward ? walker.firstChild() : walker.lastChild();
        if (textNode) return textNode;
      }
    }
    return null;
  };

  // Expand backwards
  while (startNode && startNode.nodeValue) {
    const text = startNode.nodeValue;
    while (startOffset > 0 && !isStop(text[startOffset - 1])) {
      startOffset--;
    }

    if (startOffset === 0) {
      const prev = getNextTextNode(startNode, false);
      // CRITICAL: Check for space at the boundary - never cross a space
      if (prev && prev.nodeValue && prev.nodeValue.length > 0) {
        const lastChar = prev.nodeValue[prev.nodeValue.length - 1];
        // Only continue if the last char is not a space/stop character
        if (!isStop(lastChar) && !isSpace(lastChar)) {
          startNode = prev;
          startOffset = prev.nodeValue.length;
          continue;
        }
      }
    }
    break;
  }

  // Expand forwards
  while (endNode && endNode.nodeValue) {
    const text = endNode.nodeValue;
    while (endOffset < text.length && !isStop(text[endOffset])) {
      endOffset++;
    }

    if (endOffset === text.length) {
      const next = getNextTextNode(endNode, true);
      // CRITICAL: Check for space at the boundary - never cross a space
      if (next && next.nodeValue && next.nodeValue.length > 0) {
        const firstChar = next.nodeValue[0];
        // Only continue if the first char is not a space/stop character
        if (!isStop(firstChar) && !isSpace(firstChar)) {
          endNode = next;
          endOffset = 0;
          continue;
        }
      }
    }
    break;
  }

  // Update selection
  try {
    if (startNode && endNode) {
      selection.setBaseAndExtent(startNode, startOffset, endNode, endOffset);
    }
  } catch (e) {
    console.error("[DPD] Expansion error:", e);
  }
}

export function getSelectedWord(): string | null {
  expandSelectionToWord();
  const selection = window.getSelection();
  const text = selection ? selection.toString().trim() : '';
  if (!text || text === '⇅' || text === '▲' || text === '▼') return null;
  return text;
}

let dragStartX = 0;
let dragStartY = 0;

export function handleMouseDown(e: MouseEvent): void {
  dragStartX = e.clientX;
  dragStartY = e.clientY;
}

export function handleMouseUp(e: MouseEvent): void {
  const target = e.target as Element;
  // Ignore clicks on inputs, textareas, or buttons
  if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.tagName === 'BUTTON' || target.closest('button')) return;

  // Ignore drag-selection search only when within the DPD search bar
  if (target.closest('.dpd-search-box')) return;

  // In-page, drag-selecting inside the panel is for copying, not searching — the
  // searchable text is the host page outside the panel. In the popout the whole
  // result IS the panel, so drag-select must search there (window.dpdIsPopout).
  if (!(window as any).dpdIsPopout && target.closest('#dict-panel-25445')) return;

  const dx = Math.abs(e.clientX - dragStartX);
  const dy = Math.abs(e.clientY - dragStartY);

  // If moved more than 5px, it's likely a drag selection
  if (dx > 5 || dy > 5) {
    const selection = window.getSelection()?.toString().trim();
    if (selection && selection.length > 0) {
      setTimeout(() => {
        const finalSelection = window.getSelection()?.toString().trim();
        if (finalSelection && typeof window.handleSelectedWord === 'function') {
          window.handleSelectedWord(finalSelection);
        }
      }, 10);
    }
  }
}

export function handleDblClick(e: MouseEvent): void {
  const target = e.target as Element;
  // Ignore clicks on inputs, textareas, or buttons
  if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.tagName === 'BUTTON' || target.closest('button')) return;

  // Ignore double-clicks only within the search bar
  if (target.closest('.dpd-search-box')) return;

  const word = getSelectedWord();
  if (word && typeof window.handleSelectedWord === 'function') {
    window.handleSelectedWord(word);
  }
}

export function addListenersToTextElements(): void {
  document.body.removeEventListener("dblclick", handleDblClick);
  document.body.removeEventListener("mousedown", handleMouseDown);
  document.body.removeEventListener("mouseup", handleMouseUp);

  document.body.addEventListener("dblclick", handleDblClick);
  document.body.addEventListener("mousedown", handleMouseDown);
  document.body.addEventListener("mouseup", handleMouseUp);
}

export function removeListenersFromTextElements(): void {
  document.body.removeEventListener("dblclick", handleDblClick);
  document.body.removeEventListener("mousedown", handleMouseDown);
  document.body.removeEventListener("mouseup", handleMouseUp);
}

export function replaceFeedbackSource(html: string, hostname: string = ''): string {
  const browser = (import.meta as any).env.BROWSER;
  const prefix = browser === 'firefox' 
    ? 'dpd-firefox-extension ' 
    : browser === 'chrome' 
      ? 'dpd-chrome-extension ' 
      : 'dpd-browser-extension ';
  
  const source = hostname ? `${prefix}${hostname} ` : prefix.slice(0, -1);
  
  return html.replace(/dpdict\.net\+/g, source);
}

// Attach to window for legacy compatibility if needed, 
// though we should prefer importing these functions directly.
if (typeof window !== 'undefined') {
  window.expandSelectionToWord = expandSelectionToWord;
  window.getSelectedWord = getSelectedWord;
  window.handleMouseDown = handleMouseDown;
  window.handleMouseUp = handleMouseUp;
  window.handleDblClick = handleDblClick;
  window.addListenersToTextElements = addListenersToTextElements;
  window.removeListenersFromTextElements = removeListenersFromTextElements;
}
