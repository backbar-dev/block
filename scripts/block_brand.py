"""Validate the site's brand pack and generate its Hugo import.

The calling site supplies the root. The tool can live in a separate,
pinned Block checkout and never reads that checkout's own brand files.
"""

import re
from pathlib import Path

# The kit's module of brand packs, fonts and status colours. Every site
# imports it; a pack from another module is imported beside it.
KIT_MODULE = "github.com/backbar-dev/label"
DEFAULT_BRAND = {"name": "neutral", "module": KIT_MODULE}
# The files every pack holds (the brand pack contract in Label).
PACK_FILES = ("brand.yaml", "brand.css", "logo.svg", "logo-on-band.svg", "icon.svg")
PACK_NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,31}$")
# A Go module path: a host with a dot, then one or more path elements.
MODULE_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+(/[A-Za-z0-9._~-]+)+$")
# hugo.toml's import of the pack's module, inside [module].
PACK_BEGIN = "  # >>> the brand pack's module, written from site.yaml by `make access`"
PACK_END = "  # <<< end of the brand pack's module"
# Hugo fetches every module straight from its Git host (its module.private
# setting defaults to all), so a private pack needs only Git's sign-in.
PRIVATE_HINT = (
    "If the pack's repository is private, first run gh auth setup-git, so that Git can read "
    "{owner} with your GitHub sign-in."
)


def brand_ref(site: dict) -> dict:
    """The pack site.yaml names, as {name, module}; the neutral pack when
    site.yaml names none. Call check_brand first."""
    b = site.get("brand")
    return dict(DEFAULT_BRAND) if b is None else {"name": b["name"], "module": b["module"]}


def check_brand(site: dict) -> list[str]:
    """Problems with the brand setting on its own."""
    b = site.get("brand")
    if b is None:
        return []
    example = (
        "such as:\n      brand:\n        name: neutral\n        module: " + KIT_MODULE
    )
    if not isinstance(b, dict):
        return [
            "site.yaml: 'brand' must name the pack and the Go module that holds it, " + example
            + "\n    An organisation's own pack comes from its own module, such as github.com/your-org/site-brand."
        ]
    p = []
    for key in sorted(set(b) - {"name", "module"}):
        p.append(f"site.yaml: brand has an unknown setting '{key}'. It takes only name and module.")
    name, module = b.get("name"), b.get("module")
    if not isinstance(name, str) or not PACK_NAME_RE.match(name) or name in ("fonts", "status"):
        p.append("site.yaml: brand.name must be the pack's name: lower-case letters, digits and hyphens, starting with a letter")
    if not isinstance(module, str) or not MODULE_RE.match(module) or "@" in module:
        p.append(
            "site.yaml: brand.module must be the Go module that holds the pack, without a version, "
            f"such as {KIT_MODULE} or github.com/your-org/site-brand"
        )
    return p


def vendored_modules(vendor: Path) -> dict[str, str]:
    """The modules in _vendor/modules.txt, with their versions."""
    f = vendor / "modules.txt"
    out = {}
    if f.is_file():
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^# (\S+) (\S+)", line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


def vendored_packs(vendor: Path, module: str) -> list[str]:
    d = vendor / module / "brands"
    if not d.is_dir():
        return []
    return sorted(
        x.name for x in d.iterdir() if (x / "brand.yaml").is_file() and x.name not in ("fonts", "status")
    )


