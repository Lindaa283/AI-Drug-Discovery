"""Pack a single-threaded Godot 4.4.1 Web export as one offline HTML file."""
import base64
import gzip
import json
import re
import sys
from pathlib import Path

directory, destination = map(Path, sys.argv[1:3])
html = (directory / "index.html").read_text()
for asset in ("index.png", "index.icon.png", "index.apple-touch-icon.png"):
    uri = "data:image/png;base64," + base64.b64encode((directory / asset).read_bytes()).decode()
    html = html.replace(f'"{asset}"', f'"{uri}"')

engine = (directory / "index.js").read_text()
for suffix in ("audio.worklet.js", "audio.position.worklet.js"):
    data = base64.b64encode((directory / f"index.{suffix}").read_bytes()).decode()
    pattern = "`" + "${loadPath}." + suffix + "`"
    if pattern not in engine:
        raise ValueError(f"Godot worklet lookup changed: {suffix}")
    engine = engine.replace(pattern, json.dumps("data:text/javascript;base64," + data))
# Local files have no service worker registration. The packaged build has no PWA.
engine = engine.replace('"serviceWorker"in navigator', '(location.protocol!=="file:" && "serviceWorker"in navigator)')
resources = {}
for asset in ("index.wasm", "index.pck"):
    payload = gzip.compress((directory / asset).read_bytes(), compresslevel=8, mtime=0)
    resources[asset] = base64.b64encode(payload).decode()
loader = """
const bundledGodotFiles = __RESOURCES__;
const originalFetch = window.fetch.bind(window);
window.fetch = (input, options) => {
    const name = String(input.url || input).split('/').pop();
    if (!Object.hasOwn(bundledGodotFiles, name)) return originalFetch(input, options);
    const bytes = Uint8Array.from(atob(bundledGodotFiles[name]), c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const type = name.endsWith('.wasm') ? 'application/wasm' : 'application/octet-stream';
    return Promise.resolve(new Response(stream, {headers: {'Content-Type': type}}));
};
""".replace("__RESOURCES__", json.dumps(resources))
engine = re.sub("</script", r"<\\/script", engine, flags=re.I)
html = html.replace('<script src="index.js"></script>', f"<script>{loader}</script><script>{engine}</script>")
destination.write_text(html)
