from app.utils.security import (
    assert_inside_root,
    generate_stored_filename,
    is_safe_relative_path,
    sanitize_filename,
)


def test_sanitize_filename_removes_paths():
    assert sanitize_filename("../../etc/passwd") != "../"
    assert "\\" not in sanitize_filename("..\\..\\evil.pdf")
    assert ".." not in sanitize_filename("..\\..\\evil.pdf")


def test_sanitize_filename_keeps_safe_names():
    assert sanitize_filename("alice_resume.pdf") == "alice_resume.pdf"
    assert sanitize_filename("resume (1).pdf") == "resume_1_.pdf"


def test_generate_stored_filename_preserves_extension():
    name = generate_stored_filename("Alice Resume.PDF")
    assert name.endswith(".pdf")
    assert len(name) == 32 + 4
    assert name.isidentifier() is False


def test_is_safe_relative_path():
    assert is_safe_relative_path("a/b/c.pdf")
    assert not is_safe_relative_path("../secret.pdf")
    assert not is_safe_relative_path("C:/Windows/x.pdf")
    assert not is_safe_relative_path("/etc/passwd")


def test_assert_inside_root(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    inside = root / "file.pdf"
    assert_inside_root(root, inside)
    try:
        assert_inside_root(root, tmp_path / "outside.pdf")
        assert False, "expected ValueError"
    except ValueError:
        pass
