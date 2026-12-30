#!/usr/bin/env python3
"""Call the page-beautify skill's own image API using config.json."""

from __future__ import annotations

import argparse
import base64
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = SKILL_DIR / "config.json"
EXAMPLE_PATH = SKILL_DIR / "config.example.json"

PLACEHOLDER_URLS = {
    "",
    "https://api.example.com/v1",
    "https://api.example.com",
}
PLACEHOLDER_MODELS = {"", "your-image-model"}

CORE_PROMPT = "现代化的页面"
ANTI_AI_PROMPT = "不要有ai味 不要一条线一个点那些ai风格"
TRANSPARENT_PROMPT = "背景完全透明，不要棋盘格，不要实心底，不要额外场景。"

FORMAT_EXT = {"png": ".png", "jpeg": ".jpg", "webp": ".webp"}
EXT_FORMAT = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}
TRANSPARENT_FORMATS = {"png", "webp"}


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8")


def fail(message: str, code: int = 1) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(code)


def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        fail(
            "缺少 config.json。请复制 "
            f"{EXAMPLE_PATH} 为 {CONFIG_PATH}，并填写 base_url、model、api_key。"
        )
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"config.json 不是合法 JSON：{exc}")
    if not isinstance(data, dict):
        fail("config.json 必须是 JSON 对象。")
    return data


def mask_secret(value: str) -> str:
    if not value:
        return "(empty)"
    if len(value) <= 8:
        return "*" * len(value)
    return value[:3] + "*" * (len(value) - 6) + value[-3:]


