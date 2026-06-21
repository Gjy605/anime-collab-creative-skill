"""
generate_material.py
动漫联动设计创意 → AI 图片生成 → 物料图片输出

支持物料类型：海报、包装盒、帆布袋、易拉宝
兼容任意 OpenAI SDK 格式的图片生成 API（智谱 CogView / OpenAI DALL-E / 自定义）

────────────────────────────────────────
使用方式：
    python generate_material.py --input output/creative_brief.json
    python generate_material.py --input brief.json --materials 海报 包装盒
    python generate_material.py --input brief.json --provider openai --model dall-e-3
    python generate_material.py --test
────────────────────────────────────────
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from openai import OpenAI

# ============================================================
# [Config] API Provider 配置（用户按需选择/修改）
# ============================================================

PROVIDER_CONFIGS = {
    "zhipu": {
        "label": "智谱 CogView",
        "api_key_env": "ZHIPU_API_KEY",
        "api_key_fallback": "your-api-key-here",
        "base_url": "https://open.bigmodel.cn/api/paas/v4/",
        "models": ["cogview-3-flash", "cogview-3-plus", "cogview-4"],
        "default_model": "cogview-3-flash",
    },
    "openai": {
        "label": "OpenAI DALL-E",
        "api_key_env": "OPENAI_API_KEY",
        "api_key_fallback": "your-api-key-here",
        "base_url": "https://api.openai.com/v1/",
        "models": ["dall-e-3", "dall-e-2"],
        "default_model": "dall-e-3",
    },
    "custom": {
        "label": "自定义 API",
        "api_key_env": "CUSTOM_API_KEY",
        "api_key_fallback": "your-api-key-here",
        "base_url": "https://your-api-endpoint.com/v1/",
        "models": ["your-model-name"],
        "default_model": "your-model-name",
    },
}

# 当前使用的 Provider（修改这里切换 API）
# 可选: "zhipu" / "openai" / "custom"
ACTIVE_PROVIDER = "zhipu"

# 从 Provider 配置中读取
_provider = PROVIDER_CONFIGS[ACTIVE_PROVIDER]
API_KEY = os.getenv(_provider["api_key_env"], _provider["api_key_fallback"])
BASE_URL = _provider["base_url"]
DEFAULT_MODEL = _provider["default_model"]

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output" / "materials"

# ============================================================
# [Size] 物料类型配置
# ============================================================

MATERIAL_CONFIGS = {
    "海报": {
        "aspect_ratio": "2:3",
        "size": "1024x1536",
        "prompt_suffix": (
            "poster design, vertical layout, "
            "clean typography area reserved at top or bottom, "
            "professional print quality, "
            "3mm bleed edge implied"
        ),
        "description": "竖版海报，适合门店张贴或灯箱展示",
    },
    "包装盒": {
        "aspect_ratio": "1:1",
        "size": "1024x1024",
        "prompt_suffix": (
            "product packaging box design, square format, "
            "die-cut fold lines visible, front face of the box, "
            "matte finish cardboard texture, "
            "brand logo placement on front"
        ),
        "description": "方形包装盒正面图",
    },
    "帆布袋": {
        "aspect_ratio": "3:4",
        "size": "1024x1365",
        "prompt_suffix": (
            "canvas tote bag design, fabric texture, "
            "screen printing style artwork on bag surface, "
            "natural cotton color background, "
            "bag straps visible at top, casual streetwear style"
        ),
        "description": "帆布袋印花设计，丝印风格",
    },
    "易拉宝": {
        "aspect_ratio": "1:3",
        "size": "1024x3072",
        "prompt_suffix": (
            "roll-up banner design, very tall vertical format, "
            "x-stand banner for exhibition, clear visual hierarchy, "
            "headline at top, key visual in middle, details at bottom, "
            "viewed from 2-3 meters distance"
        ),
        "description": "展架易拉宝，超长竖版，远距离观看",
    },
}

# ============================================================
# [Art] Prompt 构建
# ============================================================

def build_image_prompt(
    creative_theme: str,
    visual_style: str,
    composition: str,
    detail_suggestions: str,
    character_name: str,
    brand_name: str,
    material_type: str,
) -> str:
    """将创意终稿四板块内容转化为英文生图 prompt。"""
    config = MATERIAL_CONFIGS.get(material_type, MATERIAL_CONFIGS["海报"])
    suffix = config["prompt_suffix"]

    prompt = (
        f"Anime collaboration merchandise design: {character_name} x {brand_name}, "
        f"{material_type}. "
        f"Concept: {creative_theme}. "
        f"Visual style: {visual_style}. "
        f"Composition: {composition}. "
        f"Details: {detail_suggestions}. "
        f"{suffix}. "
        f"Japanese anime art style, high quality illustration."
    )
    return prompt


# ============================================================
# [Img]️ CogView API 调用
# ============================================================

def generate_image_via_cogview(
    prompt: str,
    material_type: str = "海报",
    model: str = DEFAULT_MODEL,
    api_key: str = API_KEY,
    base_url: str = BASE_URL,
) -> dict | None:
    """调用 API 生成图片（兼容 OpenAI SDK 格式）。"""
    config = MATERIAL_CONFIGS.get(material_type, MATERIAL_CONFIGS["海报"])

    client = OpenAI(api_key=api_key, base_url=base_url)

    try:
        print(f"  [Gen] 正在生成 {material_type}...")
        print(f"  [Size] {config['size']} ({config['aspect_ratio']})")
        print(f"  [Prompt] {prompt[:120]}...")

        response = client.images.generate(
            model=model,
            prompt=prompt,
            size=config["size"],
            n=1,
        )

        image_url = response.data[0].url
        print(f"  [OK] 生成成功！URL 有效期 30 天")
        print(f"  [URL] {image_url[:80]}...")

        return {
            "url": image_url,
            "prompt": prompt,
            "material_type": material_type,
            "model": model,
            "size": config["size"],
        }

    except Exception as e:
        print(f"  [ERR] 生成失败: {e}")
        return None


# ============================================================
# [SDK] 备选：智谱原生 SDK（留白）
# ============================================================

def generate_image_via_zhipu_sdk(
    prompt: str,
    material_type: str = "海报",
    model: str = DEFAULT_MODEL,
    api_key: str = API_KEY,
) -> dict | None:
    """
    【备选】使用智谱原生 SDK（zhipuai）调用 CogView。
    pip install zhipuai 后，取消下方注释并填入调用逻辑。
    """
    # ── 留白区域 ──
    # from zhipuai import ZhipuAI
    # config = MATERIAL_CONFIGS.get(material_type, MATERIAL_CONFIGS["海报"])
    # client = ZhipuAI(api_key=api_key)
    # response = client.images.generations(
    #     model=model,
    #     prompt=prompt,
    #     size=config["size"],
    # )
    # image_url = response.data[0].url
    # return {
    #     "url": image_url,
    #     "prompt": prompt,
    #     "material_type": material_type,
    #     "model": model,
    #     "size": config["size"],
    # }
    # ── 留白结束 ──

    print("  [WARN] 原生 SDK 模式未实现，请填写函数内的留白代码")
    return None


# ============================================================
# [Save] 图片下载
# ============================================================

def download_image(image_url: str, save_path: Path) -> bool:
    import requests
    try:
        resp = requests.get(image_url, timeout=30)
        resp.raise_for_status()
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_bytes(resp.content)
        print(f"  [Save] 已保存: {save_path}")
        return True
    except Exception as e:
        print(f"  [WARN] 下载失败: {e}")
        return False


# ============================================================
# [JSON] JSON 终稿读取
# ============================================================

def load_creative_briefs(json_path: str) -> dict:
    """
    读取 SKILL 输出的创意终稿 JSON 文件。

    期望格式见: output/creative_brief_sample.json

    必需字段:
      - characters[]: 角色列表，每个角色含:
          character_name, creative_theme, visual_style,
          composition, detail_suggestions

    可选字段:
      - anime_ip:      动漫 IP 名称
      - brand_name:    联动品牌名
      - material_types: 要生成的物料类型列表
    """
    path = Path(json_path)
    if not path.exists():
        print(f"[ERR] 文件不存在: {path.resolve()}")
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 校验
    if "characters" not in data:
        print("[ERR] JSON 缺少必需字段: 'characters'")
        sys.exit(1)

    char_fields = ["character_name", "creative_theme", "visual_style", "composition", "detail_suggestions"]
    for i, char in enumerate(data["characters"]):
        for field in char_fields:
            if field not in char:
                print(f"[ERR] 角色 #{i+1} 缺少字段: '{field}'")
                sys.exit(1)

    print(f"[OK] 已加载终稿: {data.get('anime_ip', 'Unknown')} × {data.get('brand_name', 'Unknown')}")
    print(f"   {len(data['characters'])} 个角色: {[c['character_name'] for c in data['characters']]}")
    return data


# ============================================================
# [Run] 主流程
# ============================================================

def run(creative_data: dict, material_types: list[str], download: bool, model: str, api_key: str = API_KEY, base_url: str = BASE_URL):
    """批量生成物料图片。"""
    all_results = {}
    brand = creative_data.get("brand_name", "")

    for char in creative_data["characters"]:
        if not char.get("brand_name"):
            char["brand_name"] = brand

        char_name = char["character_name"]
        print(f"\n{'='*60}")
        print(f"[Char] {char_name} — 开始生成物料图片")
        print(f"{'='*60}")

        results = {}
        for mt in material_types:
            if mt not in MATERIAL_CONFIGS:
                print(f"  [WARN] 未知物料类型: {mt}，跳过")
                continue

            prompt = build_image_prompt(
                creative_theme=char["creative_theme"],
                visual_style=char["visual_style"],
                composition=char["composition"],
                detail_suggestions=char["detail_suggestions"],
                character_name=char["character_name"],
                brand_name=char.get("brand_name", ""),
                material_type=mt,
            )

            result = generate_image_via_cogview(prompt, material_type=mt, model=model, api_key=api_key, base_url=base_url)
            if result is None:
                results[mt] = {"status": "failed"}
                continue

            if download and result.get("url"):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = char_name.replace(" ", "_").replace("×", "x")
                filename = f"{safe_name}_{mt}_{timestamp}.png"
                save_path = OUTPUT_DIR / safe_name / filename
                success = download_image(result["url"], save_path)
                result["local_path"] = str(save_path) if success else None

            results[mt] = {
                "status": "success",
                "url": result.get("url"),
                "local_path": result.get("local_path"),
                "prompt": prompt,
            }

        all_results[char_name] = results

    # ── 汇总 ──
    print(f"\n{'='*60}")
    print("[Sum] 生成汇总")
    print(f"{'='*60}")
    for char_name, results in all_results.items():
        print(f"\n  [Char] {char_name}:")
        for mt, r in results.items():
            icon = "[OK]" if r.get("status") == "success" else "[ERR]"
            local = r.get("local_path", "N/A") if r.get("status") == "success" else ""
            print(f"    {icon} {mt}: {local}")

    # ── 日志 ──
    log_path = OUTPUT_DIR / f"prompt_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_data = {}
    for char_name, results in all_results.items():
        log_data[char_name] = {
            mt: {k: str(v) if isinstance(v, Path) else v for k, v in r.items()}
            for mt, r in results.items()
        }
    log_path.write_text(json.dumps(log_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n  [Log] Prompt 日志: {log_path}")


# ============================================================
# [Test] 连通性测试
# ============================================================

def test_connection(api_key: str = API_KEY, base_url: str = BASE_URL, model: str = DEFAULT_MODEL):
    """快速测试 API 连通性（发一条简单 prompt，不读 JSON）。"""
    provider_label = PROVIDER_CONFIGS[ACTIVE_PROVIDER]["label"]
    print(f"[Test] API 连通性测试 ({provider_label}, {model})...")
    prompt = (
        "A beautiful anime-style illustration of a transparent umbrella "
        "with light blue water drops, japanese animation art style, clean composition"
    )
    result = generate_image_via_cogview(prompt, material_type="海报", model=model, api_key=api_key, base_url=base_url)
    if result:
        print("[OK] API 连通正常！")
    else:
        print("[ERR] API 调用失败，请检查 Key 和网络")
    return result


# ============================================================
# [Main] 入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="动漫联动物料图片生成器 —— 从创意终稿 JSON 生成物料图片",
    )
    parser.add_argument(
        "--input", "-i",
        default=None,
        help="创意终稿 JSON 文件路径（由 ihei-creative skill 输出）",
    )
    parser.add_argument(
        "--materials", "-m",
        nargs="+",
        default=None,
        help="要生成的物料类型，如: 海报 包装盒 帆布袋 易拉宝（不指定则使用 JSON 中的 material_types）",
    )
    parser.add_argument(
        "--no-download",
        action="store_true",
        help="只获取 URL 不下载到本地",
    )
    parser.add_argument(
        "--provider", "-p",
        default=ACTIVE_PROVIDER,
        choices=list(PROVIDER_CONFIGS.keys()),
        help=f"API Provider（默认: {ACTIVE_PROVIDER}）。可选: {', '.join(PROVIDER_CONFIGS.keys())}",
    )
    parser.add_argument(
        "--model",
        default=None,
        help=f"生图模型（不指定则用 Provider 默认: {DEFAULT_MODEL}）",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="连通性测试模式（发一条简单 prompt，不读 JSON）",
    )

    args = parser.parse_args()

    # 解析 Provider：CLI 参数 > 脚本默认
    provider_name = args.provider
    provider_cfg = PROVIDER_CONFIGS[provider_name]
    api_key = os.getenv(provider_cfg["api_key_env"], provider_cfg["api_key_fallback"])
    base_url = provider_cfg["base_url"]
    model = args.model or provider_cfg["default_model"]

    # --test 模式
    if args.test:
        test_connection(api_key=api_key, base_url=base_url, model=model)
        return

    # 正常模式必须有 --input
    if not args.input:
        parser.error("请指定 --input <终稿JSON路径>，或使用 --test 进行连通性测试")

    # 校验 API Key
    if "your-api-key-here" in api_key:
        env_var = provider_cfg["api_key_env"]
        print("[WARN] 请先设置 API Key！")
        print(f"   Provider: {provider_cfg['label']}")
        print(f"   方式一: $env:{env_var}='你的key'   (PowerShell)")
        print(f"           export {env_var}='你的key'  (Bash)")
        print(f"   方式二: 直接修改脚本 PROVIDER_CONFIGS['{provider_name}']['api_key_fallback']")
        sys.exit(1)

    # 加载终稿
    data = load_creative_briefs(args.input)

    # 确定物料类型：CLI > JSON > 全部
    if args.materials:
        material_types = args.materials
    elif "material_types" in data:
        material_types = data["material_types"]
    else:
        material_types = list(MATERIAL_CONFIGS.keys())

    print(f"[Target] 目标物料: {material_types}\n")

    run(
        creative_data=data,
        material_types=material_types,
        download=not args.no_download,
        model=model,
        api_key=api_key,
        base_url=base_url,
    )


if __name__ == "__main__":
    main()
