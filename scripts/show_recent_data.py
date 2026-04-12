import sqlite3

conn = sqlite3.connect('data/metadata.db')
cur = conn.cursor()
cur.execute('SELECT source, domain, timestamp, title FROM documents ORDER BY rowid DESC LIMIT 15')
rows = cur.fetchall()

with open('recent_data.txt', 'w', encoding='utf-8') as f:
    f.write("\n--- RECENTLY INGESTED LIVE DATA ---\n")
    for r in rows:
        source = str(r[0]).upper()
        domain = str(r[1])
        ts = str(r[2])[:16]
        title = str(r[3]).strip()
        if len(title) > 75:
            title = title[:72] + "..."
        title = title.replace("\n", " ").replace("\r", "")
        f.write(f"[{ts}] {source} | {domain.upper()} | {title}\n")
