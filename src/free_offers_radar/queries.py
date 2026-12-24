from __future__ import annotations

QUERY_PACKS: dict[str, dict[str, list[str]]] = {
    "en": {
        "ai_api": ["free AI API credits", "free LLM API tier no credit card", "open source API credits grant"],
        "servers": ["always free cloud server", "free VPS credits official", "free GPU hours developers"],
        "software": ["lifetime licence giveaway official", "paid software free for a limited time"],
        "games": ["free PC game to keep official store", "free game bundle limited time"],
        "domains": ["free domain name official offer", "free subdomain for developers"],
    },
    "fr": {
        "ai_api": ["crédits API IA gratuits", "API gratuite sans carte bancaire", "offre API gratuite développeurs"],
        "servers": ["serveur cloud gratuit à vie", "VPS gratuit offre officielle", "GPU gratuit heures développeurs"],
        "software": ["licence à vie gratuite officielle", "logiciel payant offert gratuitement"],
        "games": ["jeu PC gratuit à conserver", "pack de jeux gratuit durée limitée"],
        "domains": ["nom de domaine gratuit offre officielle", "sous-domaine gratuit développeurs"],
    },
    "zh": {
        "ai_api": ["免费 AI API 额度", "免费大模型 API 无需信用卡", "开源项目 API 额度资助"],
        "servers": ["免费云服务器 官方活动", "免费 VPS 额度", "免费 GPU 小时 开发者"],
        "software": ["正版软件 限时免费 官方", "终身授权 免费领取"],
        "games": ["免费 PC 游戏 领取保留", "限时免费 游戏包"],
        "domains": ["免费域名 官方活动", "开发者 免费子域名"],
    },
    "ja": {
        "ai_api": ["無料 AI API クレジット", "クレジットカード不要 無料 LLM API", "オープンソース API クレジット 助成"],
        "servers": ["常時無料 クラウドサーバー", "無料 VPS クレジット 公式", "開発者向け 無料 GPU 時間"],
        "software": ["生涯ライセンス 無料 公式", "有料ソフトウェア 期間限定 無料"],
        "games": ["無料 PCゲーム ライブラリ 追加", "期間限定 無料 ゲームバンドル"],
        "domains": ["無料ドメイン 公式キャンペーン", "開発者向け 無料サブドメイン"],
    },
}


def query_pack(language: str = "en", category: str | None = None) -> list[str]:
    pack = QUERY_PACKS.get(language.lower())
    if pack is None:
        supported = ", ".join(sorted(QUERY_PACKS))
        raise ValueError(f"unsupported language {language!r}; supported: {supported}")
    if category:
        if category not in pack:
            supported = ", ".join(sorted(pack))
            raise ValueError(f"unsupported category {category!r}; supported: {supported}")
        return list(pack[category])
    return [query for queries in pack.values() for query in queries]
