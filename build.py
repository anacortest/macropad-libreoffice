"""Build one deterministic Macro Deck ZIP per application and icon theme."""
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
SUITE = json.loads((ROOT / "suite.json").read_text(encoding="utf-8"))


def profile(app, platform):
    spec = SUITE["apps"][app]
    prefix = SUITE["id"] + "_" + app
    root = prefix + "_root"
    seen = set()

    def buttons(rows):
        result = []
        for key, label, icon, shortcut in rows:
            if key in seen:
                raise ValueError(f"{app}: duplicate button {key}")
            seen.add(key)
            if shortcut.startswith("@"):
                target = shortcut[1:]
                if target not in spec["menus"]:
                    raise ValueError(f"{app}: unknown submenu {target}")
                action = dict(type="stack_op", op="push", panel=prefix + "_" + target)
            else:
                action = dict(type="shortcut", combo=shortcut)
            symbol = SUITE["icons"][icon] if platform == "windows" else icon + "-symbolic"
            result.append(dict(id=prefix + "_" + key, label=label, icon=symbol, action=action))
        return result

    manifest = dict(format=1, root=root, author="Macro Deck", version=SUITE["version"],
                    description=spec["description"], applications=spec["rules"],
                    dependencies=[spec["name"], "Macro Deck with shortcut support"],
                    compatibility={"config": 1}, icon=spec["icon"],
                    toolbar=buttons(SUITE["toolbar"]))
    panels = {root: dict(title=spec["title"], buttons=buttons(spec["buttons"]))}
    for key, menu in spec["menus"].items():
        panels[prefix + "_" + key] = dict(title=menu["title"], buttons=buttons(menu["buttons"]))
    rules = [dict(root_panel=root, **rule) for rule in spec["rules"]]
    return manifest, dict(panels=panels, window_rules=rules)


def build():
    packages = []
    for platform in ("gnome", "windows"):
        out = ROOT / "dist" / platform
        out.mkdir(parents=True, exist_ok=True)
        checksums = []
        for app in SUITE["apps"]:
            meta, data = profile(app, platform)
            output = out / (app + ".macrodeck")
            with ZipFile(output, "w") as archive:
                for name, value in (("manifest.json", meta), ("profile.json", data)):
                    archive.writestr(ZipInfo(name), json.dumps(value, indent=2), ZIP_DEFLATED)
                for name in ("README.md", "LICENSE"):
                    archive.writestr(ZipInfo(name), (ROOT / name).read_bytes(), ZIP_DEFLATED)
            packages.append(output)
            checksums.append(hashlib.sha256(output.read_bytes()).hexdigest() + "  " + output.name)
        (out / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="ascii")

        packages.append(out / "SHA256SUMS")

    dist = ROOT / "dist"
    with ZipFile(dist / (SUITE["project"] + ".zip"), "w") as archive:
        for path in packages:
            archive.writestr(ZipInfo(path.relative_to(dist).as_posix()), path.read_bytes())
        for name in ("README.md", "LICENSE"):
            archive.writestr(ZipInfo(name), (ROOT / name).read_bytes(), ZIP_DEFLATED)


if __name__ == "__main__":
    build()
    print("Profiles written to", ROOT / "dist")
