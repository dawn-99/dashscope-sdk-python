# -*- coding: utf-8 -*-
# Copyright (c) Alibaba, Inc. and its affiliates.
"""Open a native Harness Web UI and close it on exit.

Requires DASHSCOPE_AGENTSTUDIO_URL and DASHSCOPE_API_KEY. Select deepseek-harness,
openclaw, arcreel, toonflow or comfyui with DASHSCOPE_SANDBOX_IMAGE.
DASHSCOPE_SANDBOX_ID reuses an instance; DASHSCOPE_SANDBOX_TEMPLATE_ID creates an
instance from an existing template. For a new instance, model settings use
DASHSCOPE_MODEL_API_KEY and optional DASHSCOPE_MODEL. Harness Agent images also
need DASHSCOPE_MODEL_BASE_URL; media images use the platform gateway instead and
need DASHSCOPE_SANDBOX_CPU and DASHSCOPE_SANDBOX_MEMORY_MB when no template is
given. Closing releases newly created resources and preserves borrowed resources.
"""

import os
import webbrowser

import dashscope
from dashscope.agentstudio.sandbox import OfficialImage, WebUiOptions


def _positive_int(name: str) -> int:
    value = os.environ.get(name)
    if value is None:
        return None
    number = int(value)
    if number <= 0:
        raise SystemExit(f"{name} must be a positive integer")
    return number


def main() -> None:
    image = OfficialImage(
        os.environ.get("DASHSCOPE_SANDBOX_IMAGE", "deepseek-harness"),
    )
    sandbox_id = os.environ.get("DASHSCOPE_SANDBOX_ID")
    if sandbox_id:
        # Reuse the instance's existing model settings without overriding them.
        options = WebUiOptions(sandbox_id=sandbox_id)
    else:
        options = WebUiOptions(
            ready_template_id=os.environ.get("DASHSCOPE_SANDBOX_TEMPLATE_ID"),
            cpu_count=_positive_int("DASHSCOPE_SANDBOX_CPU"),
            memory_mb=_positive_int("DASHSCOPE_SANDBOX_MEMORY_MB"),
            model_base_url=(
                None if image.is_media
                else os.environ.get("DASHSCOPE_MODEL_BASE_URL")
            ),
            model_id=os.environ.get("DASHSCOPE_MODEL"),
            model_api_key=os.environ.get("DASHSCOPE_MODEL_API_KEY"),
        )
    with dashscope.Client(
        base_url=os.environ["DASHSCOPE_AGENTSTUDIO_URL"],
    ) as client:
        preview = client.agentstudio.sandbox.sandboxes.open_web_ui(
            image,
            options,
        )
        try:
            print("Web UI Sandbox:", preview.sandbox_id)
            print(preview.preview_url)
            webbrowser.open(preview.preview_url)
            input("按回车关闭预览。")
        finally:
            preview.close()


if __name__ == "__main__":
    main()
