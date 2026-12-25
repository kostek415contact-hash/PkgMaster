"""One file that carries the chosen programs and KDE settings to another computer."""
import io, json, tarfile
from pathlib import Path
from . import kde, profiles

LIMIT = 1_000_000

def export(path, profile, config=None):
    config = Path(config or Path.home() / ".config")
    with tarfile.open(path, "w:gz") as tar:
        data = json.dumps(profile, indent=2).encode()
        info = tarfile.TarInfo("profile.json")
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
        for name in kde.FILES:
            if (config / name).is_file():
                tar.add(config / name, arcname=name)

def read(path):
    """The profile inside the file, cleaned. Raises ValueError when it is not such a file."""
    try:
        with tarfile.open(path, "r:gz") as tar:
            member = tar.getmember("profile.json")
            if not member.isfile() or member.size > LIMIT:
                raise ValueError("profile.json")
            return profiles.clean(json.load(tar.extractfile(member)))
    except (KeyError, tarfile.TarError) as error:
        raise ValueError(str(error)) from error
