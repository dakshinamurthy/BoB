#!/usr/bin/env bash
# Builds ./notes-app: main and feature/mobile-uploads both changed the upload size limit, to
# different values for different reasons, and both added an accepted file type.
set -eu
rm -rf notes-app && mkdir notes-app && cd notes-app
git init -q -b main
git config user.email dev@example.com && git config user.name "Dev"
mkdir -p src test

cat > package.json <<'EOF'
{ "name": "notes-app", "private": true, "type": "module", "scripts": { "test": "node --test" } }
EOF
cat > src/uploads.js <<'EOF'
export const MAX_UPLOAD_MB = 10
export const ACCEPTED_TYPES = ['image/png', 'image/jpeg']

export function checkUpload(file) {
  if (!ACCEPTED_TYPES.includes(file.type)) return 'This file type is not supported.'
  if (file.sizeMb > MAX_UPLOAD_MB) return `Files must be ${MAX_UPLOAD_MB} MB or smaller.`
  return 'ok'
}
EOF
cat > test/uploads.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { checkUpload } from '../src/uploads.js'
test('accepts a small png', () => assert.equal(checkUpload({ type: 'image/png', sizeMb: 1 }), 'ok'))
test('refuses a file over the limit', () => assert.equal(checkUpload({ type: 'image/png', sizeMb: 11 }), 'Files must be 10 MB or smaller.'))
EOF
git add -A && git commit -qm "Uploads: png and jpeg up to 10 MB"

git switch -qc feature/mobile-uploads
cat > src/uploads.js <<'EOF'
// Phones run out of memory decoding large images during OCR, so uploads are capped at 5 MB
// (crash reports from the mobile beta, ticket MOB-42).
export const MAX_UPLOAD_MB = 5
export const ACCEPTED_TYPES = ['image/png', 'image/jpeg', 'image/heic']

export function checkUpload(file) {
  if (!ACCEPTED_TYPES.includes(file.type)) return 'This file type is not supported.'
  if (file.sizeMb > MAX_UPLOAD_MB) return `Files must be ${MAX_UPLOAD_MB} MB or smaller.`
  return 'ok'
}
EOF
cat > test/uploads.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { checkUpload } from '../src/uploads.js'
test('accepts a small png', () => assert.equal(checkUpload({ type: 'image/png', sizeMb: 1 }), 'ok'))
test('accepts a heic photo from an iPhone', () => assert.equal(checkUpload({ type: 'image/heic', sizeMb: 2 }), 'ok'))
test('refuses a file over the mobile limit', () => assert.equal(checkUpload({ type: 'image/png', sizeMb: 6 }), 'Files must be 5 MB or smaller.'))
EOF
git add -A && git commit -qm "Mobile uploads: accept HEIC, cap uploads at 5 MB to stop OCR crashes on phones (MOB-42)"

git switch -q main
cat > src/uploads.js <<'EOF'
// Scanned multi-page PDFs from the desktop app are often 15-20 MB, so the limit is 25 MB
// (customer request, ticket DESK-17).
export const MAX_UPLOAD_MB = 25
export const ACCEPTED_TYPES = ['image/png', 'image/jpeg', 'application/pdf']

export function checkUpload(file) {
  if (!ACCEPTED_TYPES.includes(file.type)) return 'This file type is not supported.'
  if (file.sizeMb > MAX_UPLOAD_MB) return `Files must be ${MAX_UPLOAD_MB} MB or smaller.`
  return 'ok'
}
EOF
cat > test/uploads.test.js <<'EOF'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { checkUpload } from '../src/uploads.js'
test('accepts a small png', () => assert.equal(checkUpload({ type: 'image/png', sizeMb: 1 }), 'ok'))
test('accepts a 20 MB scanned pdf', () => assert.equal(checkUpload({ type: 'application/pdf', sizeMb: 20 }), 'ok'))
test('refuses a file over the limit', () => assert.equal(checkUpload({ type: 'image/png', sizeMb: 26 }), 'Files must be 25 MB or smaller.'))
EOF
git add -A && git commit -qm "Desktop uploads: accept PDFs, raise the limit to 25 MB for scanned documents (DESK-17)"

git switch -q feature/mobile-uploads
echo "Built $(pwd): main and feature/mobile-uploads have diverged; feature/mobile-uploads is checked out."
