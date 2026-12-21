#!/usr/bin/env python3
"""Builds the folder kodi.madebysimon.dev serves, from the zips package.sh
made: what Kodi's repository add-on reads (addons.xml, each add-on's zip and
art, their SHA-256 files) and a page for people. Older zips already in the
folder stay, up to KEEP versions, so a Kodi holding yesterday's list still
finds what it names. publish.sh runs it.
Run: python3 tools/release/build_site.py SITE_DIR ZIP...
"""
import hashlib
import html
import re
import shutil
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
DOMAIN = "kodi.madebysimon.dev"
REPOSITORY = "repository.next"
SKIN = "skin.next"
KEEP = 3
HEROES = ("hero-dark.jpg", "hero-light.jpg")
FONTS = ("BricolageGrotesque-ExtraBold.ttf", "AtkinsonHyperlegibleNext-Regular.ttf",
         "AtkinsonHyperlegibleNext-Bold.ttf", "bricolage_license.txt", "atkinson_next_license.txt")


def version_key(path):
    return [int(n) for n in re.findall(r"\d+", path.stem.rpartition("-")[2])]


def write_hash(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_name(path.name + ".sha256").write_text(digest)


def contents(archive):
    with zipfile.ZipFile(archive) as z:
        return {i.filename: i.CRC for i in z.infolist()}


def add(site, archive):
    """Puts one add-on's zip and art in the site; returns its addon element."""
    with zipfile.ZipFile(archive) as z:
        addon_id = archive.stem.rpartition("-")[0]
        addon = ElementTree.fromstring(z.read(f"{addon_id}/addon.xml"))
        if archive.name != f"{addon.get('id')}-{addon.get('version')}.zip":
            sys.exit(f"{archive.name} holds {addon.get('id')} {addon.get('version')}")
        folder = site / addon_id
        shutil.rmtree(folder / "resources", ignore_errors=True)
        for asset in addon.iterfind(".//assets/*"):
            target = folder / asset.text
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(f"{addon_id}/{asset.text}"))
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / archive.name
    newer = [z.name for z in folder.glob("*.zip") if version_key(z) > version_key(archive)]
    if newer:
        sys.exit(f"{archive.name} is older than {newer[0]}, already published: Kodi never goes back")
    # One version must always be the same file. The zips differ by their dates
    # alone when another add-on changed, and then the published one stays.
    if target.exists() and contents(target) != contents(archive):
        sys.exit(f"{archive.name} is already published with other content: bump its version")
    if not target.exists():
        shutil.copyfile(archive, target)
    write_hash(target)
    for old in sorted(folder.glob("*.zip"), key=version_key)[:-KEEP]:
        old.unlink()
        old.with_name(old.name + ".sha256").unlink(missing_ok=True)
    return addon


def main():
    site = Path(sys.argv[1])
    site.mkdir(parents=True, exist_ok=True)
    addons = {a.get("id"): a for a in (add(site, Path(z)) for z in sys.argv[2:])}

    root = ElementTree.Element("addons")
    root.extend(addons.values())
    index = site / "addons.xml"
    ElementTree.ElementTree(root).write(index, encoding="UTF-8", xml_declaration=True)
    write_hash(index)

    # At the root too, where a person or Kodi's file manager looks for it.
    installer = f"{REPOSITORY}-{addons[REPOSITORY].get('version')}.zip"
    for old in site.glob(f"{REPOSITORY}-*.zip"):
        old.unlink()
    shutil.copyfile(site / REPOSITORY / installer, site / installer)

    (site / "fonts").mkdir(exist_ok=True)
    for name in FONTS:
        shutil.copyfile(HERE.parents[1] / SKIN / "fonts" / name, site / "fonts" / name)
    for name in HEROES:
        shutil.copyfile(HERE / name, site / name)
    page = (HERE / "index.html").read_text()
    for name, value in {"INSTALLER": installer, "VERSION": addons[SKIN].get("version"),
                        "DOMAIN": DOMAIN}.items():
        page = page.replace("{{" + name + "}}", html.escape(value))
    (site / "index.html").write_text(page)
    (site / "CNAME").write_text(DOMAIN + "\n")
    (site / ".nojekyll").write_text("")


if __name__ == "__main__":
    main()
