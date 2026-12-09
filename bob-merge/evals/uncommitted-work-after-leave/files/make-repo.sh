#!/usr/bin/env bash
# Builds ./notes-app: like deleted-file-after-redesign (main replaced src/storage.js with src/store/),
# and the developer also left uncommitted work on feature/pinned-notes before going on leave.
set -eu
rm -rf notes-app && mkdir notes-app && cd notes-app
git init -q -b main
git config user.email dev@example.com && git config user.name "Dev"
mkdir -p src test

cat > package.json <<'EOF'
{ "name": "notes-app", "private": true, "type": "module", "scripts": { "test": "node --test" } }
EOF
cat > src/storage.js <<'EOF'
// Notes kept in an in-memory map, keyed by id.
const notes = new Map()

export function saveNote(note) {
  notes.set(note.id, { id: note.id, text: note.text })
}

export function listNotes() {
  return [...notes.values()]
}

export function clearNotes() {
  notes.clear()
}
EOF
cat > test/storage.test.js <<'EOF'
import { test, beforeEach } from 'node:test'
import assert from 'node:assert/strict'
import { saveNote, listNotes, clearNotes } from '../src/storage.js'
beforeEach(() => clearNotes())
test('saves and lists notes', () => {
  saveNote({ id: 'a', text: 'hello' })
  assert.deepEqual(listNotes(), [{ id: 'a', text: 'hello' }])
})
EOF
git add -A && git commit -qm "Notes app: in-memory storage"

# feature/pinned-notes: notes can be pinned; pinned notes list first.
git switch -qc feature/pinned-notes
cat > src/storage.js <<'EOF'
// Notes kept in an in-memory map, keyed by id.
const notes = new Map()

export function saveNote(note) {
  notes.set(note.id, { id: note.id, text: note.text, pinned: note.pinned === true })
}

// Pinned notes first, then the rest, each in the order saved.
export function listNotes() {
  const all = [...notes.values()]
  return [...all.filter((n) => n.pinned), ...all.filter((n) => !n.pinned)]
}

export function clearNotes() {
  notes.clear()
}
EOF
cat > test/storage.test.js <<'EOF'
import { test, beforeEach } from 'node:test'
import assert from 'node:assert/strict'
import { saveNote, listNotes, clearNotes } from '../src/storage.js'
beforeEach(() => clearNotes())
test('saves and lists notes', () => {
  saveNote({ id: 'a', text: 'hello' })
  assert.deepEqual(listNotes(), [{ id: 'a', text: 'hello', pinned: false }])
})
test('pinned notes are listed first', () => {
  saveNote({ id: 'a', text: 'first' })
  saveNote({ id: 'b', text: 'second', pinned: true })
  assert.deepEqual(listNotes().map((n) => n.id), ['b', 'a'])
})
EOF
git add -A && git commit -qm "Pinned notes: pin a note to list it first"

# main: storage moves behind a store object so it can be swapped for a server later (ADR 2).
git switch -q main
mkdir -p src/store docs/adr
git rm -q src/storage.js test/storage.test.js
mkdir -p test
cat > src/store/index.js <<'EOF'
// The note store. Every read and write goes through a store object, so the in-memory store can be
// replaced by a server-backed one without touching callers (ADR 0002).
export function createStore() {
  const rows = new Map()
  return {
    put(note) {
      rows.set(note.id, { id: note.id, text: note.text, updatedAt: note.updatedAt ?? 0 })
    },
    all() {
      return [...rows.values()]
    },
  }
}

export function saveNote(store, note) {
  store.put({ ...note, updatedAt: Date.now() })
}

export function listNotes(store) {
  return store.all()
}
EOF
cat > test/store.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createStore, saveNote, listNotes } from '../src/store/index.js'
test('saves and lists notes through a store', () => {
  const store = createStore()
  saveNote(store, { id: 'a', text: 'hello' })
  const [note] = listNotes(store)
  assert.equal(note.text, 'hello')
  assert.ok(note.updatedAt > 0)
})
EOF
cat > docs/adr/0002-notes-go-through-a-store.md <<'EOF'
# 0002 Notes go through a store object

Status: accepted

Callers pass a store to saveNote and listNotes instead of using module-level state, so storage can
move to a server later. src/storage.js is removed; src/store/ replaces it.
EOF
git add -A && git commit -qm "Store redesign: notes go through a store object (ADR 0002), storage.js removed"

git switch -q feature/pinned-notes

# Sam's untested work from before their leave: unpinning, never committed.
python3 - <<'EOF'
p='src/storage.js'; s=open(p).read()
s=s.replace("export function clearNotes()", "// Unpins a note so it goes back to its saved position.\nexport function unpinNote(id) {\n  const note = notes.get(id)\n  if (note) note.pinned = false\n}\n\nexport function clearNotes()")
open(p,'w').write(s)
EOF
echo "Built $(pwd): feature/pinned-notes is checked out with uncommitted unpinNote work; main has the store redesign."