def check_brand_repo(site: dict, root: Path) -> list[str]:
    """Problems with the brand pack's copy in _vendor/."""
    vendor = root / "_vendor"
    go_mod = root / "go.mod"
    hugo_toml = root / "hugo.toml"
    ref = brand_ref(site)
    name, module = ref["name"], ref["module"]
    owner = "/".join(module.split("/")[:2])
    fetch = f"Run make brands, which needs Go and the network. {PRIVATE_HINT.format(owner=owner)}"
    p = []
    gomod = go_mod.read_text(encoding="utf-8") if go_mod.is_file() else ""
    have = vendored_modules(vendor)
    for mod in dict.fromkeys([KIT_MODULE, module]):
        m = re.search(rf"(?m)^\s*(?:require\s+)?{re.escape(mod)}\s+(v\S+)", gomod)
        if not m:
            p.append(f"go.mod does not require {mod}. {fetch}")
        elif mod not in have:
            p.append(f"_vendor/ holds no copy of {mod}. {fetch}")
        elif have[mod] != m.group(1):
            p.append(f"go.mod requires {mod} {m.group(1)}, but _vendor/ holds {have[mod]}. {fetch}")
    if p:
        return p
    packs = vendored_packs(vendor, module)
    if name not in packs:
        if module == KIT_MODULE:
            p.append(
                f"site.yaml: brand.name is '{name}', but {KIT_MODULE} holds only {', '.join(packs)}. "
                "An organisation's own pack comes from its own module: set brand.module to that module, "
                "such as github.com/your-org/site-brand, then run make brands."
            )
        else:
            p.append(
                f"site.yaml: brand.name is '{name}', but {module} {have[module]} holds "
                f"{', '.join(packs) or 'no pack'}. Check the name, or run make brands to copy a newer release."
            )
        return p
    for f in PACK_FILES:
        if not (vendor / module / "brands" / name / f).is_file():
            p.append(f"_vendor/{module}/brands/{name}/{f} is missing. The pack does not meet the brand pack contract; {fetch}")
    p.extend(check_pack_fonts(vendor, module, name))
    if module != KIT_MODULE:
        if name in vendored_packs(vendor, KIT_MODULE):
            p.append(
                f"{module} holds a pack named '{name}', which is also a pack in {KIT_MODULE}, so one would "
                "replace the other. Rename the pack in its own repository."
            )
        for d in ("brands/fonts", "status"):
            if (vendor / module / d).exists():
                p.append(
                    f"{module} holds {d}/, which would replace the kit's copy. The pack does not meet the "
                    "brand pack contract; remove the folder in the pack's repository."
                )
    hugo = hugo_toml.read_text(encoding="utf-8") if hugo_toml.exists() else ""
    if module == KIT_MODULE and not re.search(rf'(?m)^\s*path\s*=\s*"{re.escape(KIT_MODULE)}"', hugo):
        p.append(f"hugo.toml no longer imports {KIT_MODULE}. Restore its [[module.imports]] entry under [module].")
    return p


def check_pack_fonts(vendor: Path, module: str, name: str) -> list[str]:
    """A pack may ship its own fonts, which the site publishes from its own
    address. Its brand.css may name only WOFF2 files in the pack's own
    fonts/ folder, and only from @font-face rules, so that no font loads
    from another site. The pack's own contract test checks the rest."""
    pack = vendor / module / "brands" / name
    css_file = pack / "brand.css"
    if not css_file.is_file():
        return []
    fix = "The pack does not meet the brand pack contract; fix it in the pack's own repository and release it."
    css = re.sub(r"/\*.*?\*/", "", css_file.read_text(encoding="utf-8"), flags=re.S)
    css = css.replace('@import url("../fonts/fonts.css");', "")
    face_re = re.compile(r"@font-face\s*\{([^}]*)\}")
    p = []
    if "url(" in face_re.sub("", css):
        p.append(f"{module}: brands/{name}/brand.css holds url(…) outside an @font-face rule. {fix}")
    for face in face_re.findall(css):
        for url in re.findall(r"url\(\s*[\"']?([^\"')]*)[\"']?\s*\)", face):
            if not re.fullmatch(r"fonts/[A-Za-z0-9][A-Za-z0-9._-]*\.woff2", url) or not (pack / url).is_file():
                p.append(
                    f"{module}: brands/{name}/brand.css names the font {url}, which is not a .woff2 file "
                    f"in the pack's own fonts/ folder. {fix}"
                )
    return p


def pack_module_block(site: dict) -> str:
    module = brand_ref(site)["module"]
    lines = [PACK_BEGIN]
    if module == KIT_MODULE:
        lines.append(f"  # The pack comes from {KIT_MODULE}, imported above.")
    else:
        lines += ["  [[module.imports]]", f'    path = "{module}"']
    lines.append(PACK_END)
    return "\n".join(lines) + "\n"
