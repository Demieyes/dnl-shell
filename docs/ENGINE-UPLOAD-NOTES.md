# Engine upload — notes for our own uploader

Seen in Dylan's own signed-in Engine Studio tab (studio.engine.io), 2026-12-13,
while uploading Dumpster Fire. These are notes on the site's API shape only;
the uploader will be written fresh.

## Auth
- Same-origin calls to `https://studio.engine.io/api/...` using the signed-in
  browser session (cookie). Our tool must run on Dylan's PC and keep the
  session there.

## Games
- `GET  /api/teams/{team}/games` — list games
- `GET  /api/teams/{team}/games/{game}` — one game
- `GET  /api/teams/{team}/games/{game}/versions` — uploaded math/front versions
- Create game: the "Create new game" form (name → slug), endpoint not captured yet.

## Files (the site uploads one file at a time, ~215 calls for the front end)
- `POST /api/file/upload` — per-file upload start (body shape not captured yet)
- `POST /api/file/multiupload` — big files in parts. Body:
  `{filename, team, game, path, size (> ChunkSize), parts:[{etag, number, size}]}`
  → `{key, uploadID, parts:[{url, size, number, complete}]}` (url = presigned part PUT)
- `POST /api/file/complete` — `{team, game, uploadID, key, parts:[{etag,size,number}]}` → `{etag}`
- `POST /api/file/copy`, `/api/file/multicopy` — reuse already-uploaded files (skip unchanged)
- `POST /api/file/delete`
- `GET  /api/file/game/{team}/{game}/scratch/{path}` — what's on the server now
- `POST /api/file/publish/math`, `POST /api/file/publish/front` — the "Publish"
  button (makes a new version). Never call without Dylan's yes.

## Media
- `GET /api/asset/{team}/{game}/media` — list; tiles have ratio, background/
  foreground asset, x/y/scale/brightness fields.

## Still to capture
- `/api/file/upload` body and the ChunkSize value
- create-game and media-upload endpoints
- publish bodies

## Plan
A small script on Dylan's PC (run by Claude through the desktop app's folder
link): create game → upload math folder → upload front folder → upload media →
stop before Publish / Start Approval for Dylan to confirm.
