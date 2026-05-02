"""
Image generation client.

Calls BananaRouter's gpt-image-2 (or any OpenAI-compatible /v1/images/generations
endpoint). The endpoint is synchronous from the client's perspective: a single
POST returns base64-encoded PNG data in `data[0].b64_json`. There is no async
URL polling required for this API surface.

Latency on gpt-image-2 is real, though — 40–120s for 2K, up to 200s for 4K.
We use a long read timeout and retry on transient errors.
"""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)


class ImageGenError(RuntimeError):
    """Raised when image generation fails for any reason."""


@dataclass
class ImageResult:
    path: Path
    bytes_size: int
    cached: bool = False


class ImageClient:
    """OpenAI-compatible image generation client.

    Defaults are tuned for BananaRouter + gpt-image-2 but work with any
    /v1/images/generations endpoint that returns `data[0].b64_json`.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.bananarouter.com/v1",
        model: str = "gpt-image-2",
        timeout: int = 180,
        cache_dir: Optional[Path] = None,
    ):
        if not api_key:
            raise ImageGenError("API key is required for image generation.")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.cache_dir = cache_dir
        if cache_dir:
            cache_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "auto",
        output_path: Optional[Path] = None,
        max_retries: int = 2,
    ) -> ImageResult:
        """Generate one image. Caches by prompt+size+model hash."""

        # Cache lookup
        if self.cache_dir:
            cache_key = self._cache_key(prompt, size, quality)
            cached_path = self.cache_dir / f"{cache_key}.png"
            if cached_path.exists():
                logger.info("Image cache hit: %s", cache_key)
                if output_path and output_path != cached_path:
                    output_path.write_bytes(cached_path.read_bytes())
                    return ImageResult(output_path, cached_path.stat().st_size, cached=True)
                return ImageResult(cached_path, cached_path.stat().st_size, cached=True)

        payload = {
            "model": self.model,
            "prompt": prompt,
            "n": 1,
            "size": size,
            "quality": quality,
        }
        url = f"{self.base_url}/images/generations"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        last_error: Optional[Exception] = None
        for attempt in range(max_retries + 1):
            try:
                logger.info(
                    "Image gen request (attempt %d/%d): model=%s size=%s",
                    attempt + 1, max_retries + 1, self.model, size,
                )
                t0 = time.time()
                resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
                elapsed = time.time() - t0
                logger.info("Image gen response in %.1fs (status=%d)", elapsed, resp.status_code)

                if resp.status_code == 429:
                    # Rate limited — back off and retry
                    sleep_s = min(60, 5 * (attempt + 1))
                    logger.warning("Rate limited; sleeping %ds before retry", sleep_s)
                    time.sleep(sleep_s)
                    continue
                resp.raise_for_status()

                data = resp.json()
                if "data" not in data or not data["data"]:
                    raise ImageGenError(f"Empty response: {data}")
                b64 = data["data"][0].get("b64_json")
                if not b64:
                    raise ImageGenError(
                        f"Response missing b64_json (got keys: {list(data['data'][0].keys())})"
                    )

                image_bytes = base64.b64decode(b64)

                # Determine output path
                if output_path:
                    final_path = output_path
                elif self.cache_dir:
                    final_path = self.cache_dir / f"{self._cache_key(prompt, size, quality)}.png"
                else:
                    raise ImageGenError("Either output_path or cache_dir must be set.")

                final_path.parent.mkdir(parents=True, exist_ok=True)
                final_path.write_bytes(image_bytes)

                # Mirror to cache if cache_dir set and final_path is elsewhere
                if self.cache_dir and final_path.parent != self.cache_dir:
                    cache_path = self.cache_dir / f"{self._cache_key(prompt, size, quality)}.png"
                    cache_path.write_bytes(image_bytes)

                return ImageResult(final_path, len(image_bytes), cached=False)

            except requests.exceptions.Timeout as e:
                last_error = e
                logger.warning("Timeout on attempt %d: %s", attempt + 1, e)
                continue
            except requests.exceptions.RequestException as e:
                last_error = e
                logger.warning("Request error on attempt %d: %s", attempt + 1, e)
                if attempt < max_retries:
                    time.sleep(2 ** attempt)
                continue
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                last_error = e
                logger.error("Response parse error: %s. Body: %s", e, getattr(resp, "text", "")[:500])
                break

        raise ImageGenError(
            f"Image generation failed after {max_retries + 1} attempts. Last error: {last_error}"
        )

    @staticmethod
    def _cache_key(prompt: str, size: str, quality: str) -> str:
        h = hashlib.sha256()
        h.update(prompt.encode("utf-8"))
        h.update(size.encode("utf-8"))
        h.update(quality.encode("utf-8"))
        return h.hexdigest()[:16]
