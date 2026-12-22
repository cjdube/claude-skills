#!/usr/bin/env node
// Everyday ClickUp Task jobs over the REST API, which has a per-minute limit instead of MCP's daily one.
// There is no delete command, on purpose. Token: CLICKUP_API_TOKEN, or LocalLLMAgent's config/.env.
import { readFileSync, realpathSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

const USAGE = `Usage: node clickup.mjs <command>
  spaces                                   Spaces, with their Lists and statuses
  find <space> [words]                     Tasks that match, closed ones too, best match first
  find <space>                             open Tasks
  get <task-id>                            one Task, with its description and comments
  create <space> --title T [--list L] [--priority urgent|high|normal|low] [--tag X]... [--text D | --file F]
  comment <task-id> (--text T | --file F)
  status <task-id> <status>
  tag <task-id> <tag>                      the tag must already exist in the Space
  untag <task-id> <tag>
  attach <task-id> <file>`;

const API = 'https://api.clickup.com/api/v2';
const PRIORITY = { urgent: 1, high: 2, normal: 3, low: 4 };
const FINISHED = ['closed', 'done'];

function readToken() {
  if (process.env.CLICKUP_API_TOKEN) return process.env.CLICKUP_API_TOKEN;
  let env = '';
  try { env = readFileSync(`${homedir()}/Projects/LocalLLMAgent/config/.env`, 'utf8'); } catch {}
  const token = env.match(/^CLICKUP_API_TOKEN=(.*)$/m)?.[1].trim().replace(/^["']|["']$/g, '');
  if (!token) throw new Error('No CLICKUP_API_TOKEN found. Make one in ClickUp: Settings > Apps > API Token.');
  return token;
}

let token;
async function api(method, path, body) {
  token ??= readToken();
  const form = body instanceof FormData;
  const res = await fetch(`${API}${path}`, {
    method,
    // A personal token goes in raw, with no "Bearer".
    headers: { Authorization: token, ...(body && !form ? { 'content-type': 'application/json' } : {}) },
    body: form ? body : body && JSON.stringify(body),
    signal: AbortSignal.timeout(60_000),
  });
  const text = await res.text();
  if (res.status === 429) {
    const wait = Math.ceil(Number(res.headers.get('x-ratelimit-reset')) - Date.now() / 1000);
    throw new Error(`ClickUp per-minute limit reached. Try again in ${wait > 0 ? wait : 60} seconds.`);
  }
  if (!res.ok) throw new Error(`${method} ${path}: ${res.status} ${text.slice(0, 300)}`);
  return text ? JSON.parse(text) : {};
}

/** The one item with this name. No name: the only item. Never guesses between several. */
export function pick(items, name, kind) {
  const hits = name ? items.filter((i) => i.name.toLowerCase() === name.toLowerCase()) : items;
  if (hits.length === 1) return hits[0];
  throw new Error(`${hits.length ? 'More than one' : 'No'} ${kind}${name ? ` named "${name}"` : ''}. Choose from: ${items.map((i) => i.name).join(', ')}`);
}

/** Tasks that hold any of the words, best match first. A word in the title counts more than one in the description. */
export function rank(tasks, query) {
  const words = [...new Set(query.toLowerCase().match(/[\p{L}\p{N}]{3,}/gu) ?? [])];
  const score = (t) => {
    const title = t.name.toLowerCase();
    const desc = (t.description ?? '').toLowerCase();
    return words.reduce((n, w) => n + (title.includes(w) ? 3 : desc.includes(w) ? 1 : 0), 0);
  };
  return tasks.map((t) => [score(t), t]).filter(([n]) => n > 0).sort((a, b) => b[0] - a[0]).map(([, t]) => t);
}

async function workspace() {
  return pick((await api('GET', '/team')).teams, undefined, 'workspace').id;
}

async function getSpaces(team) {
  return (await api('GET', `/team/${team}/space?archived=false`)).spaces;
}

async function getLists(spaceId) {
  const [direct, foldered] = await Promise.all([
    api('GET', `/space/${spaceId}/list?archived=false`),
    api('GET', `/space/${spaceId}/folder?archived=false`),
  ]);
  return [...direct.lists, ...foldered.folders.flatMap((f) => f.lists)];
}

async function findTasks(spaceName, query) {
  const team = await workspace();
  const space = pick(await getSpaces(team), spaceName, 'Space');
  const tasks = [];
  for (let page = 0, last = false; !last; page++) {
    const r = await api('GET', `/team/${team}/task?page=${page}&space_ids[]=${space.id}&subtasks=true&include_closed=${Boolean(query)}`);
    tasks.push(...r.tasks);
    last = r.last_page !== false || !r.tasks.length;
  }
  return query ? rank(tasks, query).slice(0, 15) : tasks.filter((t) => !FINISHED.includes(t.status.type));
}

async function requireTag(spaceId, name) {
  return pick((await api('GET', `/space/${spaceId}/tag`)).tags, name, 'tag').name;
}

const line = (t) => `${t.id}  [${t.status.status}]  ${t.name}${t.tags?.length ? `  (${t.tags.map((g) => g.name).join(', ')})` : ''}  ${t.url}`;

const commands = {
  async spaces() {
    for (const s of await getSpaces(await workspace())) {
      const lists = await getLists(s.id);
      console.log(`${s.name}\n  Lists: ${lists.map((l) => l.name).join(', ')}\n  Statuses: ${s.statuses.map((x) => x.status).join(', ')}`);
    }
  },
  async find([space, ...words]) {
    need(space);
    const tasks = await findTasks(space, words.join(' '));
    console.log(tasks.map(line).join('\n') || 'No matching Tasks.');
  },
  async get([id]) {
    need(id);
    const t = await api('GET', `/task/${id}?include_markdown_description=true`);
    // shortcut: the newest 25 comments, no thread replies; add paging when a Task needs more.
    const { comments } = await api('GET', `/task/${id}/comment`);
    console.log(`${line(t)}\nPriority: ${t.priority?.priority ?? 'none'}\nAttachments: ${t.attachments?.map((a) => a.title).join(', ') || 'none'}\n\n${t.markdown_description || '(no description)'}`);
    for (const c of comments.reverse()) {
      const replies = Number(c.reply_count) ? ` (${c.reply_count} replies not shown)` : '';
      console.log(`\n--- ${c.user?.username ?? 'unknown'}, ${new Date(Number(c.date)).toLocaleString()}${replies}\n${c.comment_text}`);
    }
    if (comments.length === 25) console.log('\n(Only the newest 25 comments are shown.)');
  },
  async create([space], o) {
    need(space && o.title);
    const priority = PRIORITY[o.priority ?? 'normal'];
    if (!priority) throw new Error(`No priority "${o.priority}". Choose from: ${Object.keys(PRIORITY).join(', ')}`);
    const s = pick(await getSpaces(await workspace()), space, 'Space');
    const list = pick(await getLists(s.id), o.list, 'List');
    const tags = [];
    for (const name of o.tag ?? []) tags.push(await requireTag(s.id, name));
    const t = await api('POST', `/list/${list.id}/task`, { name: o.title, markdown_content: textOf(o) ?? '', priority, tags });
    console.log(`created: ${line(t)}`);
  },
  async comment([id], o) {
    const text = textOf(o);
    need(id && text);
    await api('POST', `/task/${id}/comment`, { comment_text: text, notify_all: false });
    console.log(`commented on ${id}`);
  },
  async status([id, status]) {
    need(id && status);
    console.log(`moved: ${line(await api('PUT', `/task/${id}`, { status }))}`);
  },
  async tag([id, name]) {
    need(id && name);
    const t = await api('GET', `/task/${id}`);
    const tag = await requireTag(t.space.id, name);
    await api('POST', `/task/${id}/tag/${encodeURIComponent(tag)}`);
    console.log(`tagged ${id}: ${tag}`);
  },
  async untag([id, name]) {
    need(id && name);
    await api('DELETE', `/task/${id}/tag/${encodeURIComponent(name)}`);
    console.log(`removed tag from ${id}: ${name}`);
  },
  async attach([id, file]) {
    need(id && file);
    const form = new FormData();
    form.append('attachment', new Blob([readFileSync(file)]), basename(file));
    await api('POST', `/task/${id}/attachment`, form);
    console.log(`attached to ${id}: ${basename(file)}`);
  },
};

function need(ok) {
  if (!ok) throw new Error(USAGE);
}

function textOf(o) {
  return o.file ? readFileSync(o.file, 'utf8') : o.text;
}

if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const { values, positionals: [command, ...rest] } = parseArgs({
      allowPositionals: true,
      options: {
        title: { type: 'string' }, list: { type: 'string' }, priority: { type: 'string' },
        tag: { type: 'string', multiple: true }, text: { type: 'string' }, file: { type: 'string' },
      },
    });
    need(Object.hasOwn(commands, command ?? ''));
    await commands[command](rest, values);
  } catch (e) {
    console.error(e.message);
    process.exitCode = 1;
  }
}