def config_ready(config: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    base_url = str(config.get("base_url") or "").strip()
    model = str(config.get("model") or "").strip()
    api_key = str(config.get("api_key") or "").strip()
    if base_url in PLACEHOLDER_URLS:
        problems.append("base_url 仍是占位地址")
    if model in PLACEHOLDER_MODELS:
        problems.append("model 仍是占位名称")
    if not api_key:
        problems.append("api_key 为空")
    return problems


def resolve_endpoint(base_url: str) -> str:
    base = base_url.strip().rstrip("/")
    if base.endswith("/images/generations"):
        return base
    if base.endswith("/v1"):
        return base + "/images/generations"
    return base + "/v1/images/generations"


def wrap_prompt(user_prompt: str, transparent: bool = False) -> str:
    text = user_prompt.strip()
    prefix = f"{CORE_PROMPT}。{ANTI_AI_PROMPT}"
    if not (text.startswith(CORE_PROMPT) and ANTI_AI_PROMPT in text):
        text = f"{prefix}。{text}"
    if transparent and TRANSPARENT_PROMPT not in text:
        text = f"{text}。{TRANSPARENT_PROMPT}"
    return text


def is_auto_size(size: str | None) -> bool:
    value = str(size or "").strip().lower()
    return value in {"", "auto", "automatic", "自动"}


def pick_size(config: dict[str, Any], kind: str, override: str | None) -> str:
    if override:
        return override.strip()
    if kind == "mockup":
        return str(config.get("mockup_size") or config.get("default_size") or "auto")
    if kind == "background":
        return str(config.get("background_size") or config.get("default_size") or "auto")
    return str(config.get("default_size") or "auto")


def normalize_format(value: str | None) -> str | None:
    if not value:
        return None
    fmt = value.strip().lower()
    if fmt == "jpg":
        fmt = "jpeg"
    if fmt not in FORMAT_EXT:
        fail("output_format 只支持 png、jpeg、webp。")
    return fmt


def pick_format(
    config: dict[str, Any],
    kind: str,
    override: str | None,
    out_path: Path,
    transparent: bool,
) -> str:
    fmt = normalize_format(override)
    if fmt is None and out_path.suffix.lower() in EXT_FORMAT:
        fmt = EXT_FORMAT[out_path.suffix.lower()]
    if fmt is None:
        if kind == "mockup":
            fmt = normalize_format(str(config.get("mockup_format") or "png")) or "png"
        elif kind == "background":
            fmt = (
                normalize_format(str(config.get("background_format") or "jpeg"))
                or "jpeg"
            )
        else:
            fmt = normalize_format(str(config.get("default_format") or "png")) or "png"
    if transparent and fmt not in TRANSPARENT_FORMATS:
        fmt = "png"
    return fmt


def pick_background(
    config: dict[str, Any],
    kind: str,
    override: str | None,
    transparent_flag: bool,
) -> str:
    if transparent_flag:
        return "transparent"
    if override:
        value = override.strip().lower()
        if value not in {"auto", "opaque", "transparent"}:
            fail("background 只支持 auto、opaque、transparent。")
        return value
    if kind in {"mockup", "background"}:
        return "opaque"
    return str(config.get("default_background") or "auto")


def auth_headers(config: dict[str, Any]) -> dict[str, str]:
    api_key = str(config.get("api_key") or "").strip()
    header = str(config.get("auth_header") or "Authorization").strip() or "Authorization"
    scheme = str(config.get("auth_scheme") if config.get("auth_scheme") is not None else "Bearer")
    value = f"{scheme} {api_key}".strip() if scheme else api_key
    headers = {
        "Content-Type": "application/json",
        header: value,
    }
    extra = config.get("extra_headers") or {}
    if isinstance(extra, dict):
        for key, item in extra.items():
            headers[str(key)] = str(item)
    return headers


def decode_b64(data: str) -> bytes:
    raw = data.strip()
    if "," in raw and raw.lower().startswith("data:"):
        raw = raw.split(",", 1)[1]
    return base64.b64decode(raw)


def download_url(url: str, timeout: int) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "page-beautify-skill"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def extract_image_bytes(payload: Any, timeout: int) -> bytes:
    if isinstance(payload, str):
        if payload.startswith("http://") or payload.startswith("https://"):
            return download_url(payload, timeout)
        return decode_b64(payload)

    if isinstance(payload, list) and payload:
        return extract_image_bytes(payload[0], timeout)

    if not isinstance(payload, dict):
        fail("生图接口返回了无法识别的结构。")

    for key in ("b64_json", "b64", "base64", "image_base64"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return decode_b64(value)

    for key in ("url", "image_url", "image"):
        value = payload.get(key)
        if isinstance(value, str) and value.startswith(("http://", "https://")):
            return download_url(value, timeout)
        if isinstance(value, str) and len(value) > 100:
            return decode_b64(value)

    data = payload.get("data")
    if data is not None:
        return extract_image_bytes(data, timeout)

    images = payload.get("images")
    if images is not None:
        return extract_image_bytes(images, timeout)

    output = payload.get("output")
    if output is not None:
        return extract_image_bytes(output, timeout)

    fail("生图接口已返回，但没有找到图片数据（url / b64_json）。")
    raise AssertionError("unreachable")


class ImageApiError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, detail: str = ""):
        super().__init__(message)
        self.status = status
        self.detail = detail


def post_json(url: str, headers: dict[str, str], body: dict[str, Any], timeout: int) -> Any:
    encoded = json.dumps(body, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=encoded, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise ImageApiError(
            f"生图接口 HTTP {exc.code}：{detail[:800]}",
            status=exc.code,
            detail=detail,
        ) from exc
    except urllib.error.URLError as exc:
        raise ImageApiError(f"无法连接生图接口：{exc.reason}") from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ImageApiError("生图接口返回的不是 JSON。") from exc


def detect_extension(image_bytes: bytes, requested: Path) -> str:
    suffix = requested.suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
        return suffix
    if image_bytes.startswith(b"\x89PNG"):
        return ".png"
    if image_bytes.startswith(b"\xff\xd8"):
        return ".jpg"
    if image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP":
        return ".webp"
    if image_bytes.startswith(b"GIF8"):
        return ".gif"
    return ".png"


def png_has_alpha(image_bytes: bytes) -> bool:
    if not image_bytes.startswith(b"\x89PNG") or len(image_bytes) < 26:
        return False
    color_type = image_bytes[25]
    if color_type in {4, 6}:
        return True
    return b"tRNS" in image_bytes


def webp_has_alpha(image_bytes: bytes) -> bool:
    if not (image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP"):
        return False
    return b"ALPH" in image_bytes or b"VP8X" in image_bytes


def image_has_alpha(image_bytes: bytes) -> bool:
    return png_has_alpha(image_bytes) or webp_has_alpha(image_bytes)


def build_body(
    config: dict[str, Any],
    prompt: str,
    size: str,
    output_format: str,
    background: str,
    quality: str | None,
    compression: int | None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": str(config.get("model")).strip(),
        "prompt": prompt,
        "n": 1,
        "response_format": "b64_json",
        "output_format": output_format,
        "background": background,
    }
    extra_body = config.get("extra_body") or {}
    if isinstance(extra_body, dict):
        body.update(extra_body)
    if is_auto_size(size):
        body.pop("size", None)
    else:
        body["size"] = size
    body["output_format"] = output_format
    body["background"] = background
    if quality:
        body["quality"] = quality
    if compression is not None:
        if output_format == "png":
            fail("png 不能传 output_compression，请改用 jpeg 或 webp。")
        if compression < 0 or compression > 100:
            fail("output_compression 必须在 0 到 100 之间。")
        body["output_compression"] = compression
    elif output_format == "png":
        body.pop("output_compression", None)
    return body


def request_image(
    endpoint: str,
    headers: dict[str, str],
    body: dict[str, Any],
    timeout: int,
) -> Any:
    try:
        return post_json(endpoint, headers, body, timeout)
    except ImageApiError as first_error:
        detail = (first_error.detail or str(first_error)).lower()
        can_retry = first_error.status in {400, 422} and "response_format" in detail
        if not can_retry:
            fail(str(first_error))
        retry_body = dict(body)
        retry_body.pop("response_format", None)
        try:
            return post_json(endpoint, headers, retry_body, timeout)
        except ImageApiError as retry_error:
            fail(str(retry_error))
    raise AssertionError("unreachable")


def cmd_check() -> None:
    config = load_config()
    problems = config_ready(config)
    endpoint = resolve_endpoint(str(config.get("base_url") or ""))
    print(f"config: {CONFIG_PATH}")
    print(f"base_url: {config.get('base_url')}")
    print(f"endpoint: {endpoint}")
    print(f"model: {config.get('model')}")
    print(f"api_key: {mask_secret(str(config.get('api_key') or ''))}")
    if problems:
        fail("配置未完成：" + "；".join(problems))
    print("OK")


def cmd_generate(args: argparse.Namespace) -> None:
    config = load_config()
    problems = config_ready(config)
    if problems:
        fail(
            "请先在 "
            f"{CONFIG_PATH} 填写 base_url、model、api_key。"
            + " 当前问题："
            + "；".join(problems)
        )

    prompt = args.prompt
    if args.prompt_file:
        prompt = Path(args.prompt_file).read_text(encoding="utf-8")
    if not prompt or not str(prompt).strip():
        fail("请通过 --prompt 或 --prompt-file 提供提示词。")

    out_path = Path(args.out)
    transparent = bool(args.transparent) or (
        str(args.background or "").strip().lower() == "transparent"
    )
    output_format = pick_format(
        config, args.kind, args.format, out_path, transparent
    )
    background = pick_background(
        config, args.kind, args.background, bool(args.transparent)
    )
    if background == "transparent" and output_format not in TRANSPARENT_FORMATS:
        output_format = "png"

    timeout = int(config.get("timeout_sec") or 180)
    size = pick_size(config, args.kind, args.size)
    endpoint = resolve_endpoint(str(config.get("base_url")))
    body = build_body(
        config=config,
        prompt=wrap_prompt(str(prompt), transparent=background == "transparent"),
        size=size,
        output_format=output_format,
        background=background,
        quality=args.quality,
        compression=args.compression,
    )

    payload = request_image(endpoint, auth_headers(config), body, timeout)
    image_bytes = extract_image_bytes(payload, timeout)

    if not out_path.suffix:
        out_path = out_path.with_suffix(
            FORMAT_EXT.get(output_format) or detect_extension(image_bytes, out_path)
        )
    elif transparent and out_path.suffix.lower() in {".jpg", ".jpeg"}:
        out_path = out_path.with_suffix(".png")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(image_bytes)

    if background == "transparent" and not image_has_alpha(image_bytes):
        print(
            "警告：已请求透明背景，但返回文件未检测到 alpha 通道。",
            file=sys.stderr,
        )
    print(str(out_path.resolve()))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="page-beautify image generation")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="检查 Skill 自带的生图配置")

    generate = sub.add_parser("generate", help="按 config.json 调用生图模型")
    generate.add_argument("--prompt", help="生图提示词")
    generate.add_argument("--prompt-file", help="从文件读取提示词")
    generate.add_argument("--out", required=True, help="输出图片路径")
    generate.add_argument(
        "--kind",
        choices=("mockup", "background", "asset"),
        default="asset",
        help="用途，决定默认尺寸、格式和背景",
    )
    generate.add_argument("--size", help="覆盖尺寸。默认自动，不传固定宽高；需要时再写 1024x1536")
    generate.add_argument(
        "--format",
        choices=("png", "jpeg", "jpg", "webp"),
        help="输出格式。透明图用 png 或 webp",
    )
    generate.add_argument(
        "--background",
        choices=("auto", "opaque", "transparent"),
        help="背景：整页和背景图默认 opaque；需要抠图时用 transparent",
    )
    generate.add_argument(
        "--transparent",
        action="store_true",
        help="等价于 --background transparent，并强制 png/webp",
    )
    generate.add_argument(
        "--quality",
        choices=("auto", "low", "medium", "high", "xhigh", "max"),
        help="画质。默认不传，由当前接口自行决定",
    )
    generate.add_argument(
        "--compression",
        type=int,
        help="仅 jpeg/webp 可用，0-100",
    )
    return parser


def main() -> None:
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "check":
        cmd_check()
        return
    if args.command == "generate":
        cmd_generate(args)
        return
    fail("未知命令")


if __name__ == "__main__":
    main()
