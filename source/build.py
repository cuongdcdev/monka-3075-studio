"""Create a single-file Python zip application with only the runtime assets."""
from pathlib import Path
import zipapp
root = Path(__file__).resolve().parent
runtime = {"__main__.py", "commands.py", "pets.py", "protocol.py", "wired.py",
           "friends_classic.py", "friends_a.py", "friends_b.py",
           "friends_c.py", "friends_d.py", "friends_e.py", "events.py",
           "settings.js", "README.md", "AUTOMATION.md",
           "winwired.py", "layout.json", "index.html", "style.css", "editor.js", "lighting.js",
           "saira.woff2", "OFL.txt"}
zipapp.create_archive(root, target=root.parent/"MK3075.pyz", compressed=True,
                      filter=lambda p: str(p) in runtime)
