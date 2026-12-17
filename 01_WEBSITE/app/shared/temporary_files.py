import re
import secrets
import shutil

from pathlib import Path


class TemporaryFileError(ValueError):
    pass


class TemporaryFileManager:

    SESSION_PATTERN = re.compile(
        r"[A-Za-z0-9_-]{1,128}"
    )

    FILENAME_PATTERN = re.compile(
        r"[a-f0-9]{32}(?:\.[a-z0-9]{1,10})?"
    )

    SUFFIX_PATTERN = re.compile(
        r"\.[a-z0-9]{1,10}"
    )

    def __init__(self, instance_path):

        self.instance_root = Path(
            instance_path
        ).resolve()

        self.root = (
            self.instance_root / "session_uploads"
        )

        self.ensure_storage_root()

    @staticmethod
    def reject_link(path):

        if path.is_symlink() or path.is_junction():
            raise TemporaryFileError(
                "Linked storage paths are not allowed"
            )

    def ensure_storage_root(self):

        self.reject_link(self.root)

        self.root.mkdir(
            parents=True,
            exist_ok=True
        )

        self.reject_link(self.root)

        if (
            not self.root.is_dir()
            or self.root.resolve() != self.root
        ):
            raise TemporaryFileError(
                "Invalid temporary storage directory"
            )

    def validate_session_id(self, session_id):

        if (
            not isinstance(session_id, str)
            or self.SESSION_PATTERN.fullmatch(
                session_id
            ) is None
        ):
            raise TemporaryFileError(
                "Invalid session identifier"
            )

        return session_id

    def session_directory(
        self,
        session_id,
        create=False
    ):

        self.validate_session_id(session_id)
        self.ensure_storage_root()

        directory = self.root / f"session-{session_id}"

        self.reject_link(directory)

        if directory.resolve().parent != self.root:
            raise TemporaryFileError(
                "Unsafe session directory"
            )

        if directory.exists() and not directory.is_dir():
            raise TemporaryFileError(
                "Invalid session storage target"
            )

        if create:
            directory.mkdir(
                parents=False,
                exist_ok=True
            )

            self.reject_link(directory)

        return directory

    def resolve_file(self, session_id, filename):

        if (
            not isinstance(filename, str)
            or self.FILENAME_PATTERN.fullmatch(
                filename
            ) is None
        ):
            raise TemporaryFileError(
                "Invalid temporary filename"
            )

        directory = self.session_directory(
            session_id,
            create=False
        )

        target = directory / filename

        self.reject_link(target)

        if target.resolve().parent != directory:
            raise TemporaryFileError(
                "Unsafe temporary file path"
            )

        if target.exists() and not target.is_file():
            raise TemporaryFileError(
                "Invalid temporary file target"
            )

        return target

    def new_file_path(self, session_id, suffix=""):

        if not isinstance(suffix, str):
            raise TemporaryFileError(
                "Invalid file suffix"
            )

        suffix = suffix.lower()

        if (
            suffix
            and self.SUFFIX_PATTERN.fullmatch(
                suffix
            ) is None
        ):
            raise TemporaryFileError(
                "Invalid file suffix"
            )

        self.session_directory(
            session_id,
            create=True
        )

        while True:

            filename = (
                secrets.token_hex(16) + suffix
            )

            target = self.resolve_file(
                session_id,
                filename
            )

            if not target.exists():
                return target

    def cleanup_session(self, session_id):

        directory = self.session_directory(
            session_id,
            create=False
        )

        if not directory.exists():
            return False

        self.reject_link(directory)

        if directory.resolve().parent != self.root:
            raise TemporaryFileError(
                "Unsafe cleanup target"
            )

        shutil.rmtree(directory)

        return True