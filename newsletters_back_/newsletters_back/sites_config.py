#!/usr/bin/env python3

SITES = {
    "moduletter": {
        "url": "https://moduletter.stibee.com/",
        "selectors": {
            "item": ".styles__ItemWrapper-sc-l16z4d-0",
            "title": ".title",
            "link": "a[href]",
            "preview": ".previewText",
            "date": ".date"
        },
        "date_format": "%Y. %m. %d.",
        "fetch_extra_links": True,
        "data_type": "html"
    },
    "selectstar": {
        "url": "https://page.stibee.com/archives/212479/emails",
        "selectors": {},
        "date_format": "%Y-%m-%d",
        "fetch_extra_links": False,
        "data_type": "json"
    },
    "techitssue": {
        "url": "https://page.stibee.com/archives/297134/emails",
        "selectors": {},
        "date_format": "%Y-%m-%d",
        "fetch_extra_links": False,
        "data_type": "json"
    },
    "aiKoreaCommunity": {
        "url": "https://news.aikoreacommunity.com/",
        "selectors": {
            "item": ".c-post-card",
            "title": ".c-post-card__title a",
            "link": ".c-post-card__title a[href]",
            "preview": ".c-post-card__excerpt",
            "date": "time.c-post-card__date"
        },
        "date_format": "%Y-%m-%d",
        "fetch_extra_links": False,
        "data_type": "html"
    },
    "dailyPrompt": {
        "url": "https://blog.secondbrush.co.kr/",
        "selectors": {
            "item": ".post-card-content",
            "title": ".post-card-title",
            "link": ".post-card-content-link[href]",
            "preview": ".post-card-excerpt",
            "date": ".post-card-meta-date"
        },
        "date_format": "%Y-%m-%d",
        "fetch_extra_links": False,
        "data_type": "html"
    },
    "HAi": {
        "url": "https://hai-hancom.stibee.com/",
        "selectors": {
            "item": ".styles__ItemWrapper-sc-l16z4d-0",
            "title": ".title",
            "link": "a[href]",
            "preview": ".preeviewText",
            "date": ".date"
        },
        "date_format": "%Y-%m-%d",
        "fetch_extra_links": False,
        "data_type": "html"
    },
    "AI_Breakfast": {
        "url": "https://aibreakfast.beehiiv.com/",
        "selectors": {
            "item": ".transparent",
            "title": "h2",
            "link": "a[href]",
            "preview": "p",
            "date": "time[datetime]"
        },
        "date_format": "%b %d, %Y",
        "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Referer": "https://aibreakfast.beehiiv.com/",
        "Accept-Language": "en-US,en;q=0.9"
        },
        "fetch_extra_links": True,
        "data_type": "html"
    },
    "promptsDaily": {
        "url": "https://www.neatprompts.com/",
        "selectors": {
            "item": ".transparent",
            "title": "h2",
            "link": "a[href]",
            "preview": "p",
            "date": "time[datetime]"
        },
        "date_format": "%b %d, %Y",
        "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Referer": "https://aibreakfast.beehiiv.com/",
        "Accept-Language": "en-US,en;q=0.9"
        },
        "fetch_extra_links": True,
        "data_type": "html"
    },
     "theSequence": {
        "url": "https://thesequence.substack.com/feed",
        "selectors": {
            "item": "._container_6i6j0_1",
            "title": "a[data-testid='post-preview-title']",
            "link": "a[href]",
            "preview": ".pencraft._color-primary_h3mln_166",
            "date": "time[datetime]",
        },
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
        },
        "fetch_extra_links": True,
        "data_type": "xml"
     }
}