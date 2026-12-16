import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
const flag = read('bavaria.txt');
const script = read('index.html').match(/<script>([\s\S]*?)<\/script>/)[1];

// Exercise the page handlers without a browser or access to the real clipboard.
function page(clipboard) {
  const elements = { bavaria: { textContent: flag }, received: {}, result: {}, copy: {}, message: {} };
  const selection = { selectAllChildren: node => { elements.selected = node; } };
  runInNewContext(script, {
    document: { getElementById: id => elements[id] },
    navigator: { clipboard },
    window: { getSelection: () => selection },
  });
  return elements;
}

test('copy and paste preserve the sequence as one grapheme', async () => {
  let copied;
  const ui = page({ writeText: async text => { copied = text; } });
  await ui.copy.onclick();
  assert.equal(copied, flag);
  assert.equal([...new Intl.Segmenter('en').segment(copied)].length, 1);
  ui.received.oninput({ target: { value: copied } });
  assert.match(ui.result.textContent, /Exact match/);
});

test('missing tags, a missing terminator, and extra characters are reported', () => {
  const ui = page();
  for (const value of ['🏴', [...flag].slice(0, -1).join(''), flag + ' ']) {
    ui.received.oninput({ target: { value } });
    assert.match(ui.result.textContent, /Different text. Received U\+1F3F4/);
  }
  ui.received.oninput({ target: { value: '' } });
  assert.equal(ui.result.textContent, '');
});

test('select the text when clipboard access is unavailable', async () => {
  const ui = page();
  await ui.copy.onclick();
  assert.equal(ui.selected, ui.bavaria);
});
