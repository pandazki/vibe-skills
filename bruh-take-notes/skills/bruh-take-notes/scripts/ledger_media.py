"""Check local evidence paths and recognize common screenshot / video containers."""

from pathlib import Path, PurePosixPath
from struct import unpack


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm"}


def evidence_path(root, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("填写相对于台账目录的本地文件路径")
    path = PurePosixPath(value)
    if (path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value
            or any(ord(char) < 32 for char in value)):
        raise ValueError("文件路径必须位于台账目录内，并使用 /")
    candidate = root / path
    if not candidate.resolve().is_relative_to(root.resolve()):
        raise ValueError("文件路径指向台账目录外")
    if not candidate.is_file():
        raise ValueError(f"文件不存在（{value}）")
    return candidate


def media_kind(path):
    extension = path.suffix.lower()
    if extension not in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS:
        raise ValueError("使用 PNG、JPEG、WebP、GIF、MP4、MOV 或 WebM 文件")
    try:
        with path.open("rb") as stream:
            size = path.stat().st_size
            if extension in IMAGE_EXTENSIONS:
                valid = image_header(stream, size, extension)
                kind = "image"
            elif extension == ".webm":
                valid = webm_video(stream, size)
                kind = "video"
            else:
                valid = mp4_video(stream, size)
                kind = "video"
    except (OSError, OverflowError) as error:
        raise ValueError("无法读取媒体文件") from error
    if not valid:
        raise ValueError("文件内容与扩展名不符、已损坏或缺少画面数据")
    return kind


def image_header(stream, size, extension):
    header = stream.read(32)
    if extension == ".png":
        if size < 57 or header[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR":
            return False
        stream.seek(-12, 2)
        return all(unpack(">II", header[16:24])) and stream.read() == b"\0\0\0\0IEND\xaeB\x60\x82"
    if extension in {".jpg", ".jpeg"}:
        if size < 32 or header[:3] != b"\xff\xd8\xff":
            return False
        stream.seek(-2, 2)
        return stream.read() == b"\xff\xd9"
    if extension == ".gif":
        if size < 15 or header[:6] not in {b"GIF87a", b"GIF89a"}:
            return False
        stream.seek(-1, 2)
        return all(unpack("<HH", header[6:10])) and stream.read() == b";"
    return (size >= 20 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"
            and 8 + int.from_bytes(header[4:8], "little") == size
            and header[12:16] in {b"VP8 ", b"VP8L", b"VP8X"})


def jpeg_size(stream):
    stream.seek(2)
    while stream.read(1) == b"\xff":
        marker = stream.read(1)
        while marker == b"\xff":
            marker = stream.read(1)
        if not marker or marker in (b"\xd9", b"\xda"):
            break
        length = int.from_bytes(stream.read(2), "big")
        if length < 2:
            break
        if marker[0] in range(0xC0, 0xD0) and marker[0] not in (0xC4, 0xC8, 0xCC) and length >= 7:
            dimensions = stream.read(5)
            if len(dimensions) == 5:
                height, width = unpack(">HH", dimensions[1:])
                return width, height
            break
        stream.seek(length - 2, 1)


def image_size(path):
    with path.open("rb") as stream:
        header = stream.read(30)
        extension = path.suffix.lower()
        if extension == ".png":
            return unpack(">II", header[16:24])
        if extension == ".gif":
            return unpack("<HH", header[6:10])
        if extension in (".jpg", ".jpeg"):
            size = jpeg_size(stream)
            if size is not None:
                return size
        if extension == ".webp":
            codec = header[12:16]
            if codec == b"VP8X" and len(header) == 30:
                return 1 + int.from_bytes(header[24:27], "little"), 1 + int.from_bytes(header[27:30], "little")
            if codec == b"VP8L" and len(header) >= 25 and header[20] == 0x2F:
                bounds = int.from_bytes(header[21:25], "little")
                return 1 + (bounds & 0x3FFF), 1 + ((bounds >> 14) & 0x3FFF)
            if codec == b"VP8 " and len(header) == 30 and header[23:26] == b"\x9d\x01\x2a":
                width, height = unpack("<HH", header[26:30])
                return width & 0x3FFF, height & 0x3FFF
    raise ValueError("无法读取截图尺寸")


def mp4_boxes(stream, start, end):
    while start + 8 <= end:
        stream.seek(start)
        length, name = unpack(">I4s", stream.read(8))
        header = 8
        if length == 1:
            length = int.from_bytes(stream.read(8), "big")
            header = 16
        elif length == 0:
            length = end - start
        if length < header or start + length > end:
            return
        yield name, start + header, start + length
        start += length


def mp4_video(stream, size):
    has_video, has_data = False, False
    for box, start, end in mp4_boxes(stream, 0, size):
        if box == b"mdat":
            has_data |= end > start
        if box != b"moov":
            continue
        for track, start, end in mp4_boxes(stream, start, end):
            if track != b"trak":
                continue
            for media, start, end in mp4_boxes(stream, start, end):
                if media != b"mdia":
                    continue
                for entry, start, end in mp4_boxes(stream, start, end):
                    if entry == b"hdlr" and end >= start + 12:
                        stream.seek(start + 8)
                        has_video |= stream.read(4) == b"vide"
    return has_video and has_data


def ebml_number(stream, maximum_bytes, remove_marker):
    first = stream.read(1)
    if not first or not first[0]:
        return None, False
    length = 9 - first[0].bit_length()
    if length > maximum_bytes:
        return None, False
    tail = stream.read(length - 1)
    if len(tail) != length - 1:
        return None, False
    value = int.from_bytes(first + tail, "big")
    if not remove_marker:
        return value, False
    value -= 1 << (7 * length)
    return value, value == (1 << (7 * length)) - 1


def ebml_elements(stream, start, end):
    while start < end:
        stream.seek(start)
        name, _ = ebml_number(stream, 4, False)
        size, unknown = ebml_number(stream, 8, True)
        data_start = stream.tell()
        if name is None or size is None:
            return
        data_end = end if unknown else data_start + size
        if data_end > end:
            return
        yield name, data_start, data_end
        start = data_end


def webm_video(stream, size):
    header = next(ebml_elements(stream, 0, size), None)
    if header is None or header[0] != 0x1A45DFA3:
        return False
    has_video, has_data = False, False
    for segment, start, end in ebml_elements(stream, header[2], size):
        if segment != 0x18538067:
            continue
        for element, start, end in ebml_elements(stream, start, end):
            if element == 0x1654AE6B:
                for track, start, end in ebml_elements(stream, start, end):
                    if track != 0xAE:
                        continue
                    for prop, start, end in ebml_elements(stream, start, end):
                        if prop == 0x83 and end == start + 1:
                            stream.seek(start)
                            has_video |= stream.read(1) == b"\x01"
            if element == 0x1F43B675:
                has_data |= any(
                    block in {0xA3, 0xA0} and end > start + 4
                    for block, start, end in ebml_elements(stream, start, end)
                )
    return has_video and has_data
