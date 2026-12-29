"""Prueft alle Inline-<script>-Bloecke in app.html mit node --check
und ob jede genutzte Tabelle im Vollexport (EXPORT_TABLES) steht."""
import re, subprocess, sys, tempfile, os

src = open(sys.argv[1] if len(sys.argv) > 1 else 'app.html', encoding='utf-8').read()
blocks = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', src, re.DOTALL)
failed = 0
with tempfile.TemporaryDirectory() as d:
    for i, code in enumerate(blocks):
        path = os.path.join(d, f'block{i}.js')
        open(path, 'w', encoding='utf-8').write(code)
        r = subprocess.run(['node', '--check', path], capture_output=True, text=True)
        if r.returncode:
            failed += 1
            print(f'Script-Block {i}: Syntaxfehler\n{r.stderr}')
print(f'{len(blocks)} Script-Bloecke geprueft, {failed} fehlerhaft')

# Reine Anzeige-Einstellungen, bewusst nicht im Export
OHNE_EXPORT = {'user_modul_reihenfolge'}
genutzt = set(re.findall(r"\.from\('([a-z_]+)'\)", src))
liste = re.search(r'const EXPORT_TABLES = \[(.*?)\];', src, re.DOTALL)
export = set(re.findall(r"'([a-z_]+)'", liste.group(1))) if liste else set()
fehlt = sorted(genutzt - export - OHNE_EXPORT)
print('Export vollstaendig' if not fehlt else f'Fehlt in EXPORT_TABLES: {", ".join(fehlt)}')
sys.exit(1 if failed or fehlt else 0)
