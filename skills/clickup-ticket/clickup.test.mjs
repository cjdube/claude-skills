// Run: node --test clickup.test.mjs   (no network, no token)
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { pick, rank } from './clickup.mjs';

const lists = [{ name: 'Backlog' }, { name: 'Ideas' }];

test('pick matches a name in any case and never guesses', () => {
  assert.equal(pick(lists, 'backlog', 'List').name, 'Backlog');
  assert.equal(pick([lists[0]], undefined, 'List').name, 'Backlog');
  assert.throws(() => pick(lists, undefined, 'List'), /More than one List.*Backlog, Ideas/);
  assert.throws(() => pick(lists, 'Bugs', 'List'), /No List named "Bugs"/);
});

test('rank puts title matches first and drops Tasks with no match', () => {
  const tasks = [
    { name: 'Fix login', description: 'the search page' },
    { name: 'Slow search page' },
    { name: 'Other', description: null },
  ];
  assert.deepEqual(rank(tasks, 'Search page is slow').map((t) => t.name), ['Slow search page', 'Fix login']);
});
