# Server

This directory contains the standalone Python TCP server and the resource copies it needs at runtime.

## Run

```powershell
python server.py --host 0.0.0.0 --port 8989 --game-ip 127.0.0.1 --game-port 8989
```

The default SQLite database is `data.sqlite3` in this directory. Use `--db` or `MOER_DB` to point to a different database.

## Contents

- `server.py`: protocol handling and server entry point.
- `data.sqlite3`: default local server state.
- `res/`: copied XML resources used by the server.
- `res/config/client_core/`: extracted XML config files from decompiled client BinaryData.

Runtime resources should live under `res/`. If the server needs another file from a decompiled SWF, extract/copy only that file into the matching `res/` subdirectory, use a descriptive extension such as `.xml` when the content is XML, and reference it from there instead of reading from `decompiled/` directly.
