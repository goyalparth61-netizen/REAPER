import io
import tarfile
import zipfile
import pytest
from app.utils.archive_validator import validate_and_extract_archive, ArchiveValidationError

@pytest.mark.parametrize('name', ['../escape.py', 'C:/escape.py', 'a\\escape.py'])
def test_unsafe_zip_path(tmp_path, name):
    archive = tmp_path / 'test.zip'
    with zipfile.ZipFile(archive, 'w') as z:
        z.writestr(name, 'test')
    with pytest.raises(ArchiveValidationError):
        validate_and_extract_archive(str(archive), str(tmp_path / 'out'))

def test_tar_links_rejected(tmp_path):
    archive = tmp_path / 'test.tar.gz'
    with tarfile.open(archive, 'w:gz') as t:
        member = tarfile.TarInfo('link'); member.type = tarfile.SYMTYPE; member.linkname = 'inside.py'; t.addfile(member)
    with pytest.raises(ArchiveValidationError):
        validate_and_extract_archive(str(archive), str(tmp_path / 'out'))

def test_valid_zip(tmp_path):
    archive = tmp_path / 'test.zip'
    with zipfile.ZipFile(archive, 'w') as z:
        z.writestr('src/main.py', 'print(1)')
    assert validate_and_extract_archive(str(archive), str(tmp_path / 'out')) == (True, ['src/main.py'])
