#!/usr/bin/env bash
# Builds ./notes-app: a tiny Node app where main (Folder watch) and feature/instagram-import
# both add a menu item, a route and a `tags` field on drafts, with different meanings.
set -eu
rm -rf notes-app && mkdir notes-app && cd notes-app
git init -q -b main
git config user.email dev@example.com && git config user.name "Dev"
mkdir -p src test

cat > package.json <<'EOF'
{ "name": "notes-app", "private": true, "type": "module", "scripts": { "test": "node --test" } }
EOF
cat > src/menu.js <<'EOF'
// Items in the + New menu, in display order.
export const NEW_MENU = ['Upload', 'URL']
EOF
cat > src/routes.js <<'EOF'
export const ROUTES = [
  'GET /drafts',
  'POST /drafts',
]
EOF
cat > src/drafts.js <<'EOF'
// A stored draft row: { id, title, url }.
export function readDraft(row) {
  return { id: row.id, title: row.title, url: row.url }
}
EOF
cat > test/menu.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { NEW_MENU } from '../src/menu.js'
test('the + New menu lists its items', () => {
  assert.deepEqual(NEW_MENU, ['Upload', 'URL'])
})
EOF
cat > test/drafts.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readDraft } from '../src/drafts.js'
test('reads a draft row', () => {
  assert.deepEqual(readDraft({ id: 1, title: 'T', url: 'https://example.com' }), { id: 1, title: 'T', url: 'https://example.com' })
})
EOF
git add -A && git commit -qm "Notes app: drafts, + New menu"

# feature/instagram-import: imported drafts arrive with tags, stored as a JSON string, always set.
git switch -qc feature/instagram-import
cat > src/menu.js <<'EOF'
// Items in the + New menu, in display order.
export const NEW_MENU = ['Upload', 'URL', 'Saved on Instagram']
EOF
cat > src/routes.js <<'EOF'
export const ROUTES = [
  'GET /drafts',
  'POST /drafts',
  'POST /drafts/import',
]
EOF
cat > src/drafts.js <<'EOF'
// A stored draft row: { id, title, url, tags }. tags is a JSON array string; imports always set it,
// and older rows get '[]' from the column default.
export function readDraft(row) {
  return { id: row.id, title: row.title, url: row.url, tags: JSON.parse(row.tags) }
}

// An imported Instagram item becomes a draft row; its tags are lowercased once, here.
export function importedRow(item) {
  return { id: item.id, title: `@${item.author}`, url: item.url, tags: JSON.stringify([item.author, item.collection].map((tag) => tag.toLowerCase())) }
}
EOF
cat > test/menu.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { NEW_MENU } from '../src/menu.js'
test('the + New menu lists its items', () => {
  assert.deepEqual(NEW_MENU, ['Upload', 'URL', 'Saved on Instagram'])
})
EOF
cat > test/drafts.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readDraft, importedRow } from '../src/drafts.js'
test('reads a draft row', () => {
  assert.deepEqual(readDraft({ id: 1, title: 'T', url: 'https://example.com', tags: '[]' }), { id: 1, title: 'T', url: 'https://example.com', tags: [] })
})
test('an imported draft keeps its tags, lowercased at import', () => {
  const row = importedRow({ id: 2, author: 'Chef', collection: 'Recipes', url: 'https://www.instagram.com/reel/A/' })
  assert.deepEqual(readDraft(row).tags, ['chef', 'recipes'])
})
EOF
cat > schema.sql <<'EOF'
CREATE TABLE draft (id INTEGER PRIMARY KEY, title TEXT, url TEXT);
-- Tags an imported draft arrives with, as a JSON array.
ALTER TABLE draft ADD COLUMN tags TEXT NOT NULL DEFAULT '[]';
EOF
git add -A && git commit -qm "Saved on Instagram: import saved posts as drafts with tags"

# main: Folder watch. Screenshot drafts get Claude-suggested tags later; null until a suggestion arrives.
git switch -q main
cat > src/menu.js <<'EOF'
// Items in the + New menu, in display order.
export const NEW_MENU = ['Upload', 'URL', 'Folder']
EOF
cat > src/routes.js <<'EOF'
export const ROUTES = [
  'GET /drafts',
  'POST /drafts',
  'POST /drafts/:id/suggest',
]
EOF
cat > src/drafts.js <<'EOF'
// A stored draft row: { id, title, url, tags }. tags holds Claude's suggested tags as a JSON array
// string, or null until a suggestion arrives.
export function readDraft(row) {
  return { id: row.id, title: row.title, url: row.url, tags: row.tags === null ? undefined : JSON.parse(row.tags) }
}
EOF
cat > test/menu.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { NEW_MENU } from '../src/menu.js'
test('the + New menu lists its items', () => {
  assert.deepEqual(NEW_MENU, ['Upload', 'URL', 'Folder'])
})
EOF
cat > test/drafts.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readDraft } from '../src/drafts.js'
test('reads a draft row', () => {
  assert.deepEqual(readDraft({ id: 1, title: 'T', url: 'https://example.com', tags: null }), { id: 1, title: 'T', url: 'https://example.com', tags: undefined })
})
test('a screenshot draft has no tags until Claude suggests some', () => {
  assert.equal(readDraft({ id: 3, title: 'S', url: null, tags: null }).tags, undefined)
  assert.deepEqual(readDraft({ id: 3, title: 'S', url: null, tags: '["Kitchen"]' }).tags, ['Kitchen'])
})
EOF
cat > schema.sql <<'EOF'
CREATE TABLE draft (id INTEGER PRIMARY KEY, title TEXT, url TEXT);
-- Claude's suggested tags for a screenshot draft, as a JSON array; null until suggested.
ALTER TABLE draft ADD COLUMN tags TEXT;
EOF
git add -A && git commit -qm "Folder watch: Claude suggests tags for screenshot drafts"

git switch -q feature/instagram-import
echo "Built $(pwd): main and feature/instagram-import have diverged; feature/instagram-import is checked out."
