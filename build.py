"""Build the two upload archives using only the Python standard library."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from hashlib import sha256

base = Path(__file__).resolve().parent
out = base / "packages"
plugin = base / "plugins" / "watch-check"
skill = plugin / "skills" / "watch-check"
include = ["SKILL.md", "phase.md", "agents/openai.yaml",
           "scripts/evidence.py", "scripts/phase.py", "scripts/timing.py"]


def build(filename, files, root):
    target = out / filename
    with ZipFile(target, "w") as z:
        for source in files:
            info = ZipInfo(source.relative_to(root).as_posix())
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            z.writestr(info, source.read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(target) as z:
        assert not z.testzip()
    return sha256(target.read_bytes()).hexdigest() + "  " + filename


if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    files = [skill / name for name in include]
    hashes = [build("watch-check.zip", files, skill.parent),
              build("watch-check-plugin.zip", [plugin / "plugin.json", *files], plugin)]
    (out / "SHA256SUMS").write_bytes(("\n".join(hashes)+"\n").encode())
    print(*hashes, sep="\n")
